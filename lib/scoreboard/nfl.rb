# frozen_string_literal: true

require_relative "nfl/field_position_bar"
require_relative "nfl/team_colors"
require_relative "nfl/team_logos"

module Scoreboard
  # American football. So far it has its teams, their colors and their animations; its boards and
  # live games aren't built yet.
  module NFL
    # What {AnimationLibrary} and {AnimationTour} ask of a sport, for football: enough to find and play
    # its animations. It becomes a full {Sport} when football has a board.
    AnimationSet = Struct.new(:key, :logos, :events) do
      # @return [Array<String>] every current team's code.
      # @example
      #   Scoreboard::NFL::ANIMATIONS.team_codes.size # => 32
      def team_codes
        logos.codes
      end

      # @param tri_code [String] a team's code.
      # @return [String, nil] its animation folder's name, or nil for a code that isn't a current team.
      # @example
      #   Scoreboard::NFL::ANIMATIONS.logo_name("GB") # => "nfl/packers"
      def logo_name(tri_code)
        logos.name_for(tri_code)
      end
    end

    # @return [Array<String>] the events a team has an animation for, in the order the player goes through them.
    EVENTS = %w[touchdown field_goal two_point safety interception fumble_recovery win].freeze

    # @return [AnimationSet] the NFL's animations.
    ANIMATIONS = AnimationSet.new(:nfl, TeamLogos, EVENTS).freeze
  end
end
