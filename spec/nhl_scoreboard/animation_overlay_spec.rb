# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"
require_relative "../support/gif_builder"

RSpec.describe "playing an animation on a board" do
  let(:matrix) { NhlScoreboard::FakeMatrix.new(NhlScoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 2)) }
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:grid) { NhlScoreboard::BoardGrid.new(boards: 4, columns: 2) }
  let(:now) { [100.0] }
  let(:display) do
    NhlScoreboard::GameDisplay.for_font(matrix, font, NhlScoreboard::LogoLibrary.load, grid: grid, clock: -> { now.first })
  end
  let(:states) { Array.new(4) { NhlScoreboard::GameState.load(File.expand_path("../../assets/demo_game.json", __dir__)) } }
  # Red for 80 ms, then green for 80 ms.
  let(:animation) do
    NhlScoreboard::GifImage.parse(GifBuilder.build(width: 64, height: 32,
      frames: [{pixels: [1] * 2048}, {pixels: [2] * 2048}]))
  end

  def shown(at)
    now[0] = at
    display.show(states)
  end

  def block(canvas, x, y)
    (y...(y + 32)).flat_map { |row| (x...(x + 64)).map { |column| canvas.pixel(column, row) } }
  end

  let(:plain) { display.show(states).dup }

  it "covers its board's block, scoreboard and band, and nothing else" do
    before = plain
    display.play(animation, board: 3)
    canvas = shown(100.0)

    expect(block(canvas, 64, 32).uniq).to eq([[255, 0, 0]])
    [[0, 0], [64, 0], [0, 32]].each { |x, y| expect(block(canvas, x, y)).to eq(block(before, x, y)) }
  end

  it "times frames on the clock from the first draw, plays once, and returns to the scoreboard" do
    before = plain
    display.play(animation, board: 0)
    seen = [200.0, 200.05, 200.08, 200.15].map { |at| shown(at).pixel(0, 0) }

    expect(seen).to eq([[255, 0, 0], [255, 0, 0], [0, 255, 0], [0, 255, 0]])
    expect(block(shown(200.16), 0, 0)).to eq(block(before, 0, 0))
    expect(display.animations.playing?(0)).to be(false)
    expect(block(shown(200.2), 0, 0)).to eq(block(before, 0, 0))
  end

  it "says when its next frame is due, and nothing once it's over" do
    expect(display.frame_due_in).to be_nil
    display.play(animation, board: 0)
    expect(display.frame_due_in).to eq(0.0)

    shown(100.0)
    now[0] = 100.05
    expect(display.frame_due_in).to be_within(0.0001).of(0.03)
    now[0] = 101.0
    expect(display.frame_due_in).to eq(0.0)

    shown(101.0)
    expect(display.frame_due_in).to be_nil
  end

  it "starts again when played over" do
    display.play(animation, board: 0)
    shown(100.0)
    display.play(animation, board: 0)

    expect(shown(100.1).pixel(0, 0)).to eq([255, 0, 0])
  end

  it "plays on a board with no game on it" do
    display.play(animation, board: 3)

    expect(display.show(states.first(1)).pixel(64, 32)).to eq([255, 0, 0])
  end

  it "changes nothing when there's no animation" do
    before = plain
    display.play(nil, board: 0)

    expect(block(shown(100.0), 0, 0)).to eq(block(before, 0, 0))
  end

  it "refuses a board that isn't in the grid" do
    [-1, 4, "0"].each do |board|
      expect { display.play(animation, board: board) }.to raise_error(ArgumentError, /no board/)
    end
  end

  it "drops what is playing when cleared" do
    display.play(animation, board: 0)
    display.animations.clear

    expect(display.animations.playing?(0)).to be(false)
  end
end
