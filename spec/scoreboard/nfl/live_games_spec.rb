# frozen_string_literal: true

require "json"
require "sports_ingest/nfl"
require "stringio"

RSpec.describe Scoreboard::NFL::LiveGames do
  subject(:live) { described_class.new(plays: ->(_id) { read_plays }, clock: -> { time.first }, logger: log) }

  let(:time) { [0] }
  let(:log) { StringIO.new }
  let(:plays) { [] }
  let(:reads) { [] }
  let(:failing) { [false] }

  def read_plays
    reads << true
    raise IOError, "down" if failing.first

    plays.dup
  end

  def score(phase: :in_progress, home: 0, away: 0, possession: :home, down: 2)
    started = phase != :pre
    SportsIngest::NFL::GameScore.new(id: "1", start_time: Time.utc(2026, 12, 27, 18), phase: phase,
      home_team: {id: "12", tri_code: "KC", score: (home if started)},
      away_team: {id: "7", tri_code: "DEN", score: (away if started)}, possession: possession, down: down)
  end

  def play(id, *marks, home: 0, away: 0)
    SportsIngest::NFL::Play.new(id: id.to_s, sequence: id, quarter: 2, seconds_remaining: 252, type_id: "5", type: "Rush",
      text: "", team_id: "12", down: 1, distance: 10, yards_to_endzone: 50, home_score: home, away_score: away, marks: marks)
  end

  def mark(kind, team = "7", player = nil) = {kind: kind, team_id: team, player: player}

  def read(**fields) = live.call([score(**fields)]).first

  def names(state) = state.events.map { |event| [event.tri_code, event.kind] }

  before { read(phase: :pre, possession: nil, down: nil) }

  it "reports a score with its team, player, quarter and clock" do
    plays << play(1, mark(:touchdown, "7", "Sam Doe"), away: 7)
    state = read(away: 7)

    expect(state.events.map(&:to_a)).to eq([["1-touchdown", "DEN", "touchdown", "Sam Doe", 2, "4:12"]])
    expect(state.sport.ticker_text(state.events.first, favorite: false)).to eq("Touchdown (DEN) Sam Doe 4:12 Q2")
    expect(state.sport.ticker_text(state.events.first, favorite: true)).to eq("BRONCOS TOUCHDOWN!!! Sam Doe 4:12 Q2")
  end

  it "reads the plays again for a few polls after a change, then leaves them" do
    5.times { read }

    expect(reads.size).to eq(3)
  end

  it "reads them again when possession changes, a new set of downs starts, or a minute passes" do
    3.times { read }
    [-> { read(possession: :away) }, -> { read(possession: :away, down: 1) }].each do |change|
      expect { 4.times { change.call } }.to change(reads, :size).by(3)
    end
    time[0] = 60

    expect { 2.times { read(possession: :away, down: 1) } }.to change(reads, :size).by(1)
  end

  it "keeps reading while the plays are behind the score" do
    6.times { read(home: 3) }
    expect(reads.size).to eq(6)

    plays << play(1, mark(:field_goal, "12"), home: 3)
    3.times { read(home: 3) }
    expect(reads.size).to eq(7)
  end

  it "stops after a limit when the plays stay behind" do
    40.times { read(home: 3) }

    expect(reads.size).to eq(described_class::MAX_READS)
  end

  it "keeps the score and earlier events when a read fails, and retries" do
    plays << play(1, mark(:field_goal), away: 3)
    read(away: 3)
    plays << play(2, mark(:interception), away: 3)
    failing[0] = true
    state = read(away: 3, possession: :away)

    expect([state.away_team.score, names(state)]).to eq([3, [["DEN", "field_goal"]]])
    expect(log.string).to include("plays read for game 1 failed")
    expect(live.pending?(state)).to be(true)

    failing[0] = false
    expect(names(read(away: 3, possession: :away))).to eq([["DEN", "field_goal"], ["DEN", "interception"]])
  end

  describe "a slow read" do
    subject(:live) { described_class.new(plays: ->(_id) { slow_read }, clock: -> { time.first }, logger: log, wait: 0.05) }

    let(:gate) { Queue.new }
    let(:started) { [] }

    def slow_read
      started << Thread.current
      gate.pop
      plays.dup
    end

    after { gate.close }

    it "doesn't hold up the score, isn't started twice, and is taken when it finishes" do
      plays << play(1, mark(:field_goal), away: 3)
      began = Process.clock_gettime(Process::CLOCK_MONOTONIC)
      states = Array.new(3) { read(away: 3) }

      expect(Process.clock_gettime(Process::CLOCK_MONOTONIC) - began).to be < 1
      expect([states.last.away_team.score, states.last.events]).to eq([3, []])
      expect(started.size).to eq(1)
      expect(live.pending?(states.last)).to be(true)

      gate << true
      started.first.join

      expect(names(read(away: 3))).to eq([["DEN", "field_goal"]])
    end
  end

  it "checks again a minute after giving up on a change" do
    40.times { read(home: 3) }
    time[0] = 60

    expect { read(home: 3) }.to change(reads, :size).by(1)
  end

  it "holds the win until the plays reach the final score" do
    events = Scoreboard::GameEvents.new
    played = -> { events.call([read(phase: :final, home: 3)]).map(&:name) }
    events.call([read])

    expect(played.call).to eq([])

    plays << play(1, mark(:field_goal, "12"), home: 3)

    expect(played.call).to eq(%w[field_goal win])
  end

  it "leaves a name that arrives late off, so the ticker doesn't call it a correction" do
    plays << play(1, mark(:field_goal), away: 3)
    first = read(away: 3).events
    plays[0] = play(1, mark(:field_goal, "7", "Sam Doe"), away: 3)

    expect(read(away: 3).events).to eq(first)
  end

  it "takes what had happened before a restart as history" do
    restarted = described_class.new(plays: ->(_id) { plays.dup }, clock: -> { 0 })
    plays << play(1, mark(:field_goal), away: 3)

    expect(restarted.call([score(away: 3)]).first.events).to eq([])

    plays << play(2, mark(:safety, "12"), home: 2, away: 3)
    expect(names(restarted.call([score(home: 2, away: 3)]).first)).to eq([["KC", "safety"]])
  end

  it "reads nothing for a game first seen over" do
    described_class.new(plays: ->(_id) { raise "read" }, logger: log).call([score(phase: :final, home: 3)])

    expect(log.string).to eq("")
  end

  describe "with the shared event rules" do
    let(:events) { Scoreboard::GameEvents.new(favorites: favorites) }
    let(:favorites) { {} }

    def played(**fields) = events.call([read(**fields)]).map { |event| [event.tri_code, event.name] }

    before { played }

    it "plays a turnover returned for a touchdown as both, once" do
      plays << play(1, mark(:interception), mark(:touchdown), away: 7)

      expect(played(away: 7)).to eq([["DEN", "interception"], ["DEN", "touchdown"]])
      expect(played(away: 7)).to eq([])
    end

    it "plays a later two-point try on the same play, and nothing for an overturned one" do
      plays << play(1, mark(:touchdown), away: 6)
      played(away: 6)
      plays[0] = play(1, mark(:touchdown), mark(:two_point), away: 8)
      expect(played(away: 8)).to eq([["DEN", "two_point"]])

      plays[0] = play(1)
      expect(played(away: 0)).to eq([])
    end

    it "plays the win when the game ends, and none for a tie" do
      plays << play(1, home: 10, away: 3)

      expect(played(phase: :final, home: 10, away: 3)).to eq([["KC", "win"]])
      expect(Scoreboard::NFL::EventRules.new.changes(read(phase: :final, home: 3, away: 3))).to eq([])
    end

    context "with a favorite" do
      let(:favorites) { {nfl: "KC"} }

      it "plays nothing for the team playing it" do
        plays << play(1, mark(:field_goal), away: 3)

        expect(played(away: 3)).to eq([])
      end
    end

    it "waits for a delayed read" do
      delayed = Scoreboard::DelayedGames.new(delay: 30)
      delayed.record(0, [read])
      plays << play(1, mark(:field_goal), away: 3)
      delayed.record(10, [read(away: 3)])

      expect([delayed.at(39).first.events.size, delayed.at(40).first.events.size]).to eq([0, 1])
    end
  end

  it "keeps the events through a recording" do
    plays << play(1, mark(:field_goal, "7", "Sam Doe"), away: 3)
    state = read(away: 3)

    expect(Scoreboard::NFL::GameState.from_h(JSON.parse(JSON.generate(state.as_hash)))).to eq(state)
  end
end
