# frozen_string_literal: true

require "sports_ingest/nhl"
require "stringio"
require_relative "../../../lib/scoreboard"

# Fakes shaped like the sports_ingest objects LiveGames reads: a game score, its goals and a player.
module LiveFakes
  Team = Struct.new(:tri_code, :score)
  Score = Struct.new(:id, :home_team, :away_team, :phase, :period, :period_type, :clock, :home_shots, :away_shots, :situation) do
    def live? = %i[regulation overtime shootout intermission].include?(phase)

    def final? = phase == :final
  end
  Goal = Struct.new(:side, :period, :time_remaining, :scorer_id, :event_id, :game_id)
  Player = Struct.new(:full_name)
  Stats = Struct.new(:home, :away)
  TeamStats = Struct.new(:hits, :blocked_shots, :faceoffs_taken, :faceoff_pct, :giveaways, :takeaways,
    :penalty_minutes, :power_play)
end

RSpec.describe Scoreboard::NHL::LiveGames do
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../../fixtures/tiny.bdf", __dir__)) }
  let(:goal_reads) { [] }
  let(:player_reads) { [] }
  let(:goals_by_game) { {} }
  let(:players) { {8478402 => LiveFakes::Player.new("Connor McDavid")} }
  let(:live) do
    described_class.new(
      goals: ->(id) {
        goal_reads << id
        goals_by_game.fetch(id, [])
      },
      player: ->(id) {
        player_reads << id
        players.fetch(id)
      }
    )
  end

  def score(id, phase:, home: "COL", away: "CHI", home_score: 0, away_score: 0)
    LiveFakes::Score.new(id, LiveFakes::Team.new(home, home_score), LiveFakes::Team.new(away, away_score),
      phase, 2, :regulation, "12:34", 18, 12)
  end

  it "turns each score into a state the display draws, with the teams, phase, period and clock" do
    states = live.call([score(1, phase: :regulation, home_score: 2, away_score: 1)])
    state = states.first
    expect(state).to be_a(Scoreboard::NHL::GameState)
    expect(state.phase).to eq(:regulation)
    expect(state.period).to eq(2)
    expect(state.clock).to eq("12:34")
    expect([state.home_team.tri_code, state.home_team.score]).to eq(["COL", 2])
    expect([state.away_team.tri_code, state.away_team.score]).to eq(["CHI", 1])
  end

  it "takes each team's shots on goal from the score" do
    state = live.call([score(1, phase: :regulation)]).first
    expect([state.home_team.shots, state.away_team.shots]).to eq([18, 12])
  end

  describe "situation" do
    def live_state(situation)
      read = score(1, phase: :regulation)
      read.situation = situation
      live.call([read]).first
    end

    it "takes who is on the ice from the gem's situation on the score" do
      state = live_state(SportsIngest::NHL::Situation.new(code: "0641"))
      expect(state.situation.to_h).to eq(away_skaters: 6, home_skaters: 4, away_goalie_in: false, home_goalie_in: true)
    end

    it "has none when the score has none, as at five-on-five" do
      expect(live_state(nil).situation).to be_nil
    end
  end

  describe "team stats" do
    let(:log) { StringIO.new }
    let(:stats) do
      home = LiveFakes::TeamStats.new(17, 15, 45, 0.511111, 6, 4, 8, "1/3")
      away = LiveFakes::TeamStats.new(20, 9, 45, 0.488889, 7, 5, 4, "0/2")
      LiveFakes::Stats.new(home, away)
    end
    let(:stat_reads) { [] }
    let(:answers) { [] }
    let(:live) do
      described_class.new(goals: ->(_id) { [] }, player: ->(_id) {}, logger: log, team_stats: ->(id) {
        stat_reads << id
        answer = answers.shift || stats
        answer.is_a?(Exception) ? raise(answer) : answer
      })
    end

    def hits(state) = [state.home_team.hits, state.away_team.hits]

    it "takes each team's stats from the team stats read" do
      home = live.call([score(1, phase: :regulation)]).first.home_team
      expect(home.to_h).to include(shots: 18, hits: 17, blocked_shots: 15, faceoff_pct: 0.511111, giveaways: 6,
        takeaways: 4, penalty_minutes: 8, power_play: "1/3")
    end

    it "gives no faceoff share before the first faceoff" do
      stats.home.faceoffs_taken = 0
      expect(live.call([score(1, phase: :regulation)]).first.home_team.faceoff_pct).to be_nil
    end

    it "reads none for a game that hasn't started" do
      expect(hits(live.call([score(2, phase: :pre)]).first)).to eq([nil, nil])
      expect(stat_reads).to be_empty
    end

    it "keeps the last stats, and the rest of the read, when a stats read fails" do
      answers.push(stats, RuntimeError.new("down"))
      live.call([score(3, phase: :regulation)])
      state = live.call([score(3, phase: :regulation)]).first
      expect(hits(state)).to eq([17, 20])
      expect(log.string).to include("team stats read for game 3 failed", "down")
    end

    it "reads a final game's stats once, after any read from while it was live" do
      live.call([score(5, phase: :regulation)])
      answers.push(RuntimeError.new("down"))
      live.call([score(5, phase: :final)])
      live.call([score(5, phase: :final)])
      state = live.call([score(5, phase: :final)]).first
      expect(stat_reads).to eq([5, 5, 5])
      expect(hits(state)).to eq([17, 20])
    end

    it "leaves the stats unknown when the first read fails" do
      answers.push(RuntimeError.new("down"))
      state = live.call([score(4, phase: :regulation)]).first
      expect(hits(state)).to eq([nil, nil])
      expect(state.home_team.shots).to eq(18)
    end
  end

  it "reads no goals for a game that hasn't started" do
    states = live.call([score(2, phase: :pre)])
    expect(states.first.goals).to eq([])
    expect(goal_reads).to be_empty
  end

  it "reads the goals of a live or final game, with the scoring team and the scorer's name" do
    goals_by_game[3] = [LiveFakes::Goal.new(:home, 1, "15:01", 8478402), LiveFakes::Goal.new(:away, 2, "04:59", 8478402)]
    goals = live.call([score(3, phase: :final)]).first.goals
    expect(goals.map { |g| [g.tri_code, g.period, g.clock, g.scorer] }).to eq([
      ["COL", 1, "15:01", "Connor McDavid"],
      ["CHI", 2, "04:59", "Connor McDavid"]
    ])
  end

  it "names each goal by its game and play, which a corrected scorer leaves alone" do
    goals_by_game[3] = [LiveFakes::Goal.new(:home, 1, "15:01", 8478402, 151, 3)]
    before = live.call([score(3, phase: :regulation)]).first.goals
    goals_by_game[3] = [LiveFakes::Goal.new(:home, 1, "15:01", 9, 151, 3)]
    players[9] = LiveFakes::Player.new("Someone Else")
    after = live.call([score(3, phase: :regulation)]).first.goals

    expect([before, after].map { |goals| goals.map(&:id) }).to eq([["3-151"], ["3-151"]])
    expect(after).not_to eq(before)
  end

  it "looks each scorer up once" do
    goals_by_game[4] = [LiveFakes::Goal.new(:home, 1, "10:00", 8478402), LiveFakes::Goal.new(:home, 2, "09:00", 8478402)]
    live.call([score(4, phase: :regulation)])
    live.call([score(4, phase: :regulation)])
    expect(player_reads).to eq([8478402])
  end

  it "shows a scorer by the ID when the player has no name" do
    players[9] = LiveFakes::Player.new(nil)
    goals_by_game[5] = [LiveFakes::Goal.new(:away, 1, "01:00", 9)]
    expect(live.call([score(5, phase: :regulation)]).first.goals.first.scorer).to eq("9")
  end

  it "draws a live game with its goals on the display, so the ticker can scroll them" do
    goals_by_game[6] = [LiveFakes::Goal.new(:home, 1, "15:01", 8478402)]
    states = live.call([score(6, phase: :regulation, home_score: 1)])
    matrix = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1))
    display = Scoreboard::GameDisplay.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), Scoreboard::LogoLibrary.load,
      ticker: Scoreboard::Ticker.new(font))
    expect { display.show(states, step: 0) }.not_to raise_error
  end
end
