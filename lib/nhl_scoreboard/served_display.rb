# frozen_string_literal: true

require "zlib"

module NhlScoreboard
  # The display the main loop draws to when it runs on the fake panels (`bin/fake_panels --live`,
  # `bin/replay_night --serve`): each set of boards is drawn by a {GameDisplay}, and the frame it
  # returns goes to a {PreviewServer}, so the browser page shows what the real panels would. The loop
  # calls it the same way it calls the real display, with +show(boards, step:)+.
  #
  # A frame that fails to encode (Zlib::DataError, seen on a thread under load) is retried once and
  # then skipped, so one bad frame doesn't stop the preview: the next tick draws the next frame.
  #
  # @example
  #   served = NhlScoreboard::ServedDisplay.new(display: display, server: server, scale: 7)
  #   served.show([game], step: 0) # draws the frame and publishes it
  class ServedDisplay
    # @return [GameDisplay] draws the boards onto the fake matrix.
    attr_reader :display

    # @return [PreviewServer, #publish] the server the browser page reads frames from.
    attr_reader :server

    # @return [Integer] pixels per LED in the published PNG.
    attr_reader :scale

    # @param display [GameDisplay, #show] draws the boards and returns the canvas it drew.
    # @param server [PreviewServer, #publish] publishes a canvas as the page's frame.
    # @param scale [Integer] pixels per LED in the published PNG.
    # @example
    #   NhlScoreboard::ServedDisplay.new(display: display, server: server)
    def initialize(display:, server:, scale: 7)
      @display = display
      @server = server
      @scale = scale
    end

    # Draws the boards and publishes the frame.
    #
    # @param boards [Array<Object>] the games to show, first board first; may be empty to blank the boards.
    # @param step [Integer] the goal ticker's scroll step, passed on to the display.
    # @return [void]
    # @example
    #   served.show([], step: 0) # blanks the boards
    def show(boards, step: 0)
      publish(display.show(boards, step: step))
    end

    # Passes an animation to the display (see {GameDisplay#play}).
    #
    # @param animation [GifImage, nil] the animation.
    # @param board [Integer] the board's index.
    # @return [void]
    # @raise [ArgumentError] as {GameDisplay#play} does.
    # @example
    #   served.play(gif, board: 0)
    def play(animation, board: 0)
      display.play(animation, board: board)
    end

    # @param board [Integer] the board's index.
    # @return [Boolean] the display's {GameDisplay#playing?}.
    # @example
    #   served.playing?(0) # => false
    def playing?(board)
      display.playing?(board)
    end

    # @return [Float, nil] the display's {GameDisplay#frame_due_in}.
    # @example
    #   served.frame_due_in # => nil
    def frame_due_in
      display.frame_due_in if display.respond_to?(:frame_due_in)
    end

    private

    # Publishes a canvas, retrying a frame that fails to encode once, then skipping it.
    #
    # @param canvas [FakeCanvas] the frame to publish.
    # @return [void]
    def publish(canvas)
      server.publish(canvas, scale: scale)
    rescue Zlib::DataError => e
      warn "preview: frame failed to encode (#{e.message}); retrying once"
      begin
        server.publish(canvas, scale: scale)
      rescue Zlib::DataError => e2
        warn "preview: frame skipped (#{e2.message})"
      end
    end
  end
end
