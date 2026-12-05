# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::StatRotation do
  let(:time) { [100.0] }
  let(:rotation) { described_class.new(seconds: 3, clock: -> { time.first }) }

  def positions_at(seconds, *keys)
    time[0] = seconds
    rotation.positions(keys)
  end

  def position_at(seconds, key = :a)
    positions_at(seconds, key)[key]
  end

  it "moves on once an interval, from the first time a game is shown" do
    expect([100.0, 102.9, 103.0, 105.9, 112.0].map { |at| position_at(at) }).to eq([0, 0, 1, 1, 4])
  end

  it "isn't slowed by float error when woken every tenth of a second" do
    positions = (0..60).map { |tick| position_at(100.0 + tick * 0.1) }
    expect(positions.values_at(29, 30, 59, 60)).to eq([0, 1, 1, 2])
  end

  it "keeps each game's own position" do
    position_at(100.0)
    expect(positions_at(103.0, :a, :b)).to eq(a: 1, b: 0)
    expect(positions_at(106.0, :a, :b)).to eq(a: 2, b: 1)
  end

  it "resumes at the next stat, with a full interval, after a game isn't shown" do
    position_at(100.0)
    positions_at(101.0)
    expect([200.0, 202.9, 203.0].map { |at| position_at(at) }).to eq([1, 1, 2])
  end

  it "stops only the games left out of a frame" do
    positions_at(100.0, :a, :b)
    positions_at(101.0, :b)
    expect(positions_at(103.0, :a, :b)).to eq(a: 1, b: 1)
    expect(positions_at(105.9, :a, :b)).to eq(a: 1, b: 1)
  end

  it "refuses an interval that isn't positive" do
    expect { described_class.new(seconds: 0) }.to raise_error(ArgumentError, /positive/)
  end
end
