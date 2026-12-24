# frozen_string_literal: true

module Scoreboard
  module NFL
    # Finds no events: live games don't play animations until C1-81.
    class EventRules
      # @param _game [GameState] the game.
      # @return [Array] no changes.
      # @example
      #   Scoreboard::NFL::EventRules.new.changes(state) # => []
      def changes(_game) = []

      # @param _game [GameState] the game.
      # @return [Array] no ids.
      # @example
      #   Scoreboard::NFL::EventRules.new.ids(state) # => []
      def ids(_game) = []
    end
  end
end
