# frozen_string_literal: true

require "stringio"

require_relative "../../lib/nhl_scoreboard"
require_relative "../support/synthetic_game"

# A made-up night replayed through the main loop on the fake panels, with the committed animations.
RSpec.describe "team animations on a replayed night" do
  let(:matrix) { NhlScoreboard::FakeMatrix.new(NhlScoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1)) }
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:grid) { NhlScoreboard::BoardGrid.new(boards: 1, columns: 1) }
  let(:now) { [0.0] }
  let(:display) do
    NhlScoreboard::GameDisplay.for_font(matrix, font, NhlScoreboard::LogoLibrary.load, grid: grid, clock: -> { now.first })
  end
  # Each play call, as [seconds, team, event].
  let(:played) { [] }
  let(:library) do
    real = NhlScoreboard::AnimationLibrary.new(logger: StringIO.new)
    log, clock = played, now
    Class.new do
      define_method(:find) do |tri_code, event|
        log << [clock.first.round, tri_code, event]
        real.find(tri_code, event)
      end
    end.new
  end

  def game(**fields) = SyntheticGame.state(teams: %w[COL DAL], **fields)

  let(:goal_one) { [["COL", 1, "09:00"]] }
  let(:goals_two) { [["COL", 1, "09:00"], ["COL", 3, "01:00"]] }
  # Seconds into the night and the state from then on.
  let(:night) do
    reads = [
      [0, game],
      [2, game(code: "1451")],
      [12, game(code: "1451", home: 1, goals: goal_one)],
      [30, game(home: 1, goals: goal_one, code: "1541")],
      [40, game(home: 1, goals: goal_one)],
      [50, game(home: 2, goals: goals_two, phase: :final)]
    ]
    NhlScoreboard::NightReplay.new([reads.map { |at, state| NhlScoreboard::GameRecording::Snapshot.new(at.to_f, state) }])
  end

  def run_night(seconds, delay: 0)
    loop_ = NhlScoreboard::MainLoop.new(
      source: -> { night.states_at(now.first) }, display: display,
      picker: NhlScoreboard::GamePicker.new(board_count: 1), poll_interval: ->(_game) { 1 },
      clock: -> { now.first }, logger: StringIO.new, delay: delay, spawner: ->(&work) { Thread.new(&work).tap(&:join) },
      animations: NhlScoreboard::TeamAnimations.new(display: display, board_count: 1, library: library)
    )
    seen = []
    (seconds * 10).times do |tick|
      now[0] = tick / 10.0
      loop_.tick(now.first)
      seen << [now.first.round(1), display.playing?(0)]
    end
    seen
  end

  it "plays each event once, as it happens" do
    run_night(60)
    expect(played).to eq([
      [2, "COL", "power_play"],
      [12, "COL", "goal"],
      [30, "DAL", "power_play"],
      [40, "COL", "penalty_kill"],
      [50, "COL", "goal"],
      [50, "COL", "win"]
    ])
  end

  it "shows the animation on the panels, then the scoreboard again" do
    seen = run_night(30)
    playing = seen.select { |at, busy| busy && at >= 12 }.map(&:first)
    expect(playing.first).to be_within(0.2).of(12)
    expect(playing.last).to be < 29
    expect(seen.last.last).to be(false)
  end

  it "follows the delay" do
    run_night(30, delay: 5)
    expect(played.map(&:first)).to eq([7, 17])
  end

  it "holds a new goal's ticker until the animation is over" do
    ticker = display.ticker
    allow(ticker).to receive(:draw_once).and_call_original
    first_drawn = nil
    allow(ticker).to receive(:span).and_wrap_original do |span, *args, **options|
      first_drawn ||= [now.first, display.playing?(0)]
      span.call(*args, **options)
    end
    run_night(30)

    expect(first_drawn.first).to be > 13
    expect(first_drawn.last).to be(false)
  end
end
