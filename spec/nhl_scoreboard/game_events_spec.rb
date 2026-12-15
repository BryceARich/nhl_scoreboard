# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"
require_relative "../support/synthetic_game"

RSpec.describe NhlScoreboard::GameEvents do
  subject(:events) { described_class.new }

  def game(**fields)
    SyntheticGame.state(**fields)
  end

  # Feeds the reads in order and returns each read's events as [name, team].
  def play(*reads)
    reads.map { |state| events.call([state]).map { |event| [event.name, event.tri_code] } }
  end

  let(:first_goal) { {home: 1, goals: [["AAA", 1, "12:00"]]} }

  describe "goals" do
    it "gives the scoring team a goal, once" do
      scored = game(**first_goal)
      expect(play(game, scored, scored)).to eq([[], [["goal", "AAA"]], []])
    end

    it "says nothing about goals already there at the first read" do
      expect(play(game(**first_goal), game(**first_goal))).to eq([[], []])
    end

    it "ignores a changed scorer or clock, and a goal that drops out and comes back" do
      later = game(home: 1, goals: [["AAA", 1, "12:01"]])
      expect(play(game, game(**first_goal), later, game, game(**first_goal)))
        .to eq([[], [["goal", "AAA"]], [], [], []])
    end

    it "gives a goal scored after an overturned one" do
      again = game(home: 1, goals: [["AAA", 1, "08:00"]])
      expect(play(game, game(**first_goal), game, again).last).to eq([["goal", "AAA"]])
    end

    it "gives both teams' goals from one read, earliest first" do
      both = game(home: 1, away: 1, goals: [["BBB", 1, "15:00"], ["AAA", 1, "12:00"]])
      expect(play(game, both).last).to eq([["goal", "BBB"], ["goal", "AAA"]])
    end
  end

  describe "power plays and penalty kills" do
    let(:home_pp) { game(code: "1451") }

    it "gives the team with the advantage a power play, once" do
      expect(play(game, home_pp, home_pp)).to eq([[], [["power_play", "AAA"]], []])
    end

    it "gives the short team a kill when the advantage expires" do
      expect(play(game, home_pp, game).last).to eq([["penalty_kill", "BBB"]])
    end

    it "gives no kill when the power play scored" do
      scored = game(home: 1, goals: [["AAA", 1, "09:00"]], code: "1451")
      after = game(home: 1, goals: [["AAA", 1, "09:00"]])
      expect(play(game, home_pp, scored, after)).to eq([[], [["power_play", "AAA"]], [["goal", "AAA"]], []])
    end

    it "gives no kill when the goal and the end of the power play come in one read" do
      expect(play(game, home_pp, game(**first_goal)).last).to eq([["goal", "AAA"]])
    end

    it "gives a kill after a short-handed goal" do
      short = game(away: 1, goals: [["BBB", 1, "09:00"]])
      expect(play(game, home_pp, short).last).to eq([["goal", "BBB"], ["penalty_kill", "BBB"]])
    end

    it "treats five-on-three as the same power play" do
      expect(play(game, home_pp, game(code: "1351"), home_pp, game))
        .to eq([[], [["power_play", "AAA"]], [], [], [["penalty_kill", "BBB"]]])
    end

    it "gives no kill when a penalty evens the sides up" do
      expect(play(game, home_pp, game(code: "1441")).last).to eq([])
    end

    it "handles a four-on-three in overtime" do
      three = game(code: "1331", phase: :overtime)
      four_on_three = game(code: "1341", phase: :overtime)
      four = game(code: "1441", phase: :overtime)
      expect(play(three, four_on_three, four)).to eq([[], [["power_play", "AAA"]], [["penalty_kill", "BBB"]]])
    end

    it "doesn't count a pulled goalie's extra attacker" do
      delayed_penalty = game(code: "1560") # the home goalie is out: six skaters on five
      expect(play(game, delayed_penalty, game)).to eq([[], [], []])
    end

    it "keeps the power play going while the short side pulls its goalie, and while it does" do
      pulled = game(code: "0551") # five-on-four, the away goalie out
      attacking = game(code: "1460") # five-on-four, the home goalie out
      expect(play(game, home_pp, pulled, attacking, home_pp)).to eq([[], [["power_play", "AAA"]], [], [], []])
    end

    it "keeps the power play through an intermission" do
      break_read = game(phase: :intermission)
      expect(play(game, home_pp, break_read, home_pp, game))
        .to eq([[], [["power_play", "AAA"]], [], [], [["penalty_kill", "BBB"]]])
    end

    it "gives no power play for one already on at the first read, but gives its kill" do
      expect(play(home_pp, game)).to eq([[], [["penalty_kill", "BBB"]]])
    end

    it "swaps from one team's power play to the other's" do
      expect(play(game, home_pp, game(code: "1541")).last).to eq([["penalty_kill", "BBB"], ["power_play", "BBB"]])
    end
  end

  describe "wins" do
    it "gives the winner a win once, after an overtime goal in the same read" do
      final = game(home: 1, goals: [["AAA", 4, "03:00"]], phase: :final)
      expect(play(game(phase: :overtime), final, final)).to eq([[], [["goal", "AAA"], ["win", "AAA"]], []])
    end

    it "gives the away team its win, and no kill for a power play the clock ran out on" do
      expect(play(game(away: 2, code: "1451"), game(away: 2, phase: :final)).last).to eq([["win", "BBB"]])
    end

    it "gives nothing for a game already final at the first read" do
      final = game(home: 3, phase: :final)
      expect(play(final, final)).to eq([[], []])
    end

    it "doesn't repeat a win if the game reads as live again" do
      final = game(home: 1, phase: :final)
      expect(play(game(home: 1), final, game(home: 1), final).map(&:size)).to eq([0, 1, 0, 0])
    end
  end

  it "keeps each game's events apart" do
    other = ->(**fields) { game(teams: %w[CCC DDD], **fields) }
    events.call([game, other.call])
    found = events.call([game, other.call(home: 1, goals: [["CCC", 1, "05:00"]])])
    expect(found.map { |event| [event.game, event.name] }).to eq([[%w[CCC DDD], "goal"]])
  end
end
