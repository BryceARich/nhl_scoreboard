# frozen_string_literal: true

require_relative "team_names"

module Scoreboard
  module NFL
    # What the ticker says for a score or turnover (C1-81).
    module EventText
      # Each kind of event in words.
      WORDS = {
        "touchdown" => "Touchdown", "field_goal" => "Field goal", "two_point" => "2-point try", "safety" => "Safety",
        "interception" => "Interception", "fumble_recovery" => "Fumble recovery"
      }.freeze

      # @param event [Event] the event.
      # @param favorite [Boolean] true for the favorite team's, which reads as a shout.
      # @return [String] such as "Field goal (DEN) Sam Doe 4:12 Q2", or "BRONCOS FIELD GOAL!!! Sam Doe 4:12 Q2".
      # @example
      #   Scoreboard::NFL::EventText.call(event, favorite: false)
      def self.call(event, favorite:)
        words = WORDS.fetch(event.kind, event.kind)
        head = favorite ? "#{TeamNames.name_for(event.tri_code).upcase} #{words.upcase}!!!" : "#{words} (#{event.tri_code})"
        [head, event.player, event.clock, quarter(event.period)].compact.join(" ")
      end

      def self.quarter(period)
        return nil unless period

        (period > 4) ? "OT" : "Q#{period}"
      end

      private_class_method :quarter
    end
  end
end
