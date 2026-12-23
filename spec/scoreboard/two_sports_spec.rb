# frozen_string_literal: true

require "stringio"
require "tmpdir"

require_relative "../../lib/scoreboard"
require_relative "../support/a_sport"
require_relative "../support/football"
require_relative "../support/gif_builder"
require_relative "../support/synthetic_game"

# DAL at CHI in both sports on the same night (C1-75, ADR 0158): the same two codes, two games.
RSpec.describe "two sports whose teams share codes" do
  let(:nhl) { Scoreboard::NHL::SPORT }
  let(:nfl) { Football::SPORT }
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/blocks.bdf", __dir__)) }
  let(:grid) { Scoreboard::BoardGrid.new(boards: 2, columns: 1) }
  let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 1)) }
  let(:now) { [0.0] }
  let(:clock) { -> { now.first } }
  let(:logos) do
    Scoreboard::LogoLibrary.load.merge("nfl/cowboys" => solid(10, 20, 30), "nfl/bears" => solid(40, 50, 60))
  end

  def solid(*rgb) = Scoreboard::PpmImage.new(20, 20, rgb.pack("C3") * 400)

  def hockey(**fields) = SyntheticGame.state(teams: %w[CHI DAL], **fields)

  def football(**fields) = Football.state(**fields)

  def display(**options)
    Scoreboard::GameDisplay.for_font(matrix, font, logos, grid: grid, clock: clock, **options)
  end

  # The colors lit in a rectangle of the canvas.
  def colors(canvas, columns, rows)
    columns.flat_map { |x| rows.map { |y| canvas.pixel(x, y) } }.uniq - [[0, 0, 0]]
  end

  let(:dal_goal) { {away: 1, goals: [["DAL", 1, "09:00"]]} }
  let(:dal_touchdown) { {away: 6, plays: [[1, "DAL", "touchdown"]]} }

  # The main loop on +feeds+, and what a tick at a time shows on both boards' home logo corners.
  def ticker_for(feeds, picker: Scoreboard::GamePicker.new(dwell: 5), **options)
    loop_ = Scoreboard::MainLoop.new(feeds: feeds, display: display, picker: picker, clock: clock,
      logger: logger, spawner: ->(&work) { Thread.new(&work).tap(&:join) }, **options)
    lambda do |time|
      now[0] = time
      loop_.tick(time)
      [2, 34].map { |y| matrix.canvas.pixel(44, y) }
    end
  end

  def feed(sport, poll: 1, &games)
    Scoreboard::Feed.new(name: sport.key.to_s, source: games, poll_interval: ->(_game) { poll })
  end

  let(:logger) { StringIO.new }
  let(:bears) { [40, 50, 60] }
  let(:blackhawks) { logos.fetch("blackhawks").pixel(0, 0) }
  let(:black) { [0, 0, 0] }

  it_behaves_like "a sport" do
    let(:sport) { nfl }
    let(:live) { football(away: 6, plays: [[1, "DAL", "touchdown"]]) }
    let(:final) { football(away: 6, status: :final, period: 4, clock: nil, plays: [[1, "DAL", "touchdown"]]) }
    let(:corrected) { football(away: 6, plays: [[1, "DAL", "safety"]]) }
    let(:payload) { [[0, football], [60, live]] }
  end

  it "gives every board the frame's time, so one can move while the other stands still" do
    shown = display
    frames = [0.0, 1.0, 2.0].map do |time|
      now[0] = time
      canvas = shown.show([hockey, football])
      [colors(canvas, 0...64, 0...24), canvas.pixel(63, 32)]
    end

    expect(frames.map(&:last)).to eq([Football::Layout::TOP_ROW, Football::Layout::PULSE, Football::Layout::TOP_ROW])
    expect(frames.map(&:first).uniq.size).to eq(1)
  end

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
    both = [hockey(**dal_goal), football(**dal_touchdown)]
    shown.show(both, step: 0)
    canvas = shown.show(both, step: 30)

    expect(colors(canvas, 0...64, 24...32)).to eq([nhl.color("DAL")])
    expect(colors(canvas, 0...64, 56...64)).to eq([nfl.color("DAL")])
  end

  it "shouts only the favorite's sport's score, by that sport's team name" do
    ticker = Scoreboard::Ticker.new(font, favorites: {nfl: "DAL"})

    expect(ticker.text_for(football(**dal_touchdown).ticker_items.first)).to eq("COWBOYS touchdown!")
    expect(ticker.text_for(hockey(**dal_goal).ticker_items.first)).to start_with("Goal (DAL)")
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

    found = events.call([hockey(**dal_goal), football(**dal_touchdown)])
    expect(found.map { |event| [event.game.sport, event.sport, event.tri_code, event.name] }).to eq([[:nfl, nfl, "DAL", "touchdown"]])
  end

  it "gives each sport's team its own animation file" do
    Dir.mktmpdir do |directory|
      [["stars", "goal", 1], ["nfl/cowboys", "touchdown", 2]].each do |team, event, color|
        FileUtils.mkdir_p(File.join(directory, team))
        File.binwrite(File.join(directory, team, "#{event}.gif"), GifBuilder.build(width: 64, height: 32, frames: [{pixels: [color] * 2048}]))
      end
      library = Scoreboard::AnimationLibrary.new(directory, logger: StringIO.new)
      shown = display
      animations = Scoreboard::TeamAnimations.new(display: shown, board_count: 2, library: library)
      show = ->(games) { shown.show(animations.boards(games, games)) }
      show.call([hockey, football])
      canvas = show.call([hockey(**dal_goal), football(**dal_touchdown)])

      expect(colors(canvas, 0...64, 0...32)).to eq([GifBuilder::PALETTE[1]])
      expect(colors(canvas, 0...64, 32...64)).to eq([GifBuilder::PALETTE[2]])
    end
  end

  it "draws each game's board, ticker and bottom line in its sport's own way" do
    canvas = display.show([hockey(code: "1451"), football])

    expect(canvas.pixel(63, 0)).to eq(black)
    expect(canvas.pixel(63, 32)).to eq(Football::Layout::TOP_ROW)
    expect(colors(canvas, 0...64, 24...32)).to eq([Scoreboard::BoardShape::TEXT_COLOR])
    expect(colors(canvas, 0...64, 56...64)).to eq([Football::Line::DOT])
  end

  it "plays a play that drops out of the feed and comes back only once" do
    events = Scoreboard::GameEvents.new
    names = [football, football(**dal_touchdown), football, football(**dal_touchdown)].map { |read| events.call([read]).map(&:name) }

    expect(names).to eq([[], ["touchdown"], [], []])
  end

  it "plays nothing for a play that was there at the first read" do
    events = Scoreboard::GameEvents.new
    events.call([football(**dal_touchdown)])

    expect(events.call([football(**dal_touchdown)])).to eq([])
  end

  it "reads a recording, and turns plays into one, as the sport does" do
    expect(nfl.state_from({"status" => "live", "home" => ["CHI", 7], "away" => ["DAL", 3]}).home_team.score).to eq(7)
    expect(nfl.snapshots([[5, football]]).map(&:at)).to eq([5.0])
  end

  describe "through the main loop" do
    it "shows both, and drops only the game that is over" do
      games = [hockey]
      tick = ticker_for([feed(nhl) { games }, feed(nfl) { [football] }])

      expect(tick.call(0.0)).to eq([blackhawks, bears])
      games = [hockey(home: 1, phase: :final)]
      tick.call(2.0)
      expect(tick.call(8.0)).to eq([bears, black])
    end

    it "keeps updating hockey while football's reads fail" do
      hockey_read = hockey
      tick = ticker_for([feed(nhl) { [hockey_read] }, feed(nfl) { raise SocketError, "no route to host" }])
      score = -> { colors(matrix.canvas, 20...44, 14...24).size + (20...44).sum { |x| (14...24).count { |y| matrix.canvas.pixel(x, y) != black } } }

      expect(tick.call(0.0)).to eq([blackhawks, black])
      before = score.call
      hockey_read = hockey(home: 10)
      expect(tick.call(1.0)).to eq([blackhawks, black])
      expect(score.call).to be > before
      expect(logger.string).to match(/read failed \(SocketError: no route to host\).*\(nfl\)$/)
      expect(logger.string).not_to match(/read failed.*\(nhl\)$/)
    end

    it "keeps football's last games up while its feed is down, and hockey's going" do
      down = false
      tick = ticker_for([feed(nhl) { [hockey] }, feed(nfl) { down ? raise(IOError, "down") : [football] }])
      tick.call(0.0)
      down = true

      expect(tick.call(30.0)).to eq([blackhawks, bears])
    end

    it "keeps the favorite's tied game up, as it does a win" do
      tie = football(home: 20, away: 20, status: :final)
      tick = ticker_for([feed(nfl) { [tie] }], picker: Scoreboard::GamePicker.new(favorites: {nfl: "DAL"}, dwell: 5))

      expect(tick.call(0.0)).to eq([bears, black])
      expect(tick.call(600.0)).to eq([bears, black])
    end

    it "reads each feed on its own schedule" do
      reads = []
      tick = ticker_for([feed(nhl, poll: 10) {
        reads << :nhl
        [hockey]
      }, feed(nfl, poll: 3) {
        reads << :nfl
        [football]
      }])
      (0..10).each { |time| tick.call(time.to_f) }

      expect(reads.tally).to eq({nhl: 2, nfl: 4})
    end

    it "holds both back by the delay" do
      tick = ticker_for([feed(nhl) { [hockey] }, feed(nfl) { [football] }], delay: 5)

      expect(tick.call(0.0)).to eq([black, black])
      expect(tick.call(5.0)).to eq([blackhawks, bears])
    end

    it "plays each sport's animation on its own game's board" do
      played = []
      library = Object.new.tap { |fake| fake.define_singleton_method(:find) { |sport, team, event| played << [sport.key, team, event] && nil } }
      games = [hockey, football]
      tick = ticker_for([feed(nhl) { games.take(1) }, feed(nfl) { games.drop(1) }],
        animations: Scoreboard::TeamAnimations.new(display: display, board_count: 2, library: library))
      tick.call(0.0)
      games = [hockey(**dal_goal), football(**dal_touchdown)]
      tick.call(1.0)

      expect(played).to eq([[:nhl, "DAL", "goal"], [:nfl, "DAL", "touchdown"]])
    end
  end

  it "starts a replay from the asked sport's game" do
    snapshot = ->(at, state) { Scoreboard::GameRecording::Snapshot.new(at, state) }
    night = Scoreboard::NightReplay.new([[snapshot.call(0.0, football)], [snapshot.call(60.0, hockey)]])

    expect(night.seconds_into_period(nhl, "DAL", 1)).to eq(60.0)
    expect(night.seconds_into_period(nfl, "DAL", 1)).to eq(0.0)
  end
end
