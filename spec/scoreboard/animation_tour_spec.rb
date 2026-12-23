# frozen_string_literal: true

require "stringio"
require "tmpdir"
require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::AnimationTour do
  let(:library) { Scoreboard::AnimationLibrary.new(logger: StringIO.new) }
  let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1)) }
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:now) { [100.0] }
  let(:clock) { -> { now.first } }
  let(:display) { Scoreboard::GameDisplay.for_font(matrix, font, Scoreboard::LogoLibrary.load, clock: clock) }
  let(:state) { Scoreboard::NHL::GameState.load(File.expand_path("../../assets/demo_game.json", __dir__)) }
  let(:out) { StringIO.new }
  let(:sleeper) { ->(seconds) { now[0] += seconds } }
  let(:tour) { described_class.new(display: display, library: library, state: state, pause: 0.5, out: out, clock: clock, sleeper: sleeper) }

  def lit(canvas)
    (0...canvas.height).any? { |y| (0...canvas.width).any? { |x| canvas.pixel(x, y) != [0, 0, 0] } }
  end

  describe ".plan" do
    it "plays all four events for a team, in order, whatever the case" do
      entries = described_class.plan(library, Scoreboard::NHL::SPORT, team: "col")

      expect(entries.map(&:to_a)).to eq(%w[goal win power_play penalty_kill].map { |event| ["COL", event] })
    end

    it "plays one event" do
      expect(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL", event: "goal").map(&:to_a)).to eq([%w[COL goal]])
    end

    it "plays every team with --all" do
      entries = described_class.plan(library, Scoreboard::NHL::SPORT, all: true)

      expect(entries.size).to eq(32 * 4)
      expect(entries.first.to_a).to eq(%w[ANA goal])
    end

    it "plays one event for every team with --all and an event" do
      expect(described_class.plan(library, Scoreboard::NHL::SPORT, all: true, event: "win").map(&:event).uniq).to eq(["win"])
    end

    it "names an unknown team and lists the valid ones" do
      expect { described_class.plan(library, Scoreboard::NHL::SPORT, team: "XYZ") }.to raise_error(Scoreboard::Error, /no team "XYZ".*COL/)
    end

    it "names an unknown event and lists the valid ones" do
      expect { described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL", event: "foo") }
        .to raise_error(Scoreboard::Error, /no event "foo".*goal, win, power_play, penalty_kill/)
    end

    it "says when a team has no file for an event" do
      empty = Scoreboard::AnimationLibrary.new(Dir.mktmpdir, logger: StringIO.new)

      expect { described_class.plan(empty, Scoreboard::NHL::SPORT, team: "COL", event: "goal") }.to raise_error(Scoreboard::Error, /no goal animation file for COL/)
    end

    it "skips a team with no file under --all" do
      empty = Scoreboard::AnimationLibrary.new(Dir.mktmpdir, logger: StringIO.new)

      expect(described_class.plan(empty, Scoreboard::NHL::SPORT, all: true)).to eq([])
    end

    it "needs a team or --all, not both" do
      expect { described_class.plan(library, Scoreboard::NHL::SPORT) }.to raise_error(Scoreboard::Error, /team/)
      expect { described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL", all: true) }.to raise_error(Scoreboard::Error, /not both/)
    end
  end

  describe "#run" do
    it "plays each animation through GameDisplay#play on the first board, labelling it" do
      played = []
      allow(display).to receive(:play).and_wrap_original do |original, animation, board:|
        played << [animation, board]
        original.call(animation, board: board)
      end

      tour.run(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL"))

      expect(played.map(&:last)).to eq([0, 0, 0, 0])
      expect(played.map(&:first)).to eq(%w[goal win power_play penalty_kill].map { |event| library.find(Scoreboard::NHL::SPORT, "COL", event) })
      expect(out.string.lines.map(&:strip)).to eq(["COL goal (1 of 4)", "COL win (2 of 4)", "COL power_play (3 of 4)", "COL penalty_kill (4 of 4)"])
      expect(display.animations.playing?(0)).to be(false)
    end

    it "waits the pause between animations, but not after the last" do
      def elapsed(pause)
        now[0] = 100.0
        described_class.new(display: display, library: library, state: state, pause: pause, out: out, clock: clock, sleeper: sleeper)
          .run(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL"))
        now.first - 100.0
      end

      # Three gaps between four animations.
      expect(elapsed(2.5) - elapsed(0.5)).to be_within(0.5).of(6.0)
    end

    it "shows the team's scoreboard between animations, then blanks the boards at the end" do
      frames = []
      described_class.new(display: display, library: library, state: state, pause: 0.5, out: out, clock: clock, sleeper: sleeper,
        publish: ->(canvas) { frames << canvas.dup }).run(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL", event: "goal"))

      expect(lit(frames.first)).to be(true)
      expect(lit(frames.last)).to be(false)
    end

    it "stops on Ctrl-C and leaves the boards blank" do
      published = []
      calls = 0
      interrupting = ->(seconds) {
        calls += 1
        raise Interrupt if calls == 3
        now[0] += seconds
      }
      described_class.new(display: display, library: library, state: state, out: out, clock: clock, sleeper: interrupting,
        publish: ->(canvas) { published << canvas.dup }).run(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL"), repeat: true)

      expect(out.string).to include("stopped")
      expect(lit(published.last)).to be(false)
    end

    it "goes round again with repeat" do
      rounds = 0
      allow(display).to receive(:play).and_wrap_original do |original, animation, board:|
        rounds += 1
        raise Interrupt if rounds > 3
        original.call(animation, board: board)
      end

      tour.run(described_class.plan(library, Scoreboard::NHL::SPORT, team: "COL", event: "goal"), repeat: true)

      expect(rounds).to eq(4)
    end

    it "needs a state or a sport" do
      expect { described_class.new(display: display, library: library) }.to raise_error(ArgumentError, "give a state or a sport")
    end

    it "rejects a negative pause" do
      expect { described_class.new(display: display, library: library, state: state, pause: -1) }.to raise_error(ArgumentError)
    end
  end
end
