# frozen_string_literal: true

require_relative "../blackout"
require_relative "../board_shape"
require_relative "../logo_slot"
require_relative "field_position_bar"

module Scoreboard
  module NFL
    # Draws one NFL board (C1-78): the away logo left and the home logo right, the quarter, clock and
    # score between them, and each side's timeouts under its logo. The top row is the field position bar
    # ({FieldPositionBar}, C1-79), dark when no team has the ball.
    #
    # @example
    #   Scoreboard::NFL::ScoreboardLayout.new(font).draw(canvas, state, x: 64)
    class ScoreboardLayout
      # The baselines of the quarter, clock and score. They start at row 1, under the bar's row.
      QUARTER_Y = 7
      CLOCK_Y = 14
      SCORE_Y = 21
      # The column the away score ends before, and the one the home score starts at.
      AWAY_SCORE_END = 31
      HOME_SCORE_X = 34
      # The dash between them: its columns, and its row.
      DASH_X = [31, 32].freeze
      DASH_Y = 18
      # Timeout dashes: their row, width, first column within the logo's slot and spacing.
      TIMEOUT_Y = 22
      TIMEOUT_WIDTH = 4
      TIMEOUT_X = 2
      TIMEOUT_STEP = 6
      TIMEOUTS = 3
      # The phases with a ball in play: the bar shows in these only.
      BAR_PHASES = %i[in_progress end_of_quarter overtime].freeze
      YELLOW = [255, 200, 0].freeze

      # @return [BdfFont, Font] the font the text is drawn in.
      attr_reader :font

      # @param font [BdfFont, Font] the font, 5 columns a character for two-digit scores to fit.
      # @example
      #   Scoreboard::NFL::ScoreboardLayout.new(font)
      def initialize(font)
        @font = font
      end

      # Draws one board. It doesn't swap the canvas.
      #
      # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
      # @param game [GameState] the game.
      # @param home_logo [PpmImage, nil] nil draws a placeholder box.
      # @param away_logo [PpmImage, nil] as +home_logo+.
      # @param x [Integer] the board's left column.
      # @param y [Integer] the board's top row.
      # @param now [Numeric, nil] the loop's clock in seconds, which the bar's red zone pulse follows.
      # @return [void]
      # @example
      #   layout.draw(canvas, state, home_logo: home, away_logo: away, x: 0, y: 0)
      def draw(canvas, game, home_logo: nil, away_logo: nil, x: 0, y: 0, now: nil)
        Blackout.rect(canvas, x, y, BoardShape::WIDTH, BoardShape::HEIGHT)
        LogoSlot.draw(canvas, away_logo, x: x + BoardShape::AWAY_LOGO_X, y: y)
        LogoSlot.draw(canvas, home_logo, x: x + BoardShape::HOME_LOGO_X, y: y)
        top, middle = status_lines(game)
        centred(canvas, x, y + QUARTER_Y, top)
        centred(canvas, x, y + CLOCK_Y, middle)
        draw_score(canvas, game, x, y)
        draw_timeouts(canvas, game.away_team.timeouts, x + BoardShape::AWAY_LOGO_X, y)
        draw_timeouts(canvas, game.home_team.timeouts, x + BoardShape::HOME_LOGO_X, y)
        draw_bar(canvas, game, x, y, now)
        nil
      end

      private

      # The two lines above the score: usually the quarter and the clock.
      def status_lines(game)
        case game.phase
        when :pre then ["KICK", kickoff(game)]
        when :in_progress then [quarter(game), game.clock.to_s]
        when :overtime then [overtime(game), game.clock.to_s]
        when :end_of_quarter then ["END", (game.period.to_i > 4) ? overtime(game) : quarter(game)]
        when :halftime then ["HALF", ""]
        when :final then ["FINAL", (game.period.to_i > 4) ? "OT" : ""]
        else ["OFF", ""] # postponed, canceled, or a status the gem can't place
        end
      end

      # "Q2", or "LIVE" when the feed gives no quarter.
      def quarter(game)
        game.period ? "Q#{game.period}" : "LIVE"
      end

      # "OT", then "2OT" and up in a playoff game.
      def overtime(game)
        number = game.period.to_i - 4
        (number > 1) ? "#{number}OT" : "OT"
      end

      # The start in the machine's time zone, on a 12-hour clock.
      def kickoff(game)
        game.start_time ? game.start_time.getlocal.strftime("%l:%M").strip : ""
      end

      def draw_score(canvas, game, x, y)
        away = game.away_team.score
        home = game.home_team.score
        return if away.nil? || home.nil?

        text(canvas, x + AWAY_SCORE_END - width_of(away.to_s), y + SCORE_Y, away.to_s)
        DASH_X.each { |column| canvas.set_pixel(x + column, y + DASH_Y, *BoardShape::TEXT_COLOR) }
        text(canvas, x + HOME_SCORE_X, y + SCORE_Y, home.to_s)
      end

      # No bar with 0 yards to go either: the bottom line also takes that as not known.
      def draw_bar(canvas, game, x, y, now)
        return unless BAR_PHASES.include?(game.phase) && game.possession && game.yards_to_endzone.to_i.positive?

        team = (game.possession == :home) ? game.home_team : game.away_team
        FieldPositionBar.draw(canvas, tri_code: team.tri_code, side: game.possession, yards: game.yards_to_endzone,
          now: now.to_f, x: x, y: y)
      end

      # One dash for each timeout left; a used one stays dark, and an unknown count shows none.
      def draw_timeouts(canvas, left, slot_x, y)
        left.to_i.clamp(0, TIMEOUTS).times do |index|
          TIMEOUT_WIDTH.times do |column|
            canvas.set_pixel(slot_x + TIMEOUT_X + (index * TIMEOUT_STEP) + column, y + TIMEOUT_Y, *YELLOW)
          end
        end
      end

      # Centers on the lit columns: a character's last column is its spacing.
      def centred(canvas, x, baseline, string)
        text(canvas, x + ((BoardShape::WIDTH - width_of(string) + 1) / 2), baseline, string) unless string.empty?
      end

      def width_of(string)
        string.each_char.sum { |char| font.character_width(char.ord) || 0 }
      end

      def text(canvas, column, baseline, string)
        canvas.draw_text(font, column, baseline, *BoardShape::TEXT_COLOR, string)
      end
    end
  end
end
