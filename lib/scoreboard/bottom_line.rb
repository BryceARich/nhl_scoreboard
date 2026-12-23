# frozen_string_literal: true

module Scoreboard
  # Draws the line under each game's board with its own sport's bottom line ({Sport#new_bottom_line}),
  # while the row's ticker is idle. A sport's line is built the first time one of its games is drawn,
  # and kept.
  #
  # @example
  #   line = Scoreboard::BottomLine.new(font)
  #   line.draw(canvas, game, tick: 0, x: 64, top: 24)
  class BottomLine
    # @return [BdfFont, Font] the font every line is built with.
    attr_reader :font

    # @param font [BdfFont, Font] the font for the lines.
    # @example
    #   Scoreboard::BottomLine.new(Scoreboard::BdfFont.load("fonts/5x7.bdf"))
    def initialize(font)
      @font = font
      @lines = {}
    end

    # @param game [#sport] a game.
    # @return [Boolean] true when its line is one of several that take turns, so {StatRotation} counts
    #   for it; false when it holds still.
    # @example
    #   line.rotates?(game)
    def rotates?(game)
      for_sport(game.sport).rotates?(game)
    end

    # Draws a game's line. The canvas isn't cleared, so the caller clears it first.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param game [#sport] the game's state.
    # @param tick [Integer] the rotation's position; it only matters when the game {#rotates?}.
    # @param x [Integer] the board's left column on the canvas.
    # @param top [Integer] the band's first row.
    # @return [void]
    # @example
    #   line.draw(canvas, game, tick: 3, x: 0, top: 24)
    def draw(canvas, game, tick:, x:, top:)
      for_sport(game.sport).draw(canvas, game, tick: tick, x: x, top: top)
    end

    private

    # @param sport [Sport] a sport.
    # @return [#rotates?, #draw] its bottom line.
    def for_sport(sport)
      @lines[sport.key] ||= sport.new_bottom_line(font)
    end
  end
end
