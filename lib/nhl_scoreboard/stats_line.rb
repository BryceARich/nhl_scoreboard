# frozen_string_literal: true

require_relative "scoreboard_layout"
require_relative "team_stat"

module NhlScoreboard
  # One board's team stat, for the band under it while no goal is ticking (C1-22, C1-25, ADRs 0054
  # and 0060): the away team's value under the away logo on the left, the stat's label in the middle,
  # and the home team's under the home logo on the right. A value too wide for its logo's columns
  # lines up with the board's outer edge instead. It draws nothing before the game starts, in a
  # shootout, or when the game has no stat both teams have a value for. The canvas isn't cleared, so
  # the caller clears it first.
  #
  # @example
  #   stats = NhlScoreboard::StatsLine.new(font)
  #   stats.draw(canvas, state, tick: 1, x: 64, top: 24)
  class StatsLine
    # @return [Integer] the band's height, in rows; the text is centred in it.
    HEIGHT = 8
    # @return [Array<Symbol>] the phases that leave the band empty.
    HIDDEN_PHASES = %i[pre shootout].freeze

    # @return [BdfFont, Font] the font for the values and the label.
    attr_reader :font

    # @param font [BdfFont, Font] a font with the digits, "/" and the letters of the labels.
    # @return [StatsLine]
    # @example
    #   NhlScoreboard::StatsLine.new(NhlScoreboard::BdfFont.load("fonts/5x7.bdf"))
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
      row = top + ((HEIGHT - font.height) / 2) + font.baseline
      away = stat.text_for(game.away_team)
      home = stat.text_for(game.home_team)
      draw_at(canvas, x + [centred(ScoreboardLayout::AWAY_LOGO_X, ScoreboardLayout::LOGO_SIZE, away), 0].max, row, away)
      draw_at(canvas, x + centred(0, ScoreboardLayout::BOARD_WIDTH, stat.label), row, stat.label)
      right = ScoreboardLayout::BOARD_WIDTH - width_of(home)
      draw_at(canvas, x + [centred(ScoreboardLayout::HOME_LOGO_X, ScoreboardLayout::LOGO_SIZE, home), right].min, row, home)
      nil
    end

    private

    # @param game [#home_team, #away_team] the game.
    # @return [Array<TeamStat>] the stats both teams have a value for, in rotation order.
    def available(game)
      TeamStat::ALL.select { |stat| stat.text_for(game.away_team) && stat.text_for(game.home_team) }
    end

    # @param left [Integer] a span's left column.
    # @param width [Integer] the span's width in columns.
    # @param text [String] the text to centre in it.
    # @return [Integer] the text's left column.
    def centred(left, width, text)
      left + ((width - width_of(text)) / 2)
    end

    # @param text [String] some text.
    # @return [Integer] its width in columns.
    def width_of(text)
      text.each_char.sum { |char| font.character_width(char.ord) || 0 }
    end

    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param left [Integer] the text's left column.
    # @param row [Integer] the text's baseline.
    # @param text [String] the text.
    # @return [void]
    def draw_at(canvas, left, row, text)
      canvas.draw_text(font, left, row, *ScoreboardLayout::TEXT_COLOR, text)
    end
  end
end
