# frozen_string_literal: true

require "sports_ingest/nhl"
require_relative "../../../lib/scoreboard"

RSpec.describe "Scoreboard::NHL.feed" do
  let(:feed) { Scoreboard::NHL.feed }

  # A gem score, as the day's read gives it.
  def score(state)
    game = {id: 7, season: 2026, game_type: :regular, date: "2026-11-23", start_time: "2026-11-24T00:00:00Z", state: state,
            schedule_state: :ok, ended_in: nil, home_team: {id: 1, tri_code: "COL", score: 1}, away_team: {id: 2, tri_code: "CHI", score: 0}}
    SportsIngest::NHL::GameScore.new(game: game, period: 1, period_type: :regulation, seconds_remaining: 600)
  end

  it "reads today's games through the gem, as hockey states with their goals" do
    goal = Struct.new(:side, :period, :time_remaining, :scorer_id, :game_id, :event_id).new(:home, 1, "12:00", 8, 7, 151)
    allow(SportsIngest::NHL).to receive_messages(scores: [score(:live)], goals: [goal], team_stats: nil,
      player: Struct.new(:full_name).new("A Skater"))

    states = feed.source.call
    expect(SportsIngest::NHL).to have_received(:scores).with(date: Date.today)
    expect(states.map(&:sport)).to eq([Scoreboard::NHL::SPORT])
    expect(states.first.ticker_items.map(&:scorer)).to eq(["A Skater"])
  end

  it "is named for the log, and polls as often as the gem asks" do
    waits = %i[regulation pre final].map { |phase| feed.poll_interval.call(Struct.new(:phase).new(phase)) }

    expect(feed.name).to eq("nhl")
    expect(waits).to eq([10, 60, nil])
  end
end
