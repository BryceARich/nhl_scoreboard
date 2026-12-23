# frozen_string_literal: true

module Scoreboard
  module NFL
    # The top row of a football board as a field position bar (C1-79): as long as the yards left to the
    # end zone, in the color of the team with the ball. It sits against the far side from the logo of the
    # team being scored on and shrinks toward that logo, so it also shows who has the ball: the away team
    # (left logo) attacks the right, and the home team attacks the left.
    #
    # Inside the 20 the whole bar pulses, one color at a time: the team's, red, then white. A red team
    # pulses red and white. Each color fades up and down, with no mixing between two of them, so a gold
    # or yellow team never turns orange on the way to red (ADR 0162). The colors are {TeamColors}'s, which
    # already brighten dark ones and give black teams their other color.
    #
    # It isn't drawn by any board yet: live NFL games are C1-78.
    #
    # @example
    #   Scoreboard::NFL::FieldPositionBar.draw(canvas, tri_code: "DEN", side: :away, yards: 35, now: 0.0)
    module FieldPositionBar
      # @return [Integer] the yards to go at and inside which the bar pulses.
      RED_ZONE_YARDS = 20
      # @return [Array<Integer>] the red zone's red.
      RED = [255, 0, 0].freeze
      # @return [Array<Integer>] the red zone's white.
      WHITE = [255, 255, 255].freeze
      # @return [Array<String>] the teams whose own color is red, which pulse red and white only.
      RED_TEAMS = %w[ARI ATL KC SF TB WSH].freeze
      # @return [Float] seconds each color of the pulse takes to fade up and down.
      PULSE_SECONDS = 0.8
      # @return [Float] how bright a color is where it hands over to the next, from 0 to 1.
      DIMMEST = 0.3

      # Draws the bar in the top row of a board. Draws nothing with no possession: a nil +tri_code+,
      # +side+ or +yards+, such as at halftime. It never sleeps; the pulse follows +now+.
      #
      # @param canvas [Canvas, FakeCanvas] the canvas.
      # @param tri_code [String, nil] the team with the ball.
      # @param side [Symbol, nil] which team that is, +:away+ or +:home+.
      # @param yards [Integer, nil] yards to the end zone it attacks.
      # @param now [Numeric] the loop's clock, in seconds.
      # @param x [Integer] the board's left column.
      # @param y [Integer] the board's top row.
      # @return [nil]
      # @raise [ArgumentError] if +side+ is neither +:away+, +:home+ nor nil.
      # @example
      #   Scoreboard::NFL::FieldPositionBar.draw(canvas, tri_code: "PIT", side: :home, yards: 8, now: now)
      def self.draw(canvas, tri_code:, side:, yards:, now:, x: 0, y: 0)
        return nil unless tri_code && side && yards
        raise ArgumentError, "no side #{side.inspect}" unless %i[away home].include?(side)

        length = length_for(yards)
        left = (side == :away) ? x + BoardShape::WIDTH - length : x
        color = color_for(tri_code, yards, now)
        length.times { |column| canvas.set_pixel(left + column, y, *color) }
        nil
      end

      # @param yards [Integer] yards to the end zone.
      # @return [Integer] the bar's length in columns: 64 for 100 yards, and never less than 1.
      # @example
      #   Scoreboard::NFL::FieldPositionBar.length_for(50) # => 32
      def self.length_for(yards)
        (yards * BoardShape::WIDTH / 100.0).round.clamp(1, BoardShape::WIDTH)
      end

      # @param tri_code [String] the team with the ball.
      # @param yards [Integer] yards to the end zone.
      # @param now [Numeric] the loop's clock, in seconds.
      # @return [Array<Integer>] the bar's color at that moment, `[r, g, b]`.
      # @example
      #   Scoreboard::NFL::FieldPositionBar.color_for("DEN", 60, 0.0) # => [252, 76, 2]
      def self.color_for(tri_code, yards, now)
        team = TeamColors.rgb_for(tri_code)
        return team if yards > RED_ZONE_YARDS

        colors = RED_TEAMS.include?(tri_code) ? [RED, WHITE] : [team, RED, WHITE]
        turn, part = (now / PULSE_SECONDS.to_f).divmod(1)
        level = DIMMEST + ((1 - DIMMEST) * Math.sin(Math::PI * part))
        colors[turn % colors.size].map { |channel| (channel * level).round }
      end
    end
  end
end
