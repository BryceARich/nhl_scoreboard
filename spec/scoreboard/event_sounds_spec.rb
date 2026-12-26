# frozen_string_literal: true

require "tmpdir"
require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::EventSounds do
  # Records each play instead of making a noise.
  let(:player) do
    Class.new do
      attr_reader :plays

      def initialize = @plays = []

      def play(file, favorite: false) = @plays << [File.basename(File.dirname(file)) + "/" + File.basename(file), favorite]
    end.new
  end
  let(:committed) { Dir.mktmpdir }
  let(:override) { Dir.mktmpdir }
  let(:event) { Scoreboard::GameEvents::Event }
  let(:nhl) { Scoreboard::NHL::SPORT }
  let(:nfl) { Scoreboard::NFL::SPORT }

  def touch(root, sport, name)
    FileUtils.mkdir_p(File.join(root, sport))
    File.write(File.join(root, sport, "#{name}.wav"), "RIFF")
  end

  after { [committed, override].each { |dir| FileUtils.remove_entry(dir) } }

  def sounds(**options) = described_class.new(player: player, committed: committed, **options)

  it "picks each event's file by sport and event" do
    %w[goal win].each { |name| touch(committed, "nhl", name) }
    touch(committed, "nfl", "touchdown")
    sound = sounds
    sound.start(event.new(:g, nhl, "COL", "goal", 1, true))
    sound.start(event.new(:g, nhl, "COL", "win"))
    sound.start(event.new(:g, nfl, "DEN", "touchdown"))

    expect(player.plays.map(&:first)).to eq(%w[nhl/goal.wav nhl/win.wav nfl/touchdown.wav])
  end

  it "lets --sound-dir replace a file, and only that file" do
    %w[goal win].each { |name| touch(committed, "nhl", name) }
    touch(override, "nhl", "goal")
    sound = sounds(override: override)

    expect(sound.file_for(nhl, "goal")).to eq(File.join(override, "nhl", "goal.wav"))
    expect(sound.file_for(nhl, "win")).to eq(File.join(committed, "nhl", "win.wav"))
  end

  it "is silent for a missing file" do
    sound = sounds
    sound.start(event.new(:g, nhl, "COL", "power_play"))

    expect(player.plays).to be_empty
  end

  it "plays a favorite's sound as a favorite's" do
    touch(committed, "nhl", "goal")
    sound = sounds(favorites: {nhl: "COL"})
    sound.start(event.new(:g, nhl, "COL", "goal", 1, true))
    sound.start(event.new(:g, nhl, "CHI", "goal", 2, true))

    expect(player.plays.map(&:last)).to eq([true, false])
  end

  it "plays the --goal-sound file for a goal instead of the committed one, and for the ticker too" do
    touch(committed, "nhl", "goal")
    touch(committed, "nhl", "win")
    custom = File.join(override, "horn.wav").tap { |path| File.write(path, "RIFF") }
    sound = sounds(goal_file: custom)
    sound.start(event.new(:g, nhl, "COL", "goal", 1, true))
    sound.start(event.new(:g, nhl, "COL", "win"))
    sound.play

    expect(player.plays.map(&:first)).to eq(%w[horn.wav nhl/win.wav horn.wav].map { |n| n.include?("/") ? n : File.basename(override) + "/" + n })
  end

  it "is silent on the ticker without a --goal-sound file" do
    described_class.new(player: player, committed: committed).play

    expect(player.plays).to be_empty
  end

  describe ".from_options" do
    def build(**options) = described_class.from_options(player: player, **options)

    it "gives nothing without --sounds or --goal-sound" do
      expect(build).to be_nil
    end

    it "uses the committed sounds with --sounds" do
      touch(committed, "nhl", "goal")
      expect(build(sounds: true).file_for(nhl, "goal")).to eq(File.join(described_class::DIRECTORY, "nhl", "goal.wav"))
    end

    it "uses no committed sounds with --goal-sound alone" do
      sound = build(goal_sound: "horn.wav")

      expect(sound.file_for(nhl, "win")).to be_nil
    end

    it "refuses --sound-dir without --sounds, and --sound-card without either" do
      expect { build(sound_dir: override) }.to raise_error(ArgumentError, /--sound-dir needs --sounds/)
      expect { build(sound_card: "Device") }.to raise_error(ArgumentError, /--sound-card needs/)
      expect(build(sound_card: "Device", goal_sound: "horn.wav")).not_to be_nil
    end

    it "refuses a --sound-dir that isn't a folder" do
      expect { build(sounds: true, sound_dir: File.join(override, "nope")) }.to raise_error(ArgumentError, /isn't a folder/)
    end
  end

  it "has a committed sound for every event of both sports" do
    {nhl => nhl.events, nfl => nfl.events}.each do |sport, events|
      events.each do |name|
        expect(described_class.from_options(sounds: true, player: player).file_for(sport, name)).not_to be_nil, "#{sport.key} #{name}"
      end
    end
  end
end
