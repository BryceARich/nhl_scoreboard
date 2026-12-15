# frozen_string_literal: true

require "zlib"
require_relative "../../lib/nhl_scoreboard"

# Fakes for the served display: a server that records published frames, and a display that records draws.
module ServedFakes
  class RecordingServer
    attr_reader :published

    def initialize
      @published = []
    end

    def publish(canvas, scale: 7)
      @published << [canvas, scale]
    end
  end

  # A server whose first few publishes fail to encode, as a frame can on a thread under load.
  class FlakyServer < RecordingServer
    def initialize(failures)
      super()
      @failures = failures
    end

    def publish(canvas, scale: 7)
      raise Zlib::DataError, "bad frame" if @failures.positive? && (@failures -= 1) >= 0

      super
    end
  end

  # Draws nothing; returns a canvas marker and records the boards and step it was given.
  class RecordingDisplay
    attr_reader :calls

    def initialize
      @calls = []
    end

    def show(boards, step: 0)
      @calls << [boards, step]
      "canvas for #{boards.size} boards"
    end
  end
end

RSpec.describe NhlScoreboard::ServedDisplay do
  let(:server) { ServedFakes::RecordingServer.new }
  let(:display) { ServedFakes::RecordingDisplay.new }
  let(:served) { described_class.new(display: display, server: server, scale: 5) }

  it "draws the boards and publishes the frame it returns, at the scale" do
    served.show(%w[a b], step: 3)
    expect(display.calls).to eq([[%w[a b], 3]])
    expect(server.published).to eq([["canvas for 2 boards", 5]])
  end

  it "publishes a blank frame when there are no boards" do
    served.show([])
    expect(display.calls).to eq([[[], 0]])
    expect(server.published).to eq([["canvas for 0 boards", 5]])
  end

  it "defaults the scale to 7 pixels per LED" do
    described_class.new(display: display, server: server).show(["x"])
    expect(server.published.last.last).to eq(7)
  end

  it "retries a frame that fails to encode once, then publishes it" do
    flaky = ServedFakes::FlakyServer.new(1)
    described_class.new(display: display, server: flaky, scale: 5).show(%w[a])
    expect(flaky.published).to eq([["canvas for 1 boards", 5]])
  end

  it "skips a frame that fails to encode twice, and keeps serving" do
    flaky = ServedFakes::FlakyServer.new(2)
    served_twice = described_class.new(display: display, server: flaky, scale: 5)
    expect { served_twice.show(%w[a]) }.to output(/frame skipped/).to_stderr
    served_twice.show(%w[a b])
    expect(flaky.published).to eq([["canvas for 2 boards", 5]])
  end

  it "passes on when the display's next animation frame is due, if it says" do
    expect(described_class.new(display: display, server: server).frame_due_in).to be_nil

    display.define_singleton_method(:frame_due_in) { 0.04 }
    expect(described_class.new(display: display, server: server).frame_due_in).to eq(0.04)
  end

  it "passes animations on to the display" do
    display.define_singleton_method(:play) { |animation, board:| calls << [animation, board] }
    display.define_singleton_method(:playing?) { |board| board == 1 }
    served.play("gif", board: 1)
    expect(display.calls).to eq([["gif", 1]])
    expect([served.playing?(0), served.playing?(1)]).to eq([false, true])
  end
end
