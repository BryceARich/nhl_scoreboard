# frozen_string_literal: true

require_relative "band_line"
require_relative "scoreboard_layout"

module NhlScoreboard
  # One board's power play, short-handed play or empty net, for the band under it while it lasts
  # (C1-27, ADR 0063). It takes the place of the team stats on that board only. Laid out as
  # {BandLine} does:
  #
  # - a power play: `PP` under the team that has it, and the strength in the middle, such as `5v4`,
  #   larger side first;
  # - even strength short of five, such as `4v4`: the strength alone;
  # - an empty net: `EN` under each team whose net is empty, and the strength with that team's
  #   skaters first, such as `6v5` (larger first when both nets are empty).
  #
  # Nothing is special outside regulation and overtime play, in a penalty shot (a side with no
  # skaters), at five-on-five with both goalies in, or at three-on-three with both goalies in during
  # overtime, which is how regular-season overtime is played.
  #
  # @example
  #   line = NhlScoreboard::SituationLine.new(font)
  #   line.draw(canvas, state, x: 64, top: 24) if line.shows?(state)
  class SituationLine
    include BandLine

    # @return [Array<Symbol>] the phases in which a situation is shown.
    SHOWN_PHASES = %i[regulation overtime].freeze

    # @return [BdfFont, Font] the font for the labels and the strength.
    attr_reader :font

    # @param font [BdfFont, Font] a font with the digits and the letters of `PP`, `EN` and `v`.
    # @return [SituationLine]
    # @example
    #   NhlScoreboard::SituationLine.new(NhlScoreboard::BdfFont.load("fonts/5x7.bdf"))
    def initialize(font)
      @font = font
    end

    # Whether a game has a situation to show instead of its team stats.
    #
    # @param game [#phase, #situation] the game's state; a situation answers the fields of
    #   {GameState::Situation}, and +full_strength?+.
    # @return [Boolean]
    # @example
    #   line.shows?(state) # => false at five-on-five
    def shows?(game)
      situation = game.situation
      return false unless situation && SHOWN_PHASES.include?(game.phase)
      return false if situation.full_strength?
      return false if [situation.away_skaters, situation.home_skaters].include?(0)

      !overtime_three_on_three?(game.phase, situation)
    end

    # Draws a game's situation in the band under its board, if it has one to show ({#shows?}).
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param game [#phase, #situation] the game's state, as for {#shows?}.
    # @param x [Integer] the board's left column on the canvas.
    # @param top [Integer] the band's first row.
    # @return [nil]
    # @example
    #   line.draw(canvas, state, x: 0, top: 24)
    def draw(canvas, game, x: 0, top: ScoreboardLayout::BOARD_HEIGHT)
      return nil unless shows?(game)

      draw_band(canvas, *texts(game.situation), x: x, top: top)
      nil
    end

    private

    # @param phase [Symbol] the game's phase.
    # @param situation [GameState::Situation] who is on the ice.
    # @return [Boolean] whether this is overtime's normal three-on-three.
    def overtime_three_on_three?(phase, situation)
      phase == :overtime && situation.away_goalie_in && situation.home_goalie_in &&
        situation.away_skaters == 3 && situation.home_skaters == 3
    end

    # @param situation [GameState::Situation] a situation to show.
    # @return [Array(String, String, String)] the away, middle and home texts.
    def texts(situation)
      away = situation.away_skaters
      home = situation.home_skaters
      larger_first = [away, home].max, [away, home].min
      empty = [!situation.away_goalie_in, !situation.home_goalie_in]
      if empty.any?
        order = case empty
        when [true, false] then [away, home]
        when [false, true] then [home, away]
        else larger_first
        end
        labels = empty.map { |gone| gone ? "EN" : "" }
      else
        order = larger_first
        labels = [(away > home) ? "PP" : "", (home > away) ? "PP" : ""]
      end
      [labels.first, order.join("v"), labels.last]
    end
  end
end
