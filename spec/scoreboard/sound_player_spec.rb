# frozen_string_literal: true

require "stringio"
require "timeout"
require "tmpdir"
require_relative "../../lib/scoreboard"

# Stands in for aplay: records each command and hands back a handle that stays alive until released.
class FakeLauncher
  Status = Struct.new(:exitstatus) { def success? = exitstatus.zero? }

  # A started command: +value+ waits for +finish+ unless it is already done.
  class Handle
    attr_reader :pid

    def initialize(pid, status, hold)
      @pid = pid
      @status = status
      @done = Queue.new
      @alive = hold
      @done << status unless hold
    end

    def alive? = @alive

    def value = @done.pop.tap { @alive = false }

    def finish(status = @status)
      @alive = false
      @done << status
    end
  end

  attr_reader :commands, :handles

  def initialize(exit_status: 0, error: nil, hold: false)
    @commands = []
    @handles = []
    @exit_status = exit_status
    @error = error
    @hold = hold
  end

  def call(argv)
    raise @error if @error

    @commands << argv
    Handle.new(@commands.size, Status.new(@exit_status), @hold).tap { |handle| @handles << handle }
  end
end

RSpec.describe Scoreboard::SoundPlayer do
  let(:dir) { Dir.mktmpdir }
  let(:file) { File.join(dir, "horn.wav").tap { |path| File.write(path, "RIFF") } }
  let(:other) { File.join(dir, "bell.wav").tap { |path| File.write(path, "RIFF") } }
  let(:log) { StringIO.new }
  let(:stopped) { [] }
  let(:stopper) { ->(handle) { stopped << handle.pid && handle.finish(FakeLauncher::Status.new(nil)) } }

  after { FileUtils.remove_entry(dir) }

  def player(launcher, **options) = described_class.new(launcher: launcher, stopper: stopper, logger: log, **options)

  it "plays the file with the ALSA default when no card is named" do
    launcher = FakeLauncher.new
    player(launcher).play(file)

    expect(launcher.commands).to eq([["aplay", "-q", file]])
  end

  it "names the card by its ALSA name, not its index" do
    launcher = FakeLauncher.new
    player(launcher, card: "Device").play(file)

    expect(launcher.commands).to eq([["aplay", "-q", "-D", "plughw:CARD=Device", file]])
  end

  it "doesn't wait for the player: play returns while aplay is still running" do
    launcher = FakeLauncher.new(hold: true)
    sound = player(launcher)

    expect(Timeout.timeout(1) { sound.play(file) }).to be(true)
    launcher.handles.first.finish
    sound.wait
  end

  it "logs a missing file once and keeps going" do
    launcher = FakeLauncher.new
    sound = player(launcher)
    results = Array.new(3) { sound.play(File.join(dir, "nope.wav")) }

    expect(results).to eq([false, false, false])
    expect(launcher.commands).to be_empty
    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("file not found")
  end

  it "logs a missing aplay once and doesn't raise" do
    sound = player(FakeLauncher.new(error: Errno::ENOENT.new("aplay")))

    expect { 3.times { sound.play(file) } }.not_to raise_error
    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("couldn't start aplay")
  end

  it "logs once when aplay exits with an error, such as a card that's gone" do
    sound = player(FakeLauncher.new(exit_status: 1), card: "Device")
    3.times { sound.play(file) }
    sound.wait

    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("plugged in")
  end

  describe "overlap" do
    let(:launcher) { FakeLauncher.new(hold: true) }
    let(:sound) { player(launcher) }

    after { launcher.handles.each { |handle| handle.finish if handle.alive? } }

    it "cuts off a non-favorite sound for any new one" do
      sound.play(file)
      expect(sound.play(other)).to be(true)
      expect(sound.play(file, favorite: true)).to be(true)

      expect(launcher.commands.size).to eq(3)
      expect(stopped).to eq([1, 2])
    end

    it "cuts off a favorite's sound for another favorite's" do
      sound.play(file, favorite: true)
      expect(sound.play(other, favorite: true)).to be(true)

      expect(launcher.commands.map(&:last)).to eq([file, other])
      expect(stopped).to eq([1])
    end

    it "keeps a favorite's sound playing and drops a non-favorite's" do
      sound.play(file, favorite: true)
      expect(sound.play(other)).to be(false)

      expect(launcher.commands.size).to eq(1)
      expect(stopped).to be_empty
    end

    it "plays a non-favorite's sound once the favorite's has finished" do
      sound.play(file, favorite: true)
      launcher.handles.first.finish
      expect(sound.play(other)).to be(true)

      expect(launcher.commands.size).to eq(2)
      expect(stopped).to be_empty
    end

    it "doesn't log a sound it cut off as a failure" do
      sound.play(file)
      sound.play(other)
      launcher.handles.last.finish
      sound.wait

      expect(log.string).to be_empty
    end
  end
end
