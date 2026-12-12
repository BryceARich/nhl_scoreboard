# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::MirroredMatrix do
  let(:settings) { NhlScoreboard::MatrixSettings.new(rows: 8, cols: 16, chain_length: 1) }
  let(:matrix) { NhlScoreboard::FakeMatrix.new(settings) }
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:frames) { [] }
  let(:now) { [0.0] }
  let(:watched) { [true] }
  let(:mirrored) do
    described_class.new(matrix, shadow_font: font, watched: -> { watched.first }, fps: 4,
      sink: ->(frame) { frames << frame }, clock: -> { now.first })
  end

  # One frame as GameDisplay draws it: fill, draw, swap.
  def draw_frame(mirrored, back, red: 255)
    back.fill(0, 0, 0)
    back.set_pixel(2, 3, red, 0, 0)
    mirrored.swap_on_vsync(back)
  end

  it "hands on the frame it swapped in, as drawn" do
    back = mirrored.offscreen_canvas
    draw_frame(mirrored, back)

    expect(frames.size).to eq(1)
    expect(frames.first.pixel(2, 3)).to eq([255, 0, 0])
    expect(matrix.canvas.pixel(2, 3)).to eq([255, 0, 0])
  end

  it "hands on a copy that later drawing doesn't change" do
    back = draw_frame(mirrored, mirrored.offscreen_canvas)
    now[0] = 1.0
    draw_frame(mirrored, back, red: 10)

    expect(frames.map { |frame| frame.pixel(2, 3) }).to eq([[255, 0, 0], [10, 0, 0]])
  end

  it "records nothing while nobody is watching" do
    watched[0] = false
    back = mirrored.offscreen_canvas
    draw_frame(mirrored, back)

    expect(frames).to be_empty
    expect(mirrored.shadow.pixel(2, 3)).to eq([0, 0, 0])
    expect(matrix.canvas.pixel(2, 3)).to eq([255, 0, 0])
  end

  it "records at most fps frames a second" do
    back = mirrored.offscreen_canvas
    20.times do |tick|
      now[0] = tick * 0.1 # ten frames a second for two seconds
      back = draw_frame(mirrored, back)
    end

    expect(frames.size).to eq(7) # at 0.0, 0.3, 0.6, 0.9, 1.2, 1.5 and 1.8, not the 20 drawn
  end

  it "draws text on the shadow with its own font, and returns the real canvas's advance" do
    real = instance_double(NhlScoreboard::FakeCanvas, fill: nil, draw_text: 5)
    allow(real).to receive_messages(width: 16, height: 8)
    fake = Struct.new(:settings, :real) do
      def offscreen_canvas = real
    end.new(settings, real)
    mirror = described_class.new(fake, shadow_font: font, watched: -> { true }, fps: 4, sink: ->(_) {})
    canvas = mirror.offscreen_canvas
    canvas.fill(0, 0, 0)

    advance = canvas.draw_text(:pi_font, 0, 6, 255, 255, 255, "A")

    expect(advance).to eq(5)
    expect(real).to have_received(:draw_text).with(:pi_font, 0, 6, 255, 255, 255, "A", kerning_offset: 0)
  end

  it "sizes the shadow to the canvas after parallel chains and the pixel mapper" do
    wall = NhlScoreboard::MatrixSettings.new(rows: 8, cols: 16, chain_length: 2, parallel: 2)
    mirror = described_class.new(NhlScoreboard::FakeMatrix.new(wall), shadow_font: font, watched: -> { true }, fps: 4, sink: ->(_) {})

    expect([mirror.shadow.width, mirror.shadow.height]).to eq([32, 16])
  end

  it "rejects an fps of zero" do
    expect { described_class.new(matrix, shadow_font: font, watched: -> { true }, fps: 0, sink: ->(_) {}) }
      .to raise_error(ArgumentError, /fps/)
  end

  it "works under GameDisplay, so the frame it hands on is the board it swapped in" do
    grid = NhlScoreboard::BoardGrid.new(boards: 1, columns: 1)
    big = NhlScoreboard::FakeMatrix.new(NhlScoreboard::MatrixSettings.new(rows: grid.height, cols: grid.width, chain_length: 1))
    mirror = described_class.new(big, shadow_font: font, watched: -> { true }, fps: 4, sink: ->(frame) { frames << frame })
    display = NhlScoreboard::GameDisplay.for_font(mirror, font, NhlScoreboard::LogoLibrary.load, grid: grid)
    state = NhlScoreboard::GameState.load(File.expand_path("../../assets/demo_game.json", __dir__))

    display.show([state])

    expect(frames.first.to_png).to eq(big.canvas.to_png)
  end
end
