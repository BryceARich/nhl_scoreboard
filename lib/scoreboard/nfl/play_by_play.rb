# frozen_string_literal: true

require_relative "../error"

module Scoreboard
  module NFL
    # Stands in until finished games can be replayed (C1-82).
    module PlayByPlay
      # @raise [Error] always.
      # @example
      #   Scoreboard::NFL::PlayByPlay.snapshots(payload)
      def self.snapshots(_payload, **)
        raise Error, "NFL games can't be replayed yet"
      end
    end
  end
end
