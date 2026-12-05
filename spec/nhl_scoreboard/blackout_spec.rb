# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::Blackout do
  let(:canvas) { NhlScoreboard::FakeCanvas.new(width: 8, height: 4) }

  before { canvas.fill(255, 255, 255) }

  it "blacks out exactly the rectangle" do
    described_class.rect(canvas, 2, 1, 3, 2)
    black = (0...4).flat_map { |y| (0...8).select { |x| canvas.pixel(x, y) == [0, 0, 0] }.map { |x| [x, y] } }
    expect(black).to eq([[2, 1], [3, 1], [4, 1], [2, 2], [3, 2], [4, 2]])
  end

  it "clips a rectangle that runs past the canvas edge" do
    described_class.rect(canvas, 6, 3, 5, 5)
    expect(canvas.pixel(7, 3)).to eq([0, 0, 0])
    expect(canvas.pixel(5, 3)).to eq([255, 255, 255])
  end

  it "blacks out nothing for a zero or negative size" do
    described_class.rect(canvas, 0, 0, 0, 4)
    described_class.rect(canvas, 0, 0, -2, 4)
    expect(canvas.pixel(0, 0)).to eq([255, 255, 255])
  end
end
