# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"
require_relative "../support/gif_builder"
require "tmpdir"

RSpec.describe NhlScoreboard::GifImage do
  let(:black) { [0, 0, 0] }
  let(:red) { [255, 0, 0] }
  let(:green) { [0, 255, 0] }
  let(:blue) { [0, 0, 255] }

  def gif(frames:, width: 2, height: 2, **options)
    described_class.parse(GifBuilder.build(width: width, height: height, frames: frames, **options))
  end

  def colors(image)
    (0...image.height).flat_map { |y| (0...image.width).map { |x| image.pixel(x, y) } }
  end

  it "reads each frame's pixels and delay" do
    animation = gif(frames: [{pixels: [0, 1, 2, 3], delay: 8}, {pixels: [3, 3, 3, 3], delay: 32}])

    expect([animation.width, animation.height]).to eq([2, 2])
    expect(animation.frames.map(&:delay)).to eq([0.08, 0.32])
    expect(animation.frames.map { |frame| colors(frame.image) }).to eq([[black, red, green, blue], [blue] * 4])
    expect(animation.duration).to be_within(0.0001).of(0.4)
  end

  it "gives the frame showing at each time, and nil once it's over" do
    animation = gif(frames: [{pixels: [1] * 4, delay: 8}, {pixels: [2] * 4, delay: 8}])
    first, second = animation.frames.map(&:image)

    expect([0, 0.079, 0.08, 0.159].map { |at| animation.frame_at(at) }).to eq([first, first, second, second])
    expect(animation.frame_at(0.16)).to be_nil
    expect(animation.time_left(0.1)).to be_within(0.0001).of(0.06)
    expect(animation.time_left(0.16)).to be_nil
  end

  it "shows a frame with no delay for a tenth of a second" do
    expect(gif(frames: [{pixels: [1] * 4, delay: 0}]).duration).to eq(0.1)
  end

  it "paints a partial frame over the one before, leaving transparent pixels" do
    animation = gif(frames: [
      {pixels: [1] * 4},
      {pixels: [2, 0], left: 1, width: 1, transparent: 0}
    ])

    expect(colors(animation.frames.last.image)).to eq([red, green, red, red])
  end

  it "clears a frame's area to black afterwards when it asks for the background" do
    animation = gif(frames: [
      {pixels: [1] * 4, disposal: 2},
      {pixels: [2], width: 1, height: 1}
    ])

    expect(colors(animation.frames.last.image)).to eq([green, black, black, black])
    expect(colors(animation.frames.first.image)).to eq([red] * 4)
  end

  it "puts back what was there when a frame asks for the previous picture" do
    animation = gif(frames: [
      {pixels: [1] * 4},
      {pixels: [2] * 4, disposal: 3},
      {pixels: [3], width: 1, height: 1}
    ])

    expect(animation.frames.map { |frame| colors(frame.image) }).to eq([[red] * 4, [green] * 4, [blue, red, red, red]])
  end

  it "reads an interlaced frame in its four passes" do
    pixels = (0...10).map { |row| row % 4 }
    animation = gif(width: 1, height: 10, frames: [{pixels: pixels, interlaced: true}])

    expect(colors(animation.frames.first.image)).to eq(pixels.map { |index| GifBuilder::PALETTE[index] })
  end

  it "uses a frame's own color table" do
    animation = gif(frames: [{pixels: [1] * 4, palette: [[0, 0, 0], [9, 8, 7]]}])

    expect(colors(animation.frames.first.image)).to eq([[9, 8, 7]] * 4)
  end

  it "keeps magenta art visible, though PpmImage treats magenta as see-through" do
    animation = gif(frames: [{pixels: [1] * 4}], palette: [[0, 0, 0], [255, 0, 255]])

    expect(colors(animation.frames.first.image)).to eq([[255, 0, 254]] * 4)
  end

  # noise.gif was saved by Pillow 13.0.0 (art/animations/requirements.txt), which compresses for
  # real: its codes reach 12 bits, so the table fills and is cleared partway, twice. The top is noise
  # and the bottom is flat runs, which use the code for the entry still being made. An image library
  # that doesn't compress, such as Pillow 6, would stop testing this. To make it again, on a 128×96
  # palette image whose palette is the 256 greys:
  #
  #   im.putdata([(x*7 + y*13 + x*y*x) % 251 if y < 64 else y % 5 for y in range(96) for x in range(128)])
  #   im.save("spec/fixtures/noise.gif", optimize=False)
  it "decodes LZW whose table fills and is cleared" do
    image = described_class.load(File.expand_path("../fixtures/noise.gif", __dir__)).frames.first.image
    expected = (0...96).flat_map { |y| (0...128).map { |x| (y < 64) ? (x * 7 + y * 13 + x * y * x) % 251 : y % 5 } }

    expect(colors(image)).to eq(expected.map { |level| [level] * 3 })
  end

  it "reads every committed animation" do
    paths = Dir.glob(File.expand_path("../../assets/animations/*/*.gif", __dir__))

    expect(paths.map { |path| described_class.load(path).duration }).to all(be_positive)
  end

  describe "a broken file" do
    let(:whole) { GifBuilder.build(width: 2, height: 2, frames: [{pixels: [0, 1, 2, 3]}]) }

    def parse(bytes)
      described_class.parse(bytes, "bad.gif")
    end

    it "is refused when it's cut short anywhere" do
      (0...whole.bytesize).each do |length|
        expect { parse(whole.byteslice(0, length)) }.to raise_error(NhlScoreboard::Error, /bad\.gif/)
      end
    end

    it "is refused when it isn't a GIF, or has no frames" do
      expect { parse("not a picture") }.to raise_error(NhlScoreboard::Error, /not a GIF/)
      expect { parse(GifBuilder.build(width: 2, height: 2, frames: [])) }.to raise_error(NhlScoreboard::Error, /no frames/)
    end

    it "is refused when a frame reaches outside the picture or has a color that isn't in the table" do
      expect { gif(frames: [{pixels: [1] * 4, left: 1}]) }.to raise_error(NhlScoreboard::Error, /outside/)
      expect { gif(frames: [{pixels: [3] * 4}], palette: [[0, 0, 0], [1, 1, 1]]) }.to raise_error(NhlScoreboard::Error, /table/)
    end

    it "is refused before allocating a huge picture" do
      huge = "GIF89a".b + [60_000, 60_000, 0, 0, 0].pack("vvCCC")

      expect { parse(huge) }.to raise_error(NhlScoreboard::Error, /bad size/)
    end

    it "is refused when the file is missing" do
      Dir.mktmpdir do |dir|
        expect { described_class.load(File.join(dir, "none.gif")) }.to raise_error(NhlScoreboard::Error, /not found/)
      end
    end
  end
end
