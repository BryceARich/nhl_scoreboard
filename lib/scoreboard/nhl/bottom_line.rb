# frozen_string_literal: true

require_relative "situation_line"
require_relative "stats_line"

module Scoreboard
  module NHL
    # Hockey's line under a board: the game's power play or empty net while it lasts ({SituationLine},
    # ADR 0063), else its team stats in turn ({StatsLine}, ADR 0060).
    #
    # @example
    #   line = Scoreboard::NHL::BottomLine.new(font)
    #   line.draw(canvas, state, tick: 1, x: 64, top: 24)
    class BottomLine
      # @param font [BdfFont, Font] the font for both lines.
      # @example
      #   Scoreboard::NHL::BottomLine.new(Scoreboard::BdfFont.load("fonts/5x7.bdf"))
      def initialize(font)
        @stats = StatsLine.new(font)
        @situation = SituationLine.new(font)
      end

      # @param game [GameState] a game.
      # @return [Boolean] true while it shows its stats, which take turns; false during a situation.
      # @example
      #   line.rotates?(state) # => false on a power play
      def rotates?(game)
        !@situation.shows?(game)
      end

      # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
      # @param game [GameState] the game's state.
      # @param tick [Integer] which stat to show.
      # @param x [Integer] the board's left column on the canvas.
      # @param top [Integer] the band's first row.
      # @return [nil]
      # @example
      #   line.draw(canvas, state, tick: 0, x: 0, top: 24)
      def draw(canvas, game, tick:, x:, top:)
        return @stats.draw(canvas, game, tick: tick, x: x, top: top) if rotates?(game)

        @situation.draw(canvas, game, x: x, top: top)
      end
    end
  end
end
