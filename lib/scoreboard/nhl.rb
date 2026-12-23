# frozen_string_literal: true

require_relative "sport"
require_relative "nhl/bottom_line"
require_relative "nhl/event_rules"
require_relative "nhl/feed"
require_relative "nhl/game_state"
require_relative "nhl/goal_text"
require_relative "nhl/live_games"
require_relative "nhl/play_by_play"
require_relative "nhl/scoreboard_layout"
require_relative "nhl/team_colors"
require_relative "nhl/team_logos"
require_relative "nhl/team_names"

module Scoreboard
  # Hockey, as the scoreboard shows it. Everything here is the NHL's own; the classes one level up are
  # shared by every sport and don't know about it (ADR 0159).
  module NHL
    # @return [Sport] the NHL: its teams and the parts the shared classes ask for.
    SPORT = Sport.new(key: :nhl, logos: TeamLogos, colors: TeamColors, names: TeamNames, events: EventRules::EVENTS,
      state: GameState, layout: ScoreboardLayout, bottom_line: BottomLine, ticker_text: GoalText, event_rules: EventRules,
      play_by_play: PlayByPlay)
  end
end
