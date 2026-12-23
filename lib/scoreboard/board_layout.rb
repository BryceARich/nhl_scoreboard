# frozen_string_literal: true

module Scoreboard
  # Draws each game's board with its own sport's layout ({Sport#new_layout}), so games of different
  # sports can be on the boards at once. A sport's layout is built the first time one of its games is
  # drawn, and kept.
  #
  # @example
  #   layout = Scoreboard::BoardLayout.new(font)
  #   layout.draw(canvas, game, home_logo: home, away_logo: away, x: 64, now: 12.5)
  class BoardLayout
    # @return [BdfFont, Font] the font every layout is built with.
    attr_reader :font

    # @param font [BdfFont, Font] the font for the boards.
    # @example
    #   Scoreboard::BoardLayout.new(Scoreboard::BdfFont.load("fonts/5x7.bdf"))
    def initialize(font)
      @font = font
      @layouts = {}
    end

    # @param sport [Sport] a sport.
    # @return [#draw] its layout.
    # @example
    #   layout.for_sport(game.sport)
    def for_sport(sport)
      @layouts[sport.key] ||= sport.new_layout(font)
    end

    # Draws one game's board. It doesn't swap the canvas.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param game [#sport] the game's state, in the shape its sport's layout reads.
    # @param placement [Hash] +home_logo:+, +away_logo:+, +x:+, +y:+ and +now:+, passed on to the layout.
    # @return [void]
    # @example
    #   layout.draw(canvas, game, home_logo: home, away_logo: nil, x: 64, y: 0, now: 12.5)
    def draw(canvas, game, **placement)
      for_sport(game.sport).draw(canvas, game, **placement)
    end
  end
end
