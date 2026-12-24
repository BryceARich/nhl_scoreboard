# frozen_string_literal: true

require_relative "../band_line"

module Scoreboard
  module NFL
    # The line under an NFL board (C1-78): down, distance and where the ball is, such as `3&8 KC15`.
    # It is blank when the feed gives no down, and before, between halves and after the game.
    #
    # @example
    #   Scoreboard::NFL::BottomLine.new(font).draw(canvas, state, tick: 0, x: 0, top: 24)
    class BottomLine
      include BandLine

      # The phases with a next play to describe.
      PHASES = %i[in_progress end_of_quarter overtime].freeze

      # @return [BdfFont, Font] the font the line is drawn in.
      attr_reader :font

      # @param font [BdfFont, Font] the font for the line.
      # @example
      #   Scoreboard::NFL::BottomLine.new(font)
      def initialize(font)
        @font = font
      end

      # @param _game [GameState] the game.
      # @return [Boolean] false: there is only one line.
      # @example
      #   line.rotates?(state) # => false
      def rotates?(_game)
        false
      end

      # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
      # @param game [GameState] the game.
      # @param tick [Integer] unused.
      # @param x [Integer] the board's left column.
      # @param top [Integer] the band's first row.
      # @return [void]
      # @example
      #   line.draw(canvas, state, tick: 0, x: 64, top: 24)
      def draw(canvas, game, tick:, x:, top:)
        draw_band(canvas, "", text_for(game), "", x: x, top: top)
      end

      # @param game [GameState] the game.
      # @return [String] the line, empty when there is nothing to say.
      # @example
      #   line.text_for(state) # => "3&8 KC15"
      def text_for(game)
        return "" unless PHASES.include?(game.phase) && game.down && game.distance

        yards = game.yards_to_endzone
        goal = yards&.positive? && game.distance >= yards
        ["#{game.down}&#{goal ? "G" : to_go(game)}", spot(game)].compact.join(" ")
      end

      private

      # The yards to go, or "IN" for less than one.
      def to_go(game)
        game.distance.zero? ? "IN" : game.distance
      end

      # The team whose half the ball is in and the yard line, or "50"; nil when the feed doesn't say.
      def spot(game)
        yards = game.yards_to_endzone
        return unless game.possession && yards&.between?(1, 99)
        return "50" if yards == 50

        offense, defense = [game.home_team, game.away_team]
        offense, defense = defense, offense if game.possession == :away
        (yards > 50) ? "#{offense.tri_code}#{100 - yards}" : "#{defense.tri_code}#{yards}"
      end
    end
  end
end
