# frozen_string_literal: true

module NhlScoreboard
  # Blacks out rectangles of a canvas. A canvas can't clear part of itself, so each pixel is set to
  # black one at a time. Used for a board's area ({ScoreboardLayout}) and a ticker band's sides
  # ({GoalTicker}). Works on {Canvas} and {FakeCanvas}, which both have `set_pixel`.
  #
  # @example
  #   NhlScoreboard::Blackout.rect(canvas, 0, 24, 64, 8) # blacks out a 64x8 band at row 24
  module Blackout
    # Sets every pixel in a rectangle to black. Pixels past the canvas's edges are clipped by the
    # canvas; a zero or negative size blacks out nothing.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to black out.
    # @param x [Integer] the rectangle's left column.
    # @param y [Integer] the rectangle's top row.
    # @param width [Integer] the width in columns.
    # @param height [Integer] the height in rows.
    # @return [nil]
    # @example
    #   NhlScoreboard::Blackout.rect(canvas, 10, 4, 3, 2)
    def self.rect(canvas, x, y, width, height)
      height.times do |dy|
        width.times { |dx| canvas.set_pixel(x + dx, y + dy, 0, 0, 0) }
      end
      nil
    end
  end
end
