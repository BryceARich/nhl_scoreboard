# frozen_string_literal: true

module Scoreboard
  # The animations playing on the boards, at most one a board. It never sleeps: each {#draw} shows
  # the frame for the time on the clock, so the rest of the frame keeps moving. An animation starts
  # at its first draw, plays once and is dropped, leaving what was drawn under it.
  #
  # @example
  #   overlay = Scoreboard::AnimationOverlay.new
  #   overlay.play(gif, board: 0)
  #   overlay.draw(canvas) { |board| grid.origin(board) }
  class AnimationOverlay
    # The clock an overlay uses unless given another: the same monotonic one as the main loop's.
    CLOCK = -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) }

    # One animation on a board; +started_at+ is nil until its first draw.
    Playing = Struct.new(:animation, :started_at)

    # @param clock [#call] returns the current time in seconds, monotonic.
    # @example
    #   Scoreboard::AnimationOverlay.new(clock: -> { 0.0 })
    def initialize(clock: CLOCK)
      @clock = clock
      @playing = {}
    end

    # Starts an animation on a board, in place of any playing there.
    #
    # @param animation [GifImage, nil] the animation; nil changes nothing.
    # @param board [Integer] the board's index, 0 for the first.
    # @return [void]
    # @example
    #   overlay.play(library.find(Scoreboard::NHL::SPORT, "COL", "goal"), board: 0)
    def play(animation, board:)
      @playing[board] = Playing.new(animation, nil) if animation
    end

    # Drops every animation, playing or not.
    #
    # @return [void]
    # @example
    #   overlay.clear
    def clear
      @playing.clear
    end

    # @param board [Integer] a board's index.
    # @return [Boolean] true until the board's animation has been drawn past its end.
    # @example
    #   overlay.playing?(0)
    def playing?(board)
      @playing.key?(board)
    end

    # Draws each playing animation's current frame over its board, and drops the ones that are over.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @yieldparam board [Integer] a board with an animation.
    # @yieldreturn [Array(Integer, Integer), nil] the board's `[x, y]` on the canvas, or nil when
    #   there's no such board; the animation still runs its time.
    # @return [void]
    # @example
    #   overlay.draw(canvas) { |board| grid.origin(board) }
    def draw(canvas)
      now = @clock.call
      @playing.delete_if do |board, playing|
        playing.started_at ||= now
        image = playing.animation.frame_at(now - playing.started_at)
        next true unless image

        origin = yield(board)
        image.draw(canvas, *origin) if origin
        false
      end
    end

    # How long until a playing animation needs the canvas drawn again.
    #
    # @return [Float, nil] seconds until the soonest next frame, or end; 0 if that has passed; nil
    #   with nothing playing.
    # @example
    #   overlay.frame_due_in # => 0.08
    def frame_due_in
      now = @clock.call
      @playing.values.map do |playing|
        next 0.0 unless playing.started_at

        playing.animation.time_left(now - playing.started_at) || 0.0
      end.min
    end
  end
end
