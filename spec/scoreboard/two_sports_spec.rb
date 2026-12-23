# frozen_string_literal: true

require "stringio"
require "tmpdir"

require_relative "../../lib/scoreboard"
require_relative "../support/football"
require_relative "../support/gif_builder"
require_relative "../support/synthetic_game"

# DAL at CHI in both sports on the same night (C1-75, ADR 0158): the same two codes, two games.
RSpec.describe "two sports whose teams share codes" do
  let(:nhl) { Scoreboard::NHL::SPORT }
  let(:nfl) { Football::SPORT }
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:grid) { Scoreboard::BoardGrid.new(boards: 2, columns: 1) }
  let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 1)) }
  let(:now) { [0.0] }
  let(:clock) { -> { now.first } }
  let(:logos) do
    Scoreboard::LogoLibrary.load.merge("nfl/cowboys" => solid(10, 20, 30), "nfl/bears" => solid(40, 50, 60))
  end

  def solid(*rgb) = Scoreboard::PpmImage.new(20, 20, rgb.pack("C3") * 400)

  def hockey(**fields) = SyntheticGame.state(teams: %w[CHI DAL], **fields)

  def football(**fields) = Football.from(hockey(**fields))

  def display(**options)
    Scoreboard::GameDisplay.for_font(matrix, font, logos, grid: grid, clock: clock, **options)
  end

  # The colors lit in a rectangle of the canvas.
  def colors(canvas, columns, rows)
    columns.flat_map { |x| rows.map { |y| canvas.pixel(x, y) } }.uniq - [[0, 0, 0]]
  end

  let(:dal_goal) { {away: 1, goals: [["DAL", 1, "09:00"]]} }

  it "gives the two games separate identities" do
    expect(Scoreboard::GameKey.for(hockey)).to eq(Scoreboard::GameKey.for(hockey(home: 3)))
    expect(Scoreboard::GameKey.for(hockey)).not_to eq(Scoreboard::GameKey.for(football))
  end

  it "draws each game with its own sport's logos" do
    canvas = display.show([hockey, football])

    expect(canvas.pixel(44, 2)).to eq(logos.fetch("blackhawks").pixel(0, 0))
    expect(canvas.pixel(0, 2)).to eq(logos.fetch("stars").pixel(0, 0))
    expect(canvas.pixel(44, 34)).to eq([40, 50, 60])
    expect(canvas.pixel(0, 34)).to eq([10, 20, 30])
  end

  it "scrolls a score in both games, each in its own team's color" do
    shown = display
    shown.show([hockey, football], step: 0)
    both = [hockey(**dal_goal), football(**dal_goal)]
    shown.show(both, step: 0)
    canvas = shown.show(both, step: 30)

    expect(colors(canvas, 0...64, 24...32)).to eq([nhl.color("DAL")])
    expect(colors(canvas, 0...64, 56...64)).to eq([nfl.color("DAL")])
  end

  it "shouts only the favorite's sport's score, by that sport's team name" do
    ticker = Scoreboard::GoalTicker.new(font, favorites: {nfl: "DAL"})

    expect(ticker.text_for(football(**dal_goal).goals.first)).to start_with("COWBOYS GOAL!!!")
    expect(ticker.text_for(hockey(**dal_goal).goals.first)).to start_with("Goal (DAL)")
  end

  it "keeps each game's own place in the stats rotation" do
    rotation = Scoreboard::StatRotation.new(seconds: 5, clock: clock)
    keys = [hockey, football].map { |game| Scoreboard::GameKey.for(game) }
    rotation.positions(keys)
    now[0] = 6.0
    rotation.positions(keys.take(1))
    now[0] = 12.0

    expect(rotation.positions(keys).values).to eq([2, 1])
  end

  it "puts the favorite's game first, not the other sport's team with that code" do
    boards = ->(favorites) { Scoreboard::GamePicker.new(favorites: favorites).boards([hockey, football], now: 0).map { |game| game.sport.key } }

    expect(boards.call({nhl: "DAL"})).to eq(%i[nhl nfl])
    expect(boards.call({nfl: "DAL"})).to eq(%i[nfl nhl])
  end

  it "finds each game's events apart, and only silences the opponent in the favorite's own game" do
    events = Scoreboard::GameEvents.new(favorites: {nhl: "CHI"})
    events.call([hockey, football])
    expect(events.call([hockey(**dal_goal), football]).map(&:to_a)).to eq([])

    found = events.call([hockey(**dal_goal), football(**dal_goal)])
    expect(found.map { |event| [event.game.sport, event.sport, event.tri_code, event.name] }).to eq([[:nfl, nfl, "DAL", "goal"]])
  end

  it "gives each sport's team its own animation file" do
    Dir.mktmpdir do |directory|
      {"stars" => 1, "nfl/cowboys" => 2}.each do |team, color|
        FileUtils.mkdir_p(File.join(directory, team))
        File.binwrite(File.join(directory, team, "goal.gif"), GifBuilder.build(width: 64, height: 32, frames: [{pixels: [color] * 2048}]))
      end
      library = Scoreboard::AnimationLibrary.new(directory, logger: StringIO.new)
      shown = display
      animations = Scoreboard::TeamAnimations.new(display: shown, board_count: 2, library: library)
      show = ->(games) { shown.show(animations.boards(games, games)) }
      show.call([hockey, football])
      canvas = show.call([hockey(**dal_goal), football(**dal_goal)])

      expect(colors(canvas, 0...64, 0...32)).to eq([GifBuilder::PALETTE[1]])
      expect(colors(canvas, 0...64, 32...64)).to eq([GifBuilder::PALETTE[2]])
    end
  end

  it "runs both through the main loop, and drops only the game that is over" do
    games = [hockey, football]
    loop_ = Scoreboard::MainLoop.new(source: -> { games }, display: display, picker: Scoreboard::GamePicker.new(dwell: 5),
      poll_interval: ->(_game) { 1 }, clock: clock, logger: StringIO.new, spawner: ->(&work) { Thread.new(&work).tap(&:join) })
    boards = lambda do |time|
      now[0] = time
      loop_.tick(time)
      [2, 34].map { |y| matrix.canvas.pixel(44, y) }
    end
    bears, blackhawks = [40, 50, 60], logos.fetch("blackhawks").pixel(0, 0)

    expect(boards.call(0.0)).to eq([blackhawks, bears])
    games = [hockey(home: 1, phase: :final), football]
    boards.call(2.0)
    expect(boards.call(8.0)).to eq([bears, [0, 0, 0]])
  end

  it "starts a replay from the asked sport's game" do
    snapshot = ->(at, state) { Scoreboard::GameRecording::Snapshot.new(at, state) }
    night = Scoreboard::NightReplay.new([[snapshot.call(0.0, football)], [snapshot.call(60.0, hockey)]])

    expect(night.seconds_into_period(nhl, "DAL", 1)).to eq(60.0)
    expect(night.seconds_into_period(nfl, "DAL", 1)).to eq(0.0)
  end
end
