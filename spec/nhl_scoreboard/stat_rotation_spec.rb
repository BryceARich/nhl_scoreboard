# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::StatRotation do
  let(:time) { [100.0] }
  let(:rotation) { described_class.new(seconds: 3, clock: -> { time.first }) }

  def position_at(seconds, row = 0)
    time[0] = seconds
    rotation.position(row)
  end

  it "moves on once an interval, from the first time a row is shown" do
    expect([100.0, 102.9, 103.0, 105.9, 112.0].map { |at| position_at(at) }).to eq([0, 0, 1, 1, 4])
  end

  it "isn't slowed by float error when woken every tenth of a second" do
    positions = (0..60).map { |tick| position_at(100.0 + tick * 0.1) }
    expect(positions.values_at(29, 30, 59, 60)).to eq([0, 1, 1, 2])
  end

  it "keeps each row's own position" do
    position_at(100.0)
    position_at(106.0)
    expect(position_at(106.0, 1)).to eq(0)
    expect(position_at(106.0)).to eq(2)
  end

  it "resumes at the next stat, with a full interval, after an interruption" do
    position_at(100.0)
    rotation.interrupt(0)
    expect([200.0, 202.9, 203.0].map { |at| position_at(at) }).to eq([1, 1, 2])
  end

  it "starts at the first stat when interrupted before it ever showed one" do
    rotation.interrupt(0)
    expect(position_at(100.0)).to eq(0)
  end

  it "refuses an interval that isn't positive" do
    expect { described_class.new(seconds: 0) }.to raise_error(ArgumentError, /positive/)
  end
end
