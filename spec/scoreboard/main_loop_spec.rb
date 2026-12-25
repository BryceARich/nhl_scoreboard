# frozen_string_literal: true

require "sports_ingest/nhl"
require "stringio"
require_relative "../../lib/scoreboard"

# Fakes for the loop: games in the shape it reads, and a display that records what it shows.
module LoopFakes
  Team = Struct.new(:tri_code, :score)
  Game = Struct.new(:name, :state, :home_team, :away_team) do
    def live? = state == :live

    def final? = state == :final

    def sport = Scoreboard::NHL::SPORT
  end

  # Records each game shown, in order, and the scroll step it was shown with.
  class RecordingDisplay
    attr_reader :shown, :steps

    def initialize
      @shown = []
      @steps = []
    end

    def show(game, step: 0)
      @shown << game
      @steps << step
    end
  end

  # Runs each read on its thread and waits for it, so a tick that starts a read also takes it.
  INLINE = ->(&work) { Thread.new(&work).tap(&:join) }

  # The poll waits the loop should ask for, by state, as SportsIngest::NHL::PollInterval gives them.
  POLL = ->(g) { {live: 10, pre: 60, final: nil}.fetch(g.state) }
end

RSpec.describe Scoreboard::MainLoop do
  let(:tick_seconds) { Scoreboard::MainLoop::SCROLL_SECONDS }

  def game(name, state: :pre, home_score: 0)
    LoopFakes::Game.new(name: name, state: state, home_team: LoopFakes::Team.new("AAA", home_score), away_team: LoopFakes::Team.new("BBB", 0))
  end

  def names_shown(draw)
    draw.map(&:name)
  end

  let(:display) { LoopFakes::RecordingDisplay.new }
  let(:picker) { Scoreboard::GamePicker.new(dwell: 10) }
  let(:logger) { StringIO.new }
  let(:games) { [] }
  let(:source_calls) { [] }
  let(:source) {
    -> {
      source_calls << true
      games.is_a?(Proc) ? games.call : games
    }
  }

  describe "while an animation plays" do
    def sleep_with(due)
      display.define_singleton_method(:frame_due_in) { due }
      build.tick(0)
    end

    it "wakes for the next frame when that's sooner than the scroll's" do
      expect(sleep_with(0.03)).to eq(0.03)
    end

    it "keeps the scroll's wake-up when the frame is later, or none is playing" do
      expect(sleep_with(0.32)).to eq(tick_seconds)
      expect(sleep_with(nil)).to eq(tick_seconds)
    end

    it "never spins on an overdue frame" do
      expect(sleep_with(0.0)).to eq(Scoreboard::MainLoop::MIN_SLEEP_SECONDS)
    end
  end

  def feed(source, poll: LoopFakes::POLL, name: "nhl")
    Scoreboard::Feed.new(name: name, source: source, poll_interval: poll)
  end

  def build(source: self.source)
    described_class.new(feeds: [feed(source)], display: display, picker: picker, logger: logger,
      spawner: LoopFakes::INLINE)
  end

  it "draws the chosen game and wakes every scroll tick when nothing needs a sooner read" do
    games.replace([game("pre", state: :pre)])
    loop_ = build
    expect(loop_.tick(0)).to eq(tick_seconds)
    expect(display.shown.map { |boards| boards.map(&:name) }).to eq([["pre"]])
  end

  it "wakes every scroll tick for a live game too" do
    games.replace([game("live", state: :live)])
    expect(build.tick(0)).to eq(tick_seconds)
  end

  it "reads again only once the poll interval is up" do
    games.replace([game("pre", state: :pre)])
    loop_ = build
    loop_.tick(0)
    loop_.tick(9)
    expect(source_calls.size).to eq(1)
    loop_.tick(60)
    expect(source_calls.size).to eq(2)
  end

  it "rereads every idle period when every game is final" do
    games.replace([game("done", state: :final)])
    loop_ = build
    loop_.tick(0)
    300.step(by: 10, to: 290) { |t| loop_.tick(t) }
    expect(source_calls.size).to eq(1)
    loop_.tick(300)
    expect(source_calls.size).to eq(2)
  end

  it "keeps the last games on the panels when a read fails, and backs off" do
    failing = false
    flaky = -> do
      source_calls << true
      raise SocketError, "no route to host" if failing
      [game("live", state: :live)]
    end
    loop_ = build(source: flaky)
    loop_.tick(0)
    failing = true
    loop_.tick(10)
    expect(display.shown.map { |boards| boards.map(&:name) }).to eq([["live"], ["live"]])
    expect(logger.string).to include("read failed (SocketError: no route to host)")
  end

  it "logs how long each successful read took" do
    loop_ = build
    loop_.tick(0)

    expect(logger.string).to match(/scoreboard: read took \d+\.\d{2}s/)
  end

  it "retries after 5, 10, 20 seconds while the source stays down, capped at 300" do
    failing = -> {
      source_calls << true
      raise IOError, "down"
    }
    loop_ = build(source: failing)
    loop_.tick(0)
    expect(source_calls.size).to eq(1)
    loop_.tick(4)
    expect(source_calls.size).to eq(1)
    loop_.tick(5)
    expect(source_calls.size).to eq(2)
    loop_.tick(14)
    expect(source_calls.size).to eq(2)
    loop_.tick(15)
    expect(source_calls.size).to eq(3)
    loop_.tick(35)
    expect(source_calls.size).to eq(4)
    (1..10).each { |i| loop_.tick(1000 * i) }
    expect(logger.string.lines.last).to include("retry in 300s")
  end

  it "goes back to normal polling as soon as a read works again" do
    attempts = 0
    recovering = -> do
      attempts += 1
      raise IOError, "down" if attempts == 1
      [game("pre", state: :pre)]
    end
    loop_ = build(source: recovering)
    loop_.tick(0)
    loop_.tick(5)
    loop_.tick(5)
    loop_.tick(65)
    expect(attempts).to eq(3)
  end

  it "blanks the boards when the day has no games, and checks again every dwell until the idle read is due" do
    loop_ = build
    expect(loop_.tick(0)).to eq(tick_seconds)
    expect(display.shown).to eq([[]])
    loop_.tick(300)
    expect(source_calls.size).to eq(2)
  end

  it "picks up a game that starts mid-run and shows its score change on the next read" do
    loop_ = build
    loop_.tick(0)
    games.replace([game("live", state: :live, home_score: 0)])
    loop_.tick(300)
    games.replace([game("live", state: :live, home_score: 1)])
    loop_.tick(310)
    expect(display.shown.map { |boards| boards.map { |g| g.home_team.score } }).to eq([[], [0], [1]])
  end

  it "keeps a final game on the boards for one dwell after it is seen final, then drops it" do
    games.replace([game("done", state: :final), game("pre", state: :pre)])
    loop_ = build
    loop_.tick(0)
    expect(names_shown(display.shown.last)).to eq(%w[done pre])
    loop_.tick(10)
    expect(names_shown(display.shown.last)).to eq(%w[pre])
    expect(source_calls.size).to eq(1)
  end

  it "blanks the boards once the last game's dwell is up, and treats a rematch on a later day as new" do
    games.replace([game("done", state: :final)])
    loop_ = build
    loop_.tick(0)
    expect(display.shown.last.size).to eq(1)
    loop_.tick(10)
    expect(display.shown.last).to eq([])
    # The next day's read has no games yet, then the same two teams play again: the old final must
    # not drop the new one at once.
    games.replace([])
    loop_.tick(300)
    games.replace([game("again", state: :final)])
    loop_.tick(600)
    expect(names_shown(display.shown.last)).to eq(%w[again])
    loop_.tick(610)
    expect(display.shown.last).to eq([])
  end

  describe "the favorite's final game (C1-15)" do
    let(:picker) { Scoreboard::GamePicker.new(favorites: {nhl: "COL"}, dwell: 10, board_count: 2) }

    # A game with both scores, for the favorite's side: COL at home or away, against BBB.
    def scored(name, state:, home: ["COL", 0], away: ["BBB", 0])
      LoopFakes::Game.new(name: name, state: state, home_team: LoopFakes::Team.new(*home), away_team: LoopFakes::Team.new(*away))
    end

    it "keeps the favorite on its board after a win, with no refresh" do
      games.replace([scored("won", state: :final, home: ["COL", 4], away: ["BBB", 1]), game("pre", state: :pre)])
      loop_ = build
      loop_.tick(0)
      loop_.tick(10)
      loop_.tick(600)
      expect(names_shown(display.shown.last)).to eq(%w[won pre])
    end

    it "keeps a favorite that won as the away side on its board" do
      games.replace([scored("won", state: :final, home: ["BBB", 1], away: ["COL", 3]), game("pre", state: :pre)])
      loop_ = build
      loop_.tick(0)
      loop_.tick(600)
      expect(names_shown(display.shown.last)).to eq(%w[won pre])
    end

    it "drops the favorite at once after a loss, and keeps the other games on the rotation" do
      games.replace([scored("lost", state: :final, home: ["COL", 1], away: ["BBB", 4]), game("pre", state: :pre)])
      loop_ = build
      loop_.tick(0)
      expect(names_shown(display.shown.last)).to eq(%w[pre])
    end

    it "still drops a final game that isn't the favorite's after one dwell" do
      games.replace([game("done", state: :final), scored("won", state: :final, home: ["COL", 4], away: ["BBB", 1])])
      loop_ = build
      loop_.tick(0)
      expect(names_shown(display.shown.last)).to eq(%w[won done])
      loop_.tick(10)
      expect(names_shown(display.shown.last)).to eq(%w[won])
    end
  end

  it "scrolls the ticker one column per tick, from the first tick" do
    games.replace([game("live", state: :live)])
    loop_ = build
    loop_.tick(5)
    loop_.tick(5 + tick_seconds)
    loop_.tick(5 + (3 * tick_seconds))
    expect(display.steps).to eq([0, 1, 3])
  end

  it "scrolls on its own clock, so a read or a rotation doesn't reset the ticker" do
    games.replace([game("pre", state: :pre)])
    loop_ = build
    loop_.tick(0)
    loop_.tick(10)
    expect(source_calls.size).to eq(1) # the pre-game read waits 60 s
    expect(display.steps.last).to eq(100)
  end

  it "moves a goal across its band on a real display, once it has scrolled in" do
    font = Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__))
    goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
    live = Scoreboard::NHL::GameState.new(
      phase: :regulation, period: 1, period_type: :regulation, clock: "12:34",
      home_team: Scoreboard::NHL::GameState::Team.new(tri_code: "COL", score: 1),
      away_team: Scoreboard::NHL::GameState::Team.new(tri_code: "CHI", score: 0),
      goals: [goal]
    )
    matrix = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1))
    layout = Object.new.tap { |nothing| nothing.define_singleton_method(:draw) { |*, **| nil } }
    real = Scoreboard::GameDisplay.new(matrix, layout, {}, ticker: Scoreboard::Ticker.new(font),
      grid: Scoreboard::BoardGrid.new(boards: 1, columns: 1))
    # The goal is scored after the game first shows, so it scrolls; goals there at the first read are history.
    current = live.with(goals: [])
    loop_ = described_class.new(feeds: [feed(-> { [current] }, poll: ->(_game) { 1 })], display: real, picker: Scoreboard::GamePicker.new(dwell: 10),
      logger: logger, spawner: LoopFakes::INLINE)
    band_lit = -> {
      canvas = matrix.canvas
      (24...32).any? { |y| (0...64).any? { |x| canvas.pixel(x, y).any?(&:positive?) } }
    }

    loop_.tick(0)
    current = live
    loop_.tick(1) # the read sees the goal at step 10; it enters from the right edge at step 0
    expect(band_lit.call).to be(false)
    loop_.tick(3) # step 30: 20 columns in
    expect(band_lit.call).to be(true)
  end

  it "wakes ten times a second through run, with the sleeper" do
    games.replace([game("pre", state: :pre)])
    slept = []
    loop_ = build
    count = 0
    sleeper = ->(seconds) {
      slept << seconds
      throw :done if (count += 1) == 3
    }
    catch(:done) { loop_.run(sleeper: sleeper) }
    expect(slept).to eq([tick_seconds] * 3)
  end

  describe "with a delay (C1-12)" do
    def build_delayed(delay:, source: self.source, poll: LoopFakes::POLL)
      described_class.new(feeds: [feed(source, poll: poll)], display: display, picker: picker, logger: logger, delay: delay,
        spawner: LoopFakes::INLINE)
    end

    it "shows the boards nothing until the first read is delay seconds old" do
      games.replace([game("live", state: :live)])
      loop_ = build_delayed(delay: 30)
      loop_.tick(0)
      loop_.tick(29.9)
      expect(display.shown.map { |boards| names_shown(boards) }).to eq([[], []])
      loop_.tick(30)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end

    it "shows a state at its collection time plus the delay, with its score, clock and goals together" do
      live = game("live", state: :live, home_score: 0)
      games.replace([live])
      loop_ = build_delayed(delay: 30, poll: ->(_g) { 10 })
      loop_.tick(0)
      games.replace([game("live", state: :live, home_score: 1)])
      loop_.tick(10)
      loop_.tick(29)
      expect(display.shown.last).to eq([])
      loop_.tick(30)
      expect(display.shown.last.map { |g| g.home_team.score }).to eq([0])
      loop_.tick(40)
      expect(display.shown.last.map { |g| g.home_team.score }).to eq([1])
    end

    it "plays the goal sound when the delayed board shows the goal, not when the feed has it (C1-30)" do
      plays = []
      sound = Object.new.tap { |o| o.define_singleton_method(:play) { plays << true } }
      font = Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__))
      matrix = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1))
      real = Scoreboard::GameDisplay.for_font(matrix, font, Scoreboard::LogoLibrary.load, grid: Scoreboard::BoardGrid.new(boards: 1, columns: 1), sound: sound)
      goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
      state = lambda do |goals|
        Scoreboard::NHL::GameState.new(phase: :regulation, period: 1, period_type: :regulation, clock: "10:00",
          home_team: Scoreboard::NHL::GameState::Team.new(tri_code: "COL", score: 0),
          away_team: Scoreboard::NHL::GameState::Team.new(tri_code: "CHI", score: goals.size), goals: goals)
      end
      games.replace([state.call([])])
      loop_ = described_class.new(feeds: [feed(source, poll: ->(_g) { 10 })], display: real, picker: picker, logger: logger, delay: 30,
        spawner: LoopFakes::INLINE)
      loop_.tick(0)
      loop_.tick(10)
      games.replace([state.call([goal])])
      loop_.tick(20) # the goal is read at 20 and reaches the board at 50
      loop_.tick(30) # the board shows the game, goal-less
      expect(plays).to be_empty
      loop_.tick(49)
      expect(plays).to be_empty # the feed has had the goal for 29 s; the board still holds it back
      loop_.tick(50)
      expect(plays.size).to eq(1)
      loop_.tick(51)
      expect(plays.size).to eq(1)
    end

    it "still polls by the newest read, not the delayed one" do
      games.replace([game("live", state: :live)])
      loop_ = build_delayed(delay: 30)
      loop_.tick(0)
      loop_.tick(10)
      expect(source_calls.size).to eq(2)
    end

    it "holds a final game for one dwell from when the delayed boards first show it final" do
      games.replace([game("done", state: :final)])
      loop_ = build_delayed(delay: 30)
      loop_.tick(0)
      loop_.tick(30)
      expect(names_shown(display.shown.last)).to eq(%w[done])
      loop_.tick(39)
      expect(names_shown(display.shown.last)).to eq(%w[done])
      loop_.tick(40)
      expect(display.shown.last).to eq([])
    end

    it "keeps the last good read on the boards when a read fails under a delay" do
      failing = false
      flaky = -> do
        source_calls << true
        raise SocketError, "no route to host" if failing
        [game("live", state: :live)]
      end
      loop_ = build_delayed(delay: 30, source: flaky)
      loop_.tick(0)
      failing = true
      loop_.tick(10)
      loop_.tick(30)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end
  end

  # The reads here block until the spec answers them, on real threads. Answering a read waits for its
  # thread to end, so nothing depends on timing and nothing sleeps.
  describe "while a read is slow (C1-26)" do
    let(:threads) { [] }
    let(:answers) { Thread::Queue.new }
    let(:now) { [0.0] }
    let(:blocking) {
      -> {
        answer = answers.pop
        raise answer if answer.is_a?(Exception)

        answer
      }
    }

    after { threads.each(&:kill).each(&:join) }

    def build_blocking(display: self.display, picker: self.picker, poll: LoopFakes::POLL, delay: 0)
      spawner = ->(&work) { Thread.new(&work).tap { |thread| threads << thread } }
      described_class.new(feeds: [feed(blocking, poll: poll)], display: display, picker: picker, logger: logger,
        delay: delay, clock: -> { now.first }, spawner: spawner)
    end

    # Lets the running read return +games+ (or raise it), +after+ seconds on the loop's clock.
    def answer(games, after: 0)
      now[0] += after
      answers << games
      threads.last.join
    end

    def pair(name, home, away)
      LoopFakes::Game.new(name: name, state: :live, home_team: LoopFakes::Team.new(home, 0), away_team: LoopFakes::Team.new(away, 0))
    end

    it "draws blank boards, without waiting, until the first read finishes" do
      loop_ = build_blocking
      loop_.tick(0)
      loop_.tick(0.1)
      expect(display.shown).to eq([[], []])
      expect(threads.size).to eq(1)

      answer([game("live", state: :live)])
      loop_.tick(0.2)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end

    it "keeps scrolling and gives each board its full dwell while the next read runs" do
      three = [pair("a", "AAA", "BBB"), pair("b", "CCC", "DDD"), pair("c", "EEE", "FFF")]
      loop_ = build_blocking(picker: Scoreboard::GamePicker.new(dwell: 10, board_count: 1))
      loop_.tick(0)
      answer(three)
      times = (1..400).map { |i| i / 10.0 }
      times.each { |time| loop_.tick(time) }

      expect(threads.size).to eq(2) # the second read started at 10 s and is still running
      expect(display.steps.drop(1)).to eq((1..400).to_a)
      holds = display.shown.drop(1).map { |boards| names_shown(boards) }.chunk_while { |x, y| x == y }.to_a
      expect(holds.map { |frames| frames.first.first }.first(4)).to eq(%w[a b c a])
      expect(holds.first(3).map(&:size)).to all(be_within(1).of(100))
    end

    it "keeps rotating the stats and scrolling a goal on a real display" do
      font = Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__))
      goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
      state = Scoreboard::NHL::GameState.new(
        phase: :regulation, period: 1, period_type: :regulation, clock: "12:34",
        home_team: Scoreboard::NHL::GameState::Team.new(tri_code: "COL", score: 1),
        away_team: Scoreboard::NHL::GameState::Team.new(tri_code: "CHI", score: 0),
        goals: []
      )
      matrix = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1))
      layout = Object.new.tap { |nothing| nothing.define_singleton_method(:draw) { |*, **| nil } }
      ticks = []
      stats = Object.new.tap do |line|
        line.define_singleton_method(:rotates?) { |_state| true }
        line.define_singleton_method(:draw) { |_canvas, _state, tick:, **| ticks << tick }
      end
      real = Scoreboard::GameDisplay.new(matrix, layout, {}, ticker: Scoreboard::Ticker.new(font),
        grid: Scoreboard::BoardGrid.new(boards: 1, columns: 1), bottom_line: stats,
        stat_rotation: Scoreboard::StatRotation.new(seconds: 5, clock: -> { now.first }))
      loop_ = build_blocking(display: real, poll: ->(_game) { 10 })
      band = -> { (24...32).map { |y| (0...64).map { |x| matrix.canvas.pixel(x, y) } } }
      tick = ->(time) {
        now[0] = time
        loop_.tick(time)
      }

      tick.call(0)
      answer([state])
      [0.1, 5.2, 10.1].each { |time| tick.call(time) }
      expect(threads.size).to eq(2) # blocked from here on, until it is answered
      tick.call(15.2)
      expect(ticks.uniq.size).to be >= 3

      answer([state.with(goals: [goal])])
      tick.call(15.3) # the goal is queued at the right edge
      tick.call(18.3)
      early = band.call
      tick.call(25.3) # the next read is due, and blocks
      tick.call(25.4)
      expect(threads.size).to eq(3)
      tick.call(18.3 + 7.5)
      expect(band.call).not_to eq(early)
    end

    describe "the wait before the next read, by game phase (the gem's PollInterval)" do
      # A game in a phase, with the teams the picker needs.
      def phased(phase, home: "AAA")
        Struct.new(:phase, :home_team, :away_team) do
          def live? = %i[regulation overtime shootout intermission].include?(phase)

          def final? = phase == :final

          def sport = Scoreboard::NHL::SPORT
        end.new(phase, LoopFakes::Team.new(home, 0), LoopFakes::Team.new("ZZZ", 0))
      end

      # Starts a read at 0 that returns +games+ after +took+ seconds, then ticks every second and
      # says when the next read starts.
      def next_read_at(games, took: 0)
        started = described_class.new(feeds: [feed(blocking, poll: ->(game) { SportsIngest::NHL::PollInterval.for_phase(game.phase) })],
          display: display, picker: picker, logger: logger,
          clock: -> { now.first }, spawner: ->(&work) { Thread.new(&work).tap { |thread| threads << thread } })
        started.tick(0)
        answer(games, after: took)
        (0..400).each do |time|
          started.tick(time)
          return time if threads.size == 2 && time >= took
        end
        nil
      end

      {
        "before the game" => [[:pre], 60],
        "in a period" => [[:regulation], 10],
        "in overtime" => [[:overtime], 10],
        "in a shootout" => [[:shootout], 10],
        "in an intermission" => [[:intermission], 30],
        "after the game, when every game is final" => [[:final], 300],
        "with a game starting soon and another final" => [[:pre, :final], 60],
        "with a game on and another before its start" => [[:pre, :regulation], 10],
        "with no games" => [[], 300]
      }.each do |name, (phases, wait)|
        it "waits #{wait}s #{name}" do
          games = phases.each_with_index.map { |phase, i| phased(phase, home: "T#{i}") }
          expect(next_read_at(games)).to eq(wait)
        end
      end

      it "counts the wait from when the read started, not when it finished" do
        expect(next_read_at([phased(:regulation)], took: 4)).to eq(10)
      end

      it "reads again as soon as it can when a read takes longer than the wait" do
        expect(next_read_at([phased(:regulation)], took: 12)).to eq(12)
      end
    end

    it "never runs two reads at once, however long one takes" do
      loop_ = build_blocking
      [0, 10, 60, 120, 299].each { |time| loop_.tick(time) }
      expect(threads.size).to eq(1)
    end

    it "logs how long a slow read took, once it finishes" do
      loop_ = build_blocking
      loop_.tick(0)
      answer([], after: 12.5)
      loop_.tick(12.5)
      expect(logger.string).to include("scoreboard: read took 12.50s")
    end

    it "keeps the last games when a read fails late, and counts the backoff from when it started" do
      loop_ = build_blocking
      loop_.tick(0)
      answer([game("live", state: :live)])
      loop_.tick(0)
      loop_.tick(10)
      loop_.tick(12)
      answer(SocketError.new("no route to host"))
      loop_.tick(12.1)
      expect(names_shown(display.shown.last)).to eq(%w[live])
      expect(logger.string).to include("read failed (SocketError: no route to host)", "retry in 5s")

      loop_.tick(14.9)
      expect(threads.size).to eq(2)
      loop_.tick(15)
      expect(threads.size).to eq(3)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end

    it "stamps a delayed read with the time it started" do
      loop_ = build_blocking(delay: 30)
      loop_.tick(0)
      answer([game("live", state: :live)], after: 8)
      loop_.tick(8)
      loop_.tick(29.9)
      expect(display.shown.last).to eq([])
      loop_.tick(30)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end

    it "shows a read that takes longer than the delay as soon as it finishes" do
      loop_ = build_blocking(delay: 5)
      loop_.tick(0)
      loop_.tick(7)
      expect(display.shown.last).to eq([])
      answer([game("live", state: :live)])
      loop_.tick(8)
      expect(names_shown(display.shown.last)).to eq(%w[live])
    end

    it "shows its own copy of the games, so a source that reuses its list can't change a read" do
      list = [game("first", state: :live)]
      loop_ = build_blocking
      loop_.tick(0)
      answer(list)
      loop_.tick(0.1)
      list << game("half-built", state: :live)
      loop_.tick(0.2)
      expect(names_shown(display.shown.last)).to eq(%w[first])
    end

    it "logs a hung read, stops it, keeps the last games and reads again" do
      loop_ = build_blocking
      loop_.tick(0)
      answer([game("live", state: :live)])
      loop_.tick(0)
      loop_.tick(10) # this read hangs
      loop_.tick(40)
      expect(logger.string).to include("read still running after 30s")
      loop_.tick(310)
      expect(logger.string).to include("read hung for 300s; stopping it")
      threads.last.join
      loop_.tick(310.1)
      expect(logger.string).to include("read failed (Scoreboard::Error: no answer after 300s, read stopped)", "retry in 5s")
      expect(names_shown(display.shown.last)).to eq(%w[live])

      loop_.tick(315)
      expect(threads.size).to eq(2)
      loop_.tick(315.1)
      expect(threads.size).to eq(3)
      answer([game("back", state: :live)])
      loop_.tick(316)
      expect(names_shown(display.shown.last)).to eq(%w[back])
    end

    it "ends the process on an error the read can't recover from" do
      loop_ = build_blocking
      loop_.tick(0)
      threads.last.report_on_exception = false
      now[0] = 1
      answers << NotImplementedError.new("not a StandardError")
      expect { threads.last.join }.to raise_error(NotImplementedError)
      expect { loop_.tick(1) }.to raise_error(NotImplementedError)
      threads.clear # joining it again would raise again
    end

    it "lets an error in drawing end the process while a read runs" do
      broken = Object.new.tap { |bad| bad.define_singleton_method(:show) { |*, **| raise TypeError, "bad frame" } }
      expect { build_blocking(display: broken).tick(0) }.to raise_error(TypeError, "bad frame")
    end
  end
end
