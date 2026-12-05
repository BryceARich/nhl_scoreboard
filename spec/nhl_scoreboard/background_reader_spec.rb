# frozen_string_literal: true

require "stringio"
require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::BackgroundReader do
  let(:logger) { StringIO.new }
  let(:inline) { ->(&work) { Thread.new(&work).tap(&:join) } }

  def reader(read: -> { :games }, spawner: inline)
    described_class.new(read: read, clock: -> { 0 }, logger: logger, spawner: spawner)
  end

  # A thread that never ends, whatever it's told.
  def unstoppable
    Class.new do
      def alive? = true

      def kill = nil
    end.new
  end

  it "has nothing to hand back before a read starts" do
    expect(reader.reading?).to be(false)
    expect(reader.finished(0)).to be_nil
  end

  it "hands a finished read back once" do
    background = reader
    background.start(7)

    expect(background.finished(8)).to have_attributes(at: 7, value: :games, error: nil)
    expect(background.finished(9)).to be_nil
    expect(background.reading?).to be(false)
  end

  it "hands back a failed read with its error" do
    background = reader(read: -> { raise IOError, "down" })
    background.start(0)

    expect(background.finished(0).error).to be_a(IOError)
  end

  it "refuses to start a second read before the first is handed back" do
    background = reader
    background.start(0)

    expect { background.start(1) }.to raise_error(NhlScoreboard::Error, /already running/)
  end

  it "logs a slow read every 30 seconds, not every call" do
    background = reader(spawner: ->(&_work) { unstoppable })
    background.start(0)
    [29, 30, 31, 59, 60, 61].each { |now| background.finished(now) }

    expect(logger.string.lines.map(&:chomp)).to eq(["scoreboard: read still running after 30s", "scoreboard: read still running after 60s"])
  end

  it "raises when a hung read's thread won't stop, and starts no other read meanwhile" do
    background = reader(spawner: ->(&_work) { unstoppable })
    background.start(0)
    background.finished(300)

    expect(background.finished(329)).to be_nil
    expect(background.reading?).to be(true)
    expect { background.finished(330) }.to raise_error(NhlScoreboard::Error, /won't stop/)
  end

  it "runs a read on another thread by default" do
    here = Thread.current
    threads = Thread::Queue.new
    background = described_class.new(read: -> { threads << Thread.current }, logger: logger)
    background.start(0)

    expect(threads.pop).not_to eq(here)
  end
end
