# frozen_string_literal: true

require_relative "../band_line"
require_relative "scoreboard_layout"
require_relative "team_stat"

module Scoreboard
  module NHL
    # One board's team stat, for the band under it while no goal is ticking (C1-22, C1-25, ADRs 0054
    # and 0060): the away team's value, the stat's label and the home team's value, laid out as
    # {BandLine} does. It draws nothing before the game starts, in a shootout, or when the game has no
    # stat both teams have a value for. The canvas isn't cleared, so the caller clears it first.
    #
    # @example
    #   stats = Scoreboard::NHL::StatsLine.new(font)
    #   stats.draw(canvas, state, tick: 1, x: 64, top: 24)
    class StatsLine
      include BandLine

      # @return [Array<Symbol>] the phases that leave the band empty.
      HIDDEN_PHASES = %i[pre shootout].freeze

      # @return [BdfFont, Font] the font for the values and the label.
      attr_reader :font

      # @param font [BdfFont, Font] a font with the digits, "/" and the letters of the labels.
      # @return [StatsLine]
      # @example
      #   Scoreboard::NHL::StatsLine.new(Scoreboard::BdfFont.load("fonts/5x7.bdf"))
      def initialize(font)
        @font = font
      end

      # Draws one of a game's stats in the band under its board. The game's own list of stats, those
      # both teams have, is what +tick+ counts through, so a missing stat is skipped, not drawn blank.
      #
      # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
      # @param game [#phase, #home_team, #away_team] the game's state; each team answers the fields of {TeamStat::ALL}.
      # @param tick [Integer] the rotation's position; it wraps around the game's stats.
      # @param x [Integer] the board's left column on the canvas.
      # @param top [Integer] the band's first row.
      # @return [nil]
      # @example
      #   stats.draw(canvas, state, tick: 0, x: 0, top: 24)
      def draw(canvas, game, tick: 0, x: 0, top: ScoreboardLayout::BOARD_HEIGHT)
        return nil if HIDDEN_PHASES.include?(game.phase)

        shown = available(game)
        return nil if shown.empty?

        stat = shown[tick % shown.size]
        draw_band(canvas, stat.text_for(game.away_team), stat.label, stat.text_for(game.home_team), x: x, top: top)
        nil
      end

      private

      # @param game [#home_team, #away_team] the game.
      # @return [Array<TeamStat>] the stats both teams have a value for, in rotation order.
      def available(game)
        TeamStat::ALL.select { |stat| stat.text_for(game.away_team) && stat.text_for(game.home_team) }
      end
    end
  end
end
