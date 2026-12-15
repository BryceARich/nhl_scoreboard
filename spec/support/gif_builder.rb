# frozen_string_literal: true

# Writes small synthetic GIFs for specs. Its LZW is the simplest there is: literal codes, with a
# clear code often enough that the code width never grows. Real compression is covered by
# spec/fixtures/noise.gif and the committed animations.
module GifBuilder
  PALETTE = [[0, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255]].freeze

  # +frames+ are Hashes: :pixels (palette indices, row by row), and optionally :left, :top, :width,
  # :height, :delay (hundredths), :disposal, :transparent, :interlaced, :palette (a local table).
  def self.build(width:, height:, frames:, palette: PALETTE)
    out = +"GIF89a".b
    out << [width, height, 0x80 | size_field(palette), 0, 0].pack("vvCCC") << table(palette)
    frames.each { |frame| out << frame_blocks(frame, width, height, palette) }
    out << ";"
  end

  def self.frame_blocks(frame, width, height, palette)
    wide = frame.fetch(:width, width)
    high = frame.fetch(:height, height)
    flags = frame.fetch(:disposal, 0) << 2
    flags |= 1 if frame[:transparent]
    out = "!\xF9\x04".b
    out << [flags, frame.fetch(:delay, 8), frame.fetch(:transparent, 0), 0].pack("CvCC")
    local = frame[:palette]
    descriptor = frame[:interlaced] ? 0x40 : 0
    descriptor |= 0x80 | size_field(local) if local
    out << "," << [frame.fetch(:left, 0), frame.fetch(:top, 0), wide, high, descriptor].pack("vvvvC")
    out << table(local) if local
    pixels = frame.fetch(:pixels)
    pixels = interlace(pixels, wide, high) if frame[:interlaced]
    out << lzw(pixels, (local || palette).size)
  end

  def self.size_field(palette)
    Math.log2(palette.size).to_i - 1
  end

  def self.table(palette)
    palette.flatten.pack("C*")
  end

  def self.interlace(pixels, wide, high)
    rows = pixels.each_slice(wide).to_a
    [[0, 8], [4, 8], [2, 4], [1, 2]].flat_map { |first, stride| first.step(high - 1, stride).map { |row| rows[row] } }.flatten
  end

  def self.lzw(pixels, colors)
    min = [Math.log2(colors).ceil, 2].max
    clear = 1 << min
    codes = pixels.each_slice(clear - 2).flat_map { |run| [clear, *run] } << (clear + 1)
    bits = codes.each_with_index.sum { |code, i| code << (i * (min + 1)) }
    data = Array.new((codes.size * (min + 1) + 7) / 8) { |i| (bits >> (i * 8)) & 0xFF }.pack("C*")
    blocks = data.bytes.each_slice(255).map { |block| [block.size, *block].pack("C*") }.join
    [min].pack("C") + blocks + "\0".b
  end
end
