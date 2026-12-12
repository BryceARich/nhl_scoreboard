# frozen_string_literal: true

require_relative "fake_canvas"
require_relative "mirrored_canvas"

module NhlScoreboard
  # Wraps the real matrix so the frame it swaps in can also be shown in a browser (C1-34, ADR 0076).
  # The panels' canvas can't be read back, so while a viewer is watching, each drawing call is
  # repeated on a shadow {FakeCanvas}, and the swap hands a copy of the shadow on. The frame shown
  # is the one the display drew, with its delay, ticker and rotation, not a second render.
  #
  # The cost is kept off the render loop:
  # - **Nobody watching:** a frame is not recorded; each drawing call checks one flag.
  # - **Someone watching:** only a frame that comes at least +1/fps+ seconds after the last recorded
  #   one is recorded, so most frames are not. The copy is handed to +sink+, which must not encode.
  #
  # It has the matrix methods the display uses: +canvas+, +offscreen_canvas+, +swap_on_vsync+,
  # +settings+ and +close+.
  #
  # @example
  #   mirrored = NhlScoreboard::MirroredMatrix.new(matrix, shadow_font: bdf, watched: -> { server.watched? },
  #     fps: 4, sink: ->(frame) { queue << frame })
  class MirroredMatrix
    # @return [FakeCanvas] the copy of the frame being drawn, written only while recording.
    attr_reader :shadow

    # @return [BdfFont] the font the shadow draws text with.
    attr_reader :shadow_font

    # @param matrix [Matrix, FakeMatrix] the matrix to wrap.
    # @param shadow_font [BdfFont] a pure-Ruby font for the shadow; the same file as the real one.
    # @param watched [#call] says whether a viewer is looking now.
    # @param fps [Numeric] the most frames recorded a second, above 0.
    # @param sink [#call] given a {FakeCanvas} snapshot of each recorded frame; runs on the render thread.
    # @param clock [#call] returns the time in seconds, monotonic.
    # @raise [ArgumentError] if +fps+ isn't positive.
    # @example
    #   NhlScoreboard::MirroredMatrix.new(matrix, shadow_font: font, watched: -> { true }, fps: 4, sink: ->(_) {})
    def initialize(matrix, shadow_font:, watched:, fps:, sink:, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) })
      raise ArgumentError, "fps must be above 0, got #{fps}" unless fps.to_f.positive?

      @matrix = matrix
      @shadow_font = shadow_font
      @watched = watched
      @interval = 1.0 / fps
      @sink = sink
      @clock = clock
      @shadow = FakeCanvas.new(width: matrix.settings.width, height: matrix.settings.height)
      @recording = false
      @recorded_at = nil
    end

    # @return [MatrixSettings] the wrapped matrix's settings.
    def settings
      @matrix.settings
    end

    # @return [MirroredCanvas] the visible canvas.
    # @raise [Error] if the matrix is closed.
    def canvas
      MirroredCanvas.new(@matrix.canvas, self)
    end

    # @return [MirroredCanvas] a new offscreen canvas.
    # @raise [Error] if the matrix is closed.
    def offscreen_canvas
      MirroredCanvas.new(@matrix.offscreen_canvas, self)
    end

    # Shows the canvas on the panels, and hands the shadow's copy of the frame on if it was recorded.
    #
    # @param canvas [MirroredCanvas] an offscreen canvas from {#offscreen_canvas}.
    # @return [MirroredCanvas] the canvas that was showing, free to draw into.
    # @raise [Error] if the matrix is closed.
    # @example
    #   back = mirrored.swap_on_vsync(back)
    def swap_on_vsync(canvas)
      freed = @matrix.swap_on_vsync(canvas.real)
      if @recording
        @recording = false
        @sink.call(shadow.dup)
      end
      MirroredCanvas.new(freed, self)
    end

    # @return [nil]
    def close
      @matrix.close
    end

    # @return [Boolean] true while the frame being drawn is also being drawn on the shadow.
    def recording?
      @recording
    end

    # Called when a frame starts (its first fill): decides whether to record it.
    #
    # @return [void]
    # @api private
    def begin_frame
      now = @clock.call
      @recording = false
      return if @recorded_at && now - @recorded_at < @interval
      return unless @watched.call

      @recorded_at = now
      @recording = true
    end
  end
end
