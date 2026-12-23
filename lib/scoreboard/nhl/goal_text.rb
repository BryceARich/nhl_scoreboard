# frozen_string_literal: true

require_relative "team_names"

module Scoreboard
  module NHL
    # What the ticker says for a goal: the team and scorer, when, and in which period.
    module GoalText
      # @param goal [#tri_code, #scorer, #clock, #period] the goal.
      # @param favorite [Boolean] true for a goal by the favorite team, which reads as a shout.
      # @return [String] for example "Goal (CHI) MacKinnon 03:21 P2", or "AVALANCHE GOAL!!! MacKinnon 03:21 P2".
      # @example
      #   Scoreboard::NHL::GoalText.call(goal, favorite: false) # => "Goal (COL) MacKinnon 03:21 P2"
      def self.call(goal, favorite:)
        team = favorite ? "#{TeamNames.name_for(goal.tri_code).upcase} GOAL!!!" : "Goal (#{goal.tri_code})"
        "#{team} #{goal.scorer} #{goal.clock} P#{goal.period}"
      end
    end
  end
end
