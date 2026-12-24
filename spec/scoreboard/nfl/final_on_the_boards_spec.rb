# frozen_string_literal: true

require "sports_ingest/nfl"
require "stringio"
require_relative "../../../lib/scoreboard"

# A walk-off score through the main loop, when the plays come a poll or more after the final (C1-81).
RSpec.describe "an NFL final whose plays come late" do
  let(:now) { [0.0] }
  let(:final_at) { 5 }
  let(:plays_from) { [20] }
  let(:others) { [] }
  let(:favorites) { {} }
  let(:boards) { 1 }
  let(:played) { [] }
  let(:frames) { [] }

  def score(id, home, away, phase, points)
    SportsIngest::NFL::GameScore.new(id: id, start_time: Time.utc(2026, 12, 27, 18), phase: phase,
      home_team: {id: "#{id}1", tri_code: home, score: points}, away_team: {id: "#{id}2", tri_code: away, score: 0})
  end

  def walk_off
    SportsIngest::NFL::Play.new(id: "9", sequence: 1, quarter: 4, seconds_remaining: 0, type_id: "59", type: "Field Goal Good",
      text: "", team_id: "11", down: 4, distance: 3, yards_to_endzone: 20, home_score: 3, away_score: 0,
      marks: [{kind: :field_goal, team_id: "11"}])
  end

  def run(seconds)
    live = Scoreboard::NFL::LiveGames.new(plays: ->(id) { (id == "1" && now.first >= plays_from.first) ? [walk_off] : [] },
      clock: -> { now.first }, logger: StringIO.new)
    source = lambda do
      over = now.first >= final_at
      live.call([score("1", "KC", "DEN", over ? :final : :in_progress, over ? 3 : 0), *others])
    end
    library = Object.new
    seen = played
    library.define_singleton_method(:find) { |_sport, team, event| seen << [team, event] && nil }
    display = Object.new
    shown = frames
    time = now
    display.define_singleton_method(:show) { |games, step:| shown << [time.first, games.compact.map { |game| game.home_team.tri_code }] }
    display.define_singleton_method(:playing?) { |_board| false }
    loop_ = Scoreboard::MainLoop.new(
      feeds: [Scoreboard::Feed.new(name: "nfl", source: source, poll_interval: ->(_game) { 10 })],
      display: display, picker: Scoreboard::GamePicker.new(favorites: favorites, dwell: 10, board_count: boards),
      clock: -> { now.first }, logger: StringIO.new, spawner: ->(&work) { Thread.new(&work).tap(&:join) },
      animations: Scoreboard::TeamAnimations.new(display: display, board_count: boards, favorites: favorites, library: library)
    )
    (0..(seconds * 10)).each do |tenth|
      now[0] = tenth / 10.0
      loop_.tick(now.first)
    end
  end

  def last_shown = frames.filter_map { |at, codes| at if codes.include?("KC") }.max

  it "plays the score and the win, then leaves after its dwell" do
    run(60)

    expect(played).to eq([["KC", "field_goal"], ["KC", "win"]])
    expect(last_shown).to be_between(29, 31)
  end

  context "with other live games wanting the one board" do
    let(:others) { [score("2", "GB", "CHI", :in_progress, 0), score("3", "BUF", "MIA", :in_progress, 0)] }
    let(:final_at) { 0.5 }
    let(:plays_from) { [30] }

    it "keeps the board it was on until the plays come" do
      run(60)

      expect(played).to include(["KC", "field_goal"], ["KC", "win"])
    end
  end

  context "with two boards and more games than that" do
    let(:others) { [score("2", "GB", "CHI", :in_progress, 0), score("3", "BUF", "MIA", :in_progress, 0)] }
    let(:boards) { 2 }
    let(:final_at) { 0.5 }
    let(:plays_from) { [30] }

    it "keeps its board and never shows twice" do
      run(60)

      expect(played).to include(["KC", "field_goal"], ["KC", "win"])
      expect(frames.map { |_, codes| codes.size - codes.uniq.size }.max).to eq(0)
    end
  end

  context "when the plays never come" do
    let(:plays_from) { [10_000] }

    it "stops waiting after half a minute" do
      run(90)

      expect(last_shown).to be_between(45, 56)
    end
  end
end
