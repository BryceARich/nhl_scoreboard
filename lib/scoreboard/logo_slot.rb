# frozen_string_literal: true

require_relative "board_shape"

module Scoreboard
  # Draws a team's logo in a board's logo slot, or a placeholder box when there is no logo. Every
  # sport's layout uses it.
  #
  # @example
  #   Scoreboard::LogoSlot.draw(canvas, logo, x: 44, y: 0)
  module LogoSlot
    # @return [Array<Integer>] the placeholder's edge, `[r, g, b]`.
    EDGE = [90, 90, 90].freeze
    # @return [Array<Integer>] the placeholder's inside, `[r, g, b]`.
    FILL = [30, 30, 30].freeze

    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param logo [PpmImage, nil] the logo, or nil for the placeholder.
    # @param x [Integer] the slot's left column on the canvas.
    # @param y [Integer] the board's top row; the slot starts {BoardShape::LOGO_Y} below it.
    # @return [void]
    # @example
    #   Scoreboard::LogoSlot.draw(canvas, nil, x: 0, y: 0) # the placeholder
    def self.draw(canvas, logo, x:, y:)
      return logo.draw(canvas, x, y + BoardShape::LOGO_Y) if logo

      size = BoardShape::LOGO_SIZE
      size.times do |dy|
        size.times do |dx|
          edge = dx.zero? || dy.zero? || dx == size - 1 || dy == size - 1
          canvas.set_pixel(x + dx, y + BoardShape::LOGO_Y + dy, *(edge ? EDGE : FILL))
        end
      end
    end
  end
end
