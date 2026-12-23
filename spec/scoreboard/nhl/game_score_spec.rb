# frozen_string_literal: true

require "delegate"
require "stringio"
require_relative "../../../lib/scoreboard"

begin
  require "sports_ingest/nhl"
rescue LoadError
  nil
end

# The gem's games don't say which sport they are, so this does. In the app, LiveGames' states do (ADR 0158).
class HockeyScore < SimpleDelegator
  def sport = Scoreboard::NHL::SPORT
end

# The layout, the picker and the loop on a real SportsIngest::NHL::GameScore, not a fake (ADR 0005,
# follow-up). Offline: each game is built in place. Skipped when the gem isn't installed.
RSpec.describe "a real SportsIngest::NHL::GameScore", if: defined?(SportsIngest::NHL::GameScore) do
  let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1)) }
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../../fixtures/tiny.bdf", __dir__)) }
  let(:logos) { Scoreboard::LogoLibrary.load }
  let(:display) { Scoreboard::GameDisplay.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos) }

  # Builds a GameScore for one state of play, as the gem's own specs do.
  def score(home: "COL", away: "CHI", state: :live, ended_in: nil, **fields)
    game = {id: "2026020001", season: 2026, game_type: :regular, date: "2026-11-23", start_time: "2026-11-24T00:00:00Z",
            state: state, schedule_state: :ok, ended_in: ended_in,
            home_team: {id: 1, tri_code: home, score: 2}, away_team: {id: 2, tri_code: away, score: 1}}
    HockeyScore.new(SportsIngest::NHL::GameScore.new(game: game, **fields))
  end

  it "draws a live game, with the home team's logo in its slot" do
    live = score(state: :live, period: 2, period_type: :regulation, seconds_remaining: 754)
    shown = display.show(live)
    expect(shown.pixel(0, 2)).to eq(logos.fetch("avalanche").pixel(0, 0))
  end

  it "draws a game before the puck drops, with no period or clock" do
    expect { display.show(score(state: :scheduled)) }.not_to raise_error
  end

  it "draws a final game" do
    final = score(state: :final, period: 3, period_type: :regulation, seconds_remaining: 0, ended_in: :regulation)
    expect { display.show(final) }.not_to raise_error
  end

  it "the loop polls a live game at the gem's rate and shows it on the first board" do
    live = score(state: :live, period: 1, period_type: :regulation, seconds_remaining: 600)
    shown = []
    shown_display = Object.new
    shown_display.define_singleton_method(:show) { |game, step: 0| shown << game }
    loop_ = Scoreboard::MainLoop.new(
      feeds: [Scoreboard::Feed.new(name: "nhl", source: -> { [live] }, poll_interval: ->(game) { SportsIngest::NHL::PollInterval.for(game.__getobj__) })],
      display: shown_display,
      picker: Scoreboard::GamePicker.new(favorites: {nhl: "COL"}, dwell: 10),
      logger: StringIO.new,
      spawner: ->(&work) { Thread.new(&work).tap(&:join) } # waits for the read, so one tick shows it
    )
    expect(loop_.tick(0)).to eq(Scoreboard::MainLoop::SCROLL_SECONDS)
    expect(shown).to eq([[live]])
  end
end
