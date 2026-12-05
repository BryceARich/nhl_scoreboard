# frozen_string_literal: true

require_relative "scoreboard_layout"

module NhlScoreboard
  # How a line in the band under a board is laid out, shared by {StatsLine} and {SituationLine}: the
  # away team's text under the away logo on the left, a middle text, and the home team's under the
  # home logo on the right. A side's text too wide for its logo's columns lines up with the board's
  # outer edge instead. The including class gives the font with a +font+ reader. The canvas isn't
  # cleared, so the caller clears it first.
  #
  # @example
  #   class Line
  #     include NhlScoreboard::BandLine
  #     attr_reader :font
  #   end
  module BandLine
    # @return [Integer] the band's height, in rows; the text is centred in it.
    HEIGHT = 8

    private

    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param away [String] the text under the away logo; may be empty.
    # @param middle [String] the text in the middle of the board.
    # @param home [String] the text under the home logo; may be empty.
    # @param x [Integer] the board's left column on the canvas.
    # @param top [Integer] the band's first row.
    # @return [void]
    def draw_band(canvas, away, middle, home, x:, top:)
      row = top + ((HEIGHT - font.height) / 2) + font.baseline
      draw_at(canvas, x + [centred(ScoreboardLayout::AWAY_LOGO_X, ScoreboardLayout::LOGO_SIZE, away), 0].max, row, away)
      draw_at(canvas, x + centred(0, ScoreboardLayout::BOARD_WIDTH, middle), row, middle)
      right = ScoreboardLayout::BOARD_WIDTH - width_of(home)
      draw_at(canvas, x + [centred(ScoreboardLayout::HOME_LOGO_X, ScoreboardLayout::LOGO_SIZE, home), right].min, row, home)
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
    # @param text [String] the text; nothing is drawn when it is empty.
    # @return [void]
    def draw_at(canvas, left, row, text)
      canvas.draw_text(font, left, row, *ScoreboardLayout::TEXT_COLOR, text) unless text.empty?
    end
  end
end
