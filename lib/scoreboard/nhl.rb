# frozen_string_literal: true

require_relative "sport"
require_relative "team_colors"
require_relative "team_logos"
require_relative "team_names"

module Scoreboard
  # Hockey, as the scoreboard shows it.
  module NHL
    # @return [Sport] the NHL and its teams.
    SPORT = Sport.new(key: :nhl, logos: TeamLogos, colors: TeamColors, names: TeamNames)
  end
end
