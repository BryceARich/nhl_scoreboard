# frozen_string_literal: true

require "stringio"
require "timeout"
require "tmpdir"
require_relative "../../../lib/scoreboard"

# Stands in for aplay: records each command and answers with a finished status.
class FakeLauncher
  Status = Struct.new(:exitstatus) { def success? = exitstatus.zero? }
  Handle = Struct.new(:value)

  attr_reader :commands

  def initialize(exit_status: 0, error: nil)
    @commands = []
    @exit_status = exit_status
    @error = error
  end

  def call(argv)
    raise @error if @error

    @commands << argv
    Handle.new(Status.new(@exit_status))
  end
end

RSpec.describe Scoreboard::NHL::GoalSound do
  let(:dir) { Dir.mktmpdir }
  let(:file) { File.join(dir, "horn.wav").tap { |path| File.write(path, "RIFF") } }
  let(:log) { StringIO.new }

  after { FileUtils.remove_entry(dir) }

  it "plays the file with the ALSA default when no card is named" do
    launcher = FakeLauncher.new
    described_class.new(file: file, launcher: launcher, logger: log).play

    expect(launcher.commands).to eq([["aplay", "-q", file]])
  end

  it "names the card by its ALSA name, not its index" do
    launcher = FakeLauncher.new
    described_class.new(file: file, card: "Device", launcher: launcher, logger: log).play

    expect(launcher.commands).to eq([["aplay", "-q", "-D", "plughw:CARD=Device", file]])
  end

  it "doesn't wait for the player: play returns while aplay is still running" do
    release = Queue.new
    handle = Struct.new(:queue) { def value = queue.pop }.new(release)
    sound = described_class.new(file: file, launcher: ->(_argv) { handle }, logger: log)

    expect { Timeout.timeout(1) { sound.play } }.not_to raise_error
    release << FakeLauncher::Status.new(0)
    sound.wait
  end

  it "logs a missing file once and keeps going" do
    launcher = FakeLauncher.new
    sound = described_class.new(file: File.join(dir, "nope.wav"), launcher: launcher, logger: log)
    3.times { sound.play }

    expect(launcher.commands).to be_empty
    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("file not found")
  end

  it "logs a missing aplay once and doesn't raise" do
    sound = described_class.new(file: file, launcher: FakeLauncher.new(error: Errno::ENOENT.new("aplay")), logger: log)

    expect { 3.times { sound.play } }.not_to raise_error
    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("couldn't start aplay")
  end

  it "logs once when aplay exits with an error, such as a card that's gone" do
    sound = described_class.new(file: file, card: "Device", launcher: FakeLauncher.new(exit_status: 1), logger: log)
    3.times { sound.play }
    sound.wait

    expect(log.string.lines.size).to eq(1)
    expect(log.string).to include("plugged in")
  end

  it "rejects an empty file name" do
    expect { described_class.new(file: "") }.to raise_error(ArgumentError)
  end
end
