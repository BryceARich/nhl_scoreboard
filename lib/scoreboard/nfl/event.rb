# frozen_string_literal: true

module Scoreboard
  module NFL
    # A score or turnover in one game (C1-81): what the ticker scrolls and an animation plays for.
    #
    # @!attribute [r] id
    #   @return [String] the play's ID and the kind, so one play can be both a turnover and a touchdown.
    # @!attribute [r] tri_code
    #   @return [String] the team that scored, or that takes the ball.
    # @!attribute [r] kind
    #   @return [String] one of {EVENTS} other than "win".
    # @!attribute [r] player
    #   @return [String, nil] who to name, when the feed says.
    # @!attribute [r] period
    #   @return [Integer, nil] the quarter; 5 and up is overtime.
    # @!attribute [r] clock
    #   @return [String, nil] the time left in it at the play, as `M:SS`.
    Event = Struct.new(:id, :tri_code, :kind, :player, :period, :clock) do
      # @return [Sport] the NFL.
      # @example
      #   event.sport.key # => :nfl
      def sport
        NFL::SPORT
      end
    end
  end
end
