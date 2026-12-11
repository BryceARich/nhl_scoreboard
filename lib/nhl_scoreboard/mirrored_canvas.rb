# frozen_string_literal: true

module NhlScoreboard
  # A canvas that draws on a real one and, while its {MirroredMatrix} is recording a frame, on the
  # matrix's shadow {FakeCanvas} too. It has the methods the layout code calls on a {Canvas}, so the
  # drawing code doesn't know it's there. Between frames that aren't recorded it costs one flag check
  # per call (ADR 0076).
  #
  # @example
  #   canvas = mirrored_matrix.offscreen_canvas
  #   canvas.fill(0, 0, 0)
  class MirroredCanvas
    # @return [Canvas] the canvas the panels show; {MirroredMatrix#swap_on_vsync} hands this one on.
    attr_reader :real

    # @param real [Canvas] the canvas to draw on.
    # @param mirror [MirroredMatrix] owns the shadow and says whether a frame is being recorded.
    # @example
    #   NhlScoreboard::MirroredCanvas.new(matrix.offscreen_canvas, mirrored_matrix)
    def initialize(real, mirror)
      @real = real
      @mirror = mirror
    end

    # @return [Integer] columns.
    def width
      real.width
    end

    # @return [Integer] rows.
    def height
      real.height
    end

    # @return [FFI::Pointer] the real canvas's pointer, for code that passes it to the library.
    def pointer
      real.pointer
    end

    # Sets one pixel on the real canvas, and on the shadow while recording.
    #
    # @param x [Integer] column.
    # @param y [Integer] row.
    # @param r [Integer] red, 0..255.
    # @param g [Integer] green, 0..255.
    # @param b [Integer] blue, 0..255.
    # @return [nil]
    # @raise [Error] if a color channel is outside 0..255.
    # @example
    #   canvas.set_pixel(10, 4, 255, 0, 0)
    def set_pixel(x, y, r, g, b)
      real.set_pixel(x, y, r, g, b)
      @mirror.shadow.set_pixel(x, y, r, g, b) if @mirror.recording?
      nil
    end

    # Fills the canvas. A fill starts a frame, which is when the mirror decides whether to record it.
    #
    # @param r [Integer] red, 0..255.
    # @param g [Integer] green, 0..255.
    # @param b [Integer] blue, 0..255.
    # @return [nil]
    # @raise [Error] if a color channel is outside 0..255.
    # @example
    #   canvas.fill(0, 0, 0)
    def fill(r, g, b)
      @mirror.begin_frame
      real.fill(r, g, b)
      @mirror.shadow.fill(r, g, b) if @mirror.recording?
      nil
    end

    # Clears the canvas to black; it starts a frame as {#fill} does.
    #
    # @return [nil]
    # @example
    #   canvas.clear
    def clear
      fill(0, 0, 0)
    end

    # Draws text on the real canvas with +font+, and on the shadow with the mirror's BDF font.
    #
    # @param font [Font] the font for the real canvas.
    # @param x [Integer] column of the text's left edge.
    # @param y [Integer] baseline row.
    # @param r [Integer] red, 0..255.
    # @param g [Integer] green, 0..255.
    # @param b [Integer] blue, 0..255.
    # @param text [String] the text.
    # @param kerning_offset [Integer] extra space between characters.
    # @return [Integer] the width the text advanced, as the real canvas reports it.
    # @raise [Error] if a color channel is outside 0..255.
    # @example
    #   canvas.draw_text(font, 0, 20, 255, 255, 255, "NHL")
    def draw_text(font, x, y, r, g, b, text, kerning_offset: 0)
      advance = real.draw_text(font, x, y, r, g, b, text, kerning_offset: kerning_offset)
      if @mirror.recording?
        @mirror.shadow.draw_text(@mirror.shadow_font, x, y, r, g, b, text, kerning_offset: kerning_offset)
      end
      advance
    end
  end
end
