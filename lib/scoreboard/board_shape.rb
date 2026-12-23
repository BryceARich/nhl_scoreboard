# frozen_string_literal: true

module Scoreboard
  # The measurements every sport's board shares: its size, the two logo slots and the band under it.
  # A sport's layout and bottom line draw inside these, so boards of different sports sit side by side.
  #
  # @example
  #   layout.draw(canvas, game, x: Scoreboard::BoardShape::WIDTH) # the second board
  module BoardShape
    # @return [Integer] the width of one board, in columns.
    WIDTH = 64
    # @return [Integer] the height of one board, in rows; the band starts below.
    HEIGHT = 24
    # @return [Integer] the height of the band under a board, in rows.
    BAND_HEIGHT = 8
    # @return [Integer] the logo box's width and height.
    LOGO_SIZE = 20
    # @return [Integer] the column of the away logo's left edge, from the board's left edge (the left slot).
    AWAY_LOGO_X = 0
    # @return [Integer] the column of the home logo's left edge, from the board's left edge (the right slot).
    HOME_LOGO_X = 44
    # @return [Integer] the row of both logos' top edge.
    LOGO_Y = 2
    # @return [Array<Integer>] the color of a board's text, `[r, g, b]`.
    TEXT_COLOR = [255, 255, 255].freeze
  end
end
