# frozen_string_literal: true

require_relative "error"
require_relative "lzw_decoder"
require_relative "ppm_image"

module NhlScoreboard
  # A pure-Ruby reader for GIF animations (ADR 0084). It decodes every frame to a whole picture, so
  # playing one is only picking a frame by the time: {#frame_at}. It reads what GIF files hold in
  # practice: global and local color tables, frames that cover part of the picture, transparency,
  # the three disposal methods and interlacing. The loop count is ignored: a caller plays it once.
  # Unpainted pixels are black, which is an unlit LED.
  #
  # @example
  #   gif = NhlScoreboard::GifImage.load("assets/animations/avalanche/goal.gif")
  #   gif.frame_at(0.5)&.draw(canvas, 0, 0)
  class GifImage
    # One frame of the animation.
    #
    # @!attribute [r] image
    #   @return [PpmImage] the whole picture as it shows during this frame.
    # @!attribute [r] delay
    #   @return [Float] seconds the frame shows for.
    Frame = Struct.new(:image, :delay)

    # @return [Float] seconds a frame with a delay of 0 or 1 hundredths shows for, as browsers do.
    DEFAULT_DELAY = 0.1

    # @return [Integer] the biggest picture read, in pixels, so a broken file can't ask for
    #   gigabytes.
    MAX_PIXELS = 65_536

    # @return [Integer] the most frames read.
    MAX_FRAMES = 1_000

    # @return [Integer] columns.
    attr_reader :width

    # @return [Integer] rows.
    attr_reader :height

    # @return [Array<Frame>] the frames, first first.
    attr_reader :frames

    # @return [Float] seconds the whole animation lasts.
    attr_reader :duration

    # Reads a GIF file.
    #
    # @param path [String] path to the `.gif` file.
    # @return [GifImage] the decoded animation.
    # @raise [Error] if the file doesn't exist or can't be read, or isn't a whole, valid GIF.
    # @example
    #   NhlScoreboard::GifImage.load("assets/animations/avalanche/goal.gif")
    def self.load(path)
      raise Error, "image file not found: #{path}" unless File.file?(path)

      parse(File.binread(path), path)
    rescue SystemCallError => e
      raise Error, "can't read #{path}: #{e.message}"
    end

    # Decodes the bytes of a GIF. Used by {.load}; exposed so specs can decode a string.
    #
    # @param bytes [String] the whole file's bytes.
    # @param source [String] a name for error messages.
    # @return [GifImage] the decoded animation.
    # @raise [Error] if the bytes aren't a whole, valid GIF with at least one frame.
    # @example
    #   NhlScoreboard::GifImage.parse(File.binread("goal.gif"), "goal.gif")
    def self.parse(bytes, source = "GIF")
      new(bytes.b, source)
    end

    private_class_method :new

    # @param bytes [String] the file's bytes, binary.
    # @param source [String] a name for error messages.
    # @raise [Error] as {.parse}.
    def initialize(bytes, source)
      @bytes = bytes
      @position = 0
      read_header
      read_frames
      raise Error, "has no frames" if @frames.empty?

      @duration = @frames.sum(&:delay)
      @bytes = @screen = nil
    rescue Error => e
      raise Error, "#{source}: #{e.message}"
    end

    # The picture showing a while after the animation starts.
    #
    # @param elapsed [Numeric] seconds since the start, 0 or more.
    # @return [PpmImage, nil] the frame's picture, or nil once the animation is over.
    # @example
    #   gif.frame_at(0) # the first frame
    def frame_at(elapsed)
      index = index_at(elapsed)
      index && frames[index].image
    end

    # How long the frame showing at a time has left.
    #
    # @param elapsed [Numeric] seconds since the start, 0 or more.
    # @return [Float, nil] seconds until the next frame, or the end; nil once the animation is over.
    # @example
    #   gif.time_left(0) # => 0.08
    def time_left(elapsed)
      index = index_at(elapsed)
      index && (@ends[index] - elapsed)
    end

    private

    # @param elapsed [Numeric] seconds since the start.
    # @return [Integer, nil] the frame showing then, or nil past the end.
    def index_at(elapsed)
      total = 0.0
      @ends ||= frames.map { |frame| (total += frame.delay).round(6) }
      at = elapsed.to_f.round(6)
      @ends.bsearch_index { |ends_at| ends_at > at }
    end

    # Reads the signature, the screen size and the global color table.
    #
    # @return [void]
    def read_header
      raise Error, "not a GIF" unless %w[GIF87a GIF89a].include?(take(6))

      @width, @height, flags = take(7).unpack("vvC")
      raise Error, "bad size #{width}x#{height}" unless width.positive? && height.positive? && width * height <= MAX_PIXELS

      @palette = read_palette(flags)
      @screen = "\0".b * (width * height * 3)
    end

    # Reads blocks until the trailer.
    #
    # @return [void]
    def read_frames
      @frames = []
      control = nil
      loop do
        case take(1)
        when ";" then break
        when "!"
          label = take(1).ord
          data = read_sub_blocks
          control = read_control(data) if label == 0xF9
        when ","
          raise Error, "more than #{MAX_FRAMES} frames" if @frames.size >= MAX_FRAMES

          @frames << read_frame(control || {delay: DEFAULT_DELAY, disposal: 0, transparent: nil})
          control = nil
        else
          raise Error, "unknown block"
        end
      end
    end

    # @param data [String] a graphic control extension's data.
    # @return [Hash] the next frame's delay in seconds, disposal method and transparent index.
    def read_control(data)
      raise Error, "bad graphic control block" if data.bytesize < 4

      flags, hundredths, index = data.unpack("CvC")
      {
        delay: (hundredths > 1) ? hundredths / 100.0 : DEFAULT_DELAY,
        disposal: (flags >> 2) & 7,
        transparent: flags.odd? ? index : nil
      }
    end

    # Reads one image, paints it on the screen, and disposes of it as it asks, ready for the next.
    #
    # @param control [Hash] from {#read_control}.
    # @return [Frame] the screen as it shows during the frame.
    def read_frame(control)
      left, top, wide, high, flags = take(9).unpack("vvvvC")
      raise Error, "frame outside the picture" unless wide.positive? && high.positive? && left + wide <= width && top + high <= height

      palette = (flags[7] == 1) ? read_palette(flags) : @palette
      raise Error, "no color table" unless palette

      min_code_size = take(1).ord
      pixels = LzwDecoder.decode(read_sub_blocks, min_code_size: min_code_size, size: wide * high)
      before = @screen.dup if control[:disposal] == 3
      paint(pixels, palette, control[:transparent], left, top, wide, rows(high, interlaced: flags[6] == 1))
      frame = Frame.new(PpmImage.new(width, height, @screen), control[:delay])
      @screen = before if before
      clear(left, top, wide, high) if control[:disposal] == 2
      frame
    end

    # Where each decoded row goes. An interlaced image stores its rows in four passes.
    #
    # @param high [Integer] the image's rows.
    # @param interlaced [Boolean] true for an interlaced image.
    # @return [Array<Integer>] the image row for each decoded row, in order.
    def rows(high, interlaced:)
      return (0...high).to_a unless interlaced

      [[0, 8], [4, 8], [2, 4], [1, 2]].flat_map { |first, stride| first.step(high - 1, stride).to_a }
    end

    # @return [void]
    # @raise [Error] if a pixel's index isn't in the palette.
    def paint(pixels, palette, transparent, left, top, wide, rows)
      rows.each_with_index do |row, line|
        offset = ((top + row) * width + left) * 3
        pixels.byteslice(line * wide, wide).each_byte do |index|
          unless index == transparent
            color = palette[index]
            raise Error, "color #{index} isn't in the table" unless color

            @screen[offset, 3] = color
          end
          offset += 3
        end
      end
    end

    # Blacks out a rectangle of the screen (disposal method 2).
    #
    # @return [void]
    def clear(left, top, wide, high)
      high.times { |row| @screen[((top + row) * width + left) * 3, wide * 3] = "\0".b * (wide * 3) }
    end

    # @param flags [Integer] the packed byte of the screen or image descriptor.
    # @return [Array<String>, nil] each color as 3 bytes, or nil when there's no table.
    def read_palette(flags)
      return nil if flags[7].zero?

      # PpmImage treats its TRANSPARENT color as see-through, so art in that color moves one step.
      see_through = PpmImage::TRANSPARENT.pack("C3")
      Array.new(2 << (flags & 7)) do
        color = take(3)
        (color == see_through) ? [255, 0, 254].pack("C3") : color
      end
    end

    # @return [String] a run of sub-blocks, joined.
    def read_sub_blocks
      data = String.new(encoding: Encoding::BINARY)
      until (length = take(1).ord).zero?
        data << take(length)
      end
      data
    end

    # @param count [Integer] bytes to read.
    # @return [String] the next +count+ bytes.
    # @raise [Error] if the file ends first.
    def take(count)
      chunk = @bytes.byteslice(@position, count)
      raise Error, "truncated" unless chunk && chunk.bytesize == count

      @position += count
      chunk
    end
  end
end
