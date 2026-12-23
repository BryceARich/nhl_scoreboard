# frozen_string_literal: true

require "json"
require_relative "../../../lib/scoreboard"

RSpec.describe Scoreboard::NHL::PlayByPlay do
  let(:payload) { JSON.parse(File.read(File.expand_path("../../fixtures/play_by_play_game.json", __dir__))) }
  let(:snapshots) { described_class.snapshots(payload) }
  let(:states) { snapshots.map(&:state) }

  describe ".snapshots" do
    it "reads one snapshot a second of game time, from the first play to the last" do
      # Two 20-minute periods: the game ends 2400 seconds in.
      expect(snapshots.size).to eq(2401)
      expect(snapshots.first.at).to eq(0.0)
      expect(snapshots.last.at).to eq(2400.0)
    end

    it "starts at the first faceoff with the clock at 20:00 and no goals" do
      first = states.first
      expect(first.phase).to eq(:regulation)
      expect(first.clock).to eq("20:00")
      expect([first.home_team.score, first.away_team.score]).to eq([0, 0])
      expect(first.goals).to eq([])
    end

    it "interpolates the clock between two plays in a straight line" do
      # The faceoff at 20:00 and the goal at 18:00 are 120 seconds apart.
      expect(states[60].clock).to eq("19:00")
      expect(states[119].clock).to eq("18:01")
    end

    it "shows a goal from the second it was scored, with the score and the scorer" do
      expect(states[119].home_team.score).to eq(0)
      expect(states[120].home_team.score).to eq(1)
      expect(states[120].goals.map(&:scorer)).to eq(["Synthetic Scorer"])
      expect(states[120].goals.first.tri_code).to eq("COL")
    end

    it "names each goal by its game and play, for the ticker to tell a correction" do
      expect(states.last.goals.first.id).to eq("9000001-2")
    end

    it "names a scorer missing from the roster by its player id" do
      expect(states[600].goals.last.scorer).to eq("8002")
      expect(states[600].goals.last.tri_code).to eq("CHI")
    end

    it "counts the clock down within each period, never up" do
      states.group_by(&:period).each_value do |period_states|
        seconds = period_states.map { |state| state.clock.split(":").map(&:to_i).then { |m, s| m * 60 + s } }
        expect(seconds).to eq(seconds.sort.reverse)
      end
    end

    it "moves into the second period at 20:00 and keeps the second-period goal" do
      second = states[1200]
      expect(second.period).to eq(2)
      expect(second.clock).to eq("20:00")
      expect(second.goals.map(&:clock)).to eq(["18:00", "10:00"])
    end

    it "ends in the final phase with the final score and goals" do
      last = states.last
      expect(last.phase).to eq(:final)
      expect(last.clock).to eq("00:00")
      expect([last.home_team.score, last.away_team.score]).to eq([2, 1])
      expect(last.goals.size).to eq(3)
    end

    it "keeps the game's teams on every state" do
      expect(states.map { |state| state.home_team.tri_code }.uniq).to eq(["COL"])
      expect(states.map { |state| state.away_team.tri_code }.uniq).to eq(["CHI"])
    end

    describe "situation" do
      # The synthetic game with a faceoff or a whistle at a few more times in the first period.
      let(:plays) do
        [["03:00", "17:00", "1451"], ["04:00", "16:00", nil], ["05:00", "15:00", "1551"], ["06:00", "14:00", "0651"]]
          .map do |time, remaining, code|
            {"typeDescKey" => "stoppage", "periodDescriptor" => {"number" => 1, "periodType" => "REG"},
             "timeInPeriod" => time, "timeRemaining" => remaining, "situationCode" => code}.compact
          end
      end
      let(:with_plays) { payload.merge("plays" => payload["plays"] + plays) }
      let(:read) { described_class.snapshots(with_plays).map(&:state) }

      it "reads each play's situationCode, which holds until the next play" do
        expect(read[179].situation).to be_nil
        expect(read[180].situation.to_h).to eq(away_skaters: 4, home_skaters: 5, away_goalie_in: true, home_goalie_in: true)
        expect(read[299].situation).to eq(read[180].situation)
        expect(read[300].situation).to be_nil
        expect(read[360].situation.away_goalie_in).to be(false)
      end

      it "reads it with a snapshot per play too" do
        states = described_class.snapshots(with_plays, pace: :events).map(&:state)
        expect(states.filter_map { |state| state.situation&.home_skaters }).to eq([5, 5, 5])
      end

      it "rejects a code that isn't four digits" do
        bad = payload.merge("plays" => [payload["plays"].first.merge("situationCode" => "15")])
        expect { described_class.snapshots(bad) }.to raise_error(Scoreboard::Error, /situationCode/)
      end
    end

    describe "shots on goal" do
      # A synthetic shot or other attempt, at a time in a period.
      def attempt(type, team, period:, time:, remaining:, period_type: "REG")
        {"typeDescKey" => type, "periodDescriptor" => {"number" => period, "periodType" => period_type},
         "timeInPeriod" => time, "timeRemaining" => remaining, "details" => {"eventOwnerTeamId" => team}}
      end

      let(:with_shots) do
        extra = [
          attempt("shot-on-goal", 2, period: 1, time: "01:00", remaining: "19:00"),
          attempt("missed-shot", 2, period: 1, time: "03:00", remaining: "17:00"),
          attempt("blocked-shot", 1, period: 1, time: "04:00", remaining: "16:00"),
          attempt("shot-on-goal", 1, period: 2, time: "01:00", remaining: "19:00")
        ]
        payload.merge("plays" => payload["plays"] + extra)
      end
      let(:counted) { described_class.snapshots(with_shots).map(&:state) }

      def shots(state) = [state.home_team.shots, state.away_team.shots]

      it "starts at none for both teams" do
        expect(shots(counted.first)).to eq([0, 0])
      end

      it "counts each shot on goal and goal from the second it happened, and no misses or blocks" do
        expect(shots(counted[59])).to eq([0, 0])
        expect(shots(counted[60])).to eq([0, 1])
        expect(shots(counted[120])).to eq([1, 1])
        expect(shots(counted[599])).to eq([1, 1])
        expect(shots(counted.last)).to eq([3, 2])
      end

      it "counts the same running totals one play at a time" do
        by_play = described_class.snapshots(with_shots, pace: :events).map(&:state)
        expect(shots(by_play[1])).to eq([0, 1])
        expect(shots(by_play.last)).to eq([3, 2])
      end

      it "leaves the shootout's attempts out" do
        shootout = [
          attempt("shot-on-goal", 1, period: 5, time: "00:00", remaining: "00:00", period_type: "SO"),
          attempt("goal", 2, period: 5, time: "00:00", remaining: "00:00", period_type: "SO")
        ]
        last = described_class.snapshots(payload.merge("plays" => payload["plays"] + shootout)).last.state
        expect(shots(last)).to eq([2, 1])
      end
    end

    it "ends a shootout game with the score the payload's teams carry" do
      shootout = {"typeDescKey" => "game-end", "periodDescriptor" => {"number" => 5, "periodType" => "SO"},
                  "timeInPeriod" => "00:00", "timeRemaining" => "00:00"}
      decided = payload.merge("plays" => payload["plays"] + [shootout],
        "homeTeam" => payload["homeTeam"].merge("score" => 3), "awayTeam" => payload["awayTeam"].merge("score" => 1))
      last = described_class.snapshots(decided).last.state
      expect([last.phase, last.home_team.score, last.away_team.score]).to eq([:final, 3, 1])
    end

    describe "team stats" do
      # A synthetic play owned by a team, at a time in the first period unless given.
      def play(type, team, time:, remaining:, period: 1, period_type: "REG", **details)
        {"typeDescKey" => type, "periodDescriptor" => {"number" => period, "periodType" => period_type},
         "timeInPeriod" => time, "timeRemaining" => remaining,
         "details" => {"eventOwnerTeamId" => team}.merge(details.transform_keys(&:to_s))}
      end

      let(:extra) do
        [
          play("hit", 1, time: "01:00", remaining: "19:00"),
          play("faceoff", 1, time: "01:00", remaining: "19:00"),
          play("faceoff", 2, time: "03:00", remaining: "17:00"),
          play("faceoff", 2, time: "03:00", remaining: "17:00"),
          play("giveaway", 2, time: "03:00", remaining: "17:00"),
          play("takeaway", 1, time: "04:00", remaining: "16:00"),
          play("penalty", 2, time: "04:00", remaining: "16:00", duration: 2),
          play("penalty", 2, time: "04:00", remaining: "16:00", duration: 5),
          play("blocked-shot", 2, time: "04:00", remaining: "16:00", reason: "blocked"),
          play("blocked-shot", 2, time: "04:00", remaining: "16:00", reason: "teammate-blocked")
        ]
      end
      let(:counted) { described_class.snapshots(payload.merge("plays" => payload["plays"] + extra)).map(&:state) }

      def stats(team)
        [team.hits, team.blocked_shots, team.giveaways, team.takeaways, team.penalty_minutes]
      end

      it "starts at zero, with no faceoff share before a faceoff is won" do
        first = counted.first
        expect(stats(first.home_team)).to eq([0, 0, 0, 0, 0])
        expect(first.home_team.faceoff_pct).to be_nil
      end

      it "keeps running totals, giving a block to the team that didn't shoot and none for a teammate's" do
        expect(stats(counted[60].home_team)).to eq([1, 0, 0, 0, 0])
        expect(counted[60].home_team.faceoff_pct).to eq(1.0)
        expect(stats(counted.last.home_team)).to eq([1, 1, 0, 1, 0])
        expect(stats(counted.last.away_team)).to eq([0, 0, 1, 0, 7])
        expect(counted.last.home_team.faceoff_pct).to be_within(0.001).of(1.0 / 3)
        expect(counted.last.away_team.faceoff_pct).to be_within(0.001).of(2.0 / 3)
      end

      it "counts the same totals one play at a time" do
        by_play = described_class.snapshots(payload.merge("plays" => payload["plays"] + extra), pace: :events)
        expect(by_play.last.state.away_team).to eq(counted.last.away_team)
      end

      it "leaves the shootout out, and gives no power play" do
        shootout = [play("hit", 1, time: "00:00", remaining: "00:00", period: 5, period_type: "SO")]
        last = described_class.snapshots(payload.merge("plays" => payload["plays"] + shootout)).last.state
        expect(last.home_team.hits).to eq(0)
        expect(last.home_team.power_play).to be_nil
      end
    end

    it "gives a recording that replays with the same states" do
      replayed = Scoreboard::GameSequence.replay(snapshots).first(3)
      expect(replayed).to eq(states.first(3))
    end

    it "gives one snapshot a play, counting from 0, with pace: :events" do
      by_play = described_class.snapshots(payload, pace: :events)
      expect(by_play.size).to eq(payload["plays"].size)
      expect(by_play.map(&:at)).to eq((0...payload["plays"].size).map(&:to_f))
      expect(by_play.last.state.phase).to eq(:final)
      expect(by_play[1].state.home_team.score).to eq(1)
    end

    it "refuses a pace it doesn't know" do
      expect { described_class.snapshots(payload, pace: :fast) }.to raise_error(Scoreboard::Error, /pace must be/)
    end

    it "returns nothing for a game with no plays" do
      expect(described_class.snapshots(payload.merge("plays" => []))).to eq([])
    end

    it "raises when the payload's plays are missing" do
      expect { described_class.snapshots(payload.except("plays")) }
        .to raise_error(Scoreboard::Error, /isn't shaped as expected/)
    end

    it "raises when a clock isn't MM:SS" do
      bad = payload.merge("plays" => [payload["plays"].first.merge("timeRemaining" => "soon")])
      expect { described_class.snapshots(bad) }.to raise_error(Scoreboard::Error, /MM:SS/)
    end
  end
end
