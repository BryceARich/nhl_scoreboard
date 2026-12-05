# frozen_string_literal: true

require_relative "scoreboard_layout"

module NhlScoreboard
  # One board's shots on goal, for the band under it while no goal is ticking (C1-22, ADR 0054): the
  # away team's count under the away logo on the left, `SOG` in the middle, and the home team's count
  # under the home logo on the right. It draws nothing before the game starts, in a shootout, or when
  # either count is unknown. The canvas isn't cleared, so the caller clears it first.
  #
  # @example
  #   shots = NhlScoreboard::ShotsLine.new(font)
  #   shots.draw(canvas, state, x: 64, top: 24)
  class ShotsLine
    # @return [String] the text between the two counts.
    LABEL = "SOG"
    # @return [Integer] the band's height, in rows; the text is centred in it.
    HEIGHT = 8
    # @return [Array<Symbol>] the phases that leave the band empty.
    HIDDEN_PHASES = %i[pre shootout].freeze

    # @return [BdfFont, Font] the font for the counts and the label.
    attr_reader :font

    # @param font [BdfFont, Font] a font with the digits and the letters of {LABEL}.
    # @return [ShotsLine]
    # @example
    #   NhlScoreboard::ShotsLine.new(NhlScoreboard::BdfFont.load("fonts/5x7.bdf"))
    def initialize(font)
      @font = font
    end

    # Draws one game's shots in the band under its board.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param game [#phase, #home_team, #away_team] the game's state; each team answers +shots+.
    # @param x [Integer] the board's left column on the canvas.
    # @param top [Integer] the band's first row.
    # @return [nil]
    # @example
    #   shots.draw(canvas, state, x: 0, top: 24)
    def draw(canvas, game, x: 0, top: ScoreboardLayout::BOARD_HEIGHT)
      away = game.away_team.shots
      home = game.home_team.shots
      return nil if HIDDEN_PHASES.include?(game.phase) || away.nil? || home.nil?

      row = top + ((HEIGHT - font.height) / 2) + font.baseline
      draw_centred(canvas, x + ScoreboardLayout::AWAY_LOGO_X, ScoreboardLayout::LOGO_SIZE, row, away.to_s)
      draw_centred(canvas, x, ScoreboardLayout::BOARD_WIDTH, row, LABEL)
      draw_centred(canvas, x + ScoreboardLayout::HOME_LOGO_X, ScoreboardLayout::LOGO_SIZE, row, home.to_s)
      nil
    end

    private

    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param left [Integer] the span's left column.
    # @param width [Integer] the span's width in columns.
    # @param row [Integer] the text's baseline.
    # @param text [String] the text to centre in the span.
    # @return [void]
    def draw_centred(canvas, left, width, row, text)
      text_width = text.each_char.sum { |char| font.character_width(char.ord) || 0 }
      canvas.draw_text(font, left + ((width - text_width) / 2), row, *ScoreboardLayout::TEXT_COLOR, text)
    end
  end
end
