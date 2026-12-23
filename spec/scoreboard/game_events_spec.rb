# frozen_string_literal: true

require_relative "../../lib/scoreboard"
require_relative "../support/synthetic_game"

RSpec.describe Scoreboard::GameEvents do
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

    it "plays nothing for a goal the feed credits to the other team" do
      before = game(**first_goal)
      before.goals.first.feed_id = "1-151"
      after = game(away: 1, goals: [["BBB", 1, "12:00"]])
      after.goals.first.feed_id = "1-151"

      expect(play(game, before, after)).to eq([[], [["goal", "AAA"]], []])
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

    it "gives another power play for a bigger advantage, and a kill when the short side gets a skater back" do
      five_on_three = game(code: "1351")
      expect(play(game, home_pp, five_on_three, home_pp, game)).to eq([
        [], [["power_play", "AAA"]], [["power_play", "AAA"]], [["penalty_kill", "BBB"]], [["penalty_kill", "BBB"]]
      ])
    end

    it "gives the scoring team its goal and the short team no kill when a goal ends a penalty" do
      five_on_three = game(code: "1351")
      scored = game(home: 1, goals: [["AAA", 1, "09:00"]], code: "1451")
      expect(play(game, five_on_three, scored).last).to eq([["goal", "AAA"]])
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
      expect(play(game, home_pp, game(code: "1541")).last).to eq([["power_play", "BBB"]])
    end
  end

  describe "games that leave the boards" do
    def over(*steps)
      events = Scoreboard::GameEvents.new
      steps.map { |(read, shown)| events.call([read], on_boards: shown ? [Scoreboard::GameKey.for(read)] : []).map { |e| [e.name, e.tri_code] } }
    end

    it "holds what changed while away until the game is back, once" do
      away_goal = game(away: 1, goals: [["BBB", 1, "09:00"]], code: "1451")
      expect(over([game, true], [game(code: "1351"), false], [away_goal, false], [away_goal, true], [away_goal, true]))
        .to eq([[], [], [], [["goal", "BBB"], ["power_play", "AAA"]], []])
    end

    it "counts several goals by one team as one event" do
      two = game(home: 2, goals: [["AAA", 1, "15:00"], ["AAA", 1, "09:00"]])
      expect(over([game, true], [two, false], [two, true]).last).to eq([["goal", "AAA"]])
    end

    it "gives a bigger advantage than the last time on a board a power play again" do
      expect(over([home_pp_game, true], [game(code: "1351"), false], [game(code: "1351"), true]).last).to eq([["power_play", "AAA"]])
    end

    it "gives the short team a kill when five-on-three has eased to five-on-four, with no goal" do
      expect(over([game(code: "1351"), true], [game(code: "1451"), false], [game(code: "1451"), true]).last).to eq([["penalty_kill", "BBB"]])
    end

    it "gives nothing for coming back with nothing changed" do
      expect(over([game(code: "1451"), true], [game(code: "1451"), false], [game(code: "1451"), true]).last).to eq([])
    end

    it "gives the win when the game ended off the boards and is back" do
      expect(over([game, true], [game(home: 1, phase: :final), false], [game(home: 1, phase: :final), true]).last).to eq([["win", "AAA"]])
    end

    def home_pp_game
      game(code: "1451")
    end
  end

  describe "the favorite's opponent" do
    let(:events) { Scoreboard::GameEvents.new(favorites: {nhl: "bbb"}) }

    def names(read)
      events.call([read]).map { |e| [e.name, e.tri_code] }
    end

    it "gets no animation, whatever the event" do
      names(game)
      expect(names(game(home: 1, goals: [["AAA", 1, "09:00"]], code: "1451"))).to eq([])
      expect(names(game(home: 1, phase: :final))).to eq([])
    end

    it "leaves the favorite's own events" do
      names(game(code: "1451"))
      expect(names(game(code: "1351", away: 0))).to eq([])
      expect(names(game(away: 1, goals: [["BBB", 1, "09:00"]]))).to eq([["goal", "BBB"], ["penalty_kill", "BBB"]])
    end

    it "plays both teams' events in a game without the favorite" do
      other = Scoreboard::GameEvents.new(favorites: {nhl: "ZZZ"})
      other.call([game])
      expect(other.call([game(home: 1, goals: [["AAA", 1, "09:00"]])]).map(&:name)).to eq(["goal"])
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
    expect(found.map { |event| [event.game.home, event.game.away, event.name] }).to eq([%w[CCC DDD goal]])
  end
end
