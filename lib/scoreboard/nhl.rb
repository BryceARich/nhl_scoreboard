# frozen_string_literal: true

require_relative "day_scores"
require_relative "feed"
require_relative "sport"
require_relative "nhl/bottom_line"
require_relative "nhl/event_rules"
require_relative "nhl/game_state"
require_relative "nhl/goal_sound"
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

    # Today's NHL games, read through the `sports_ingest` gem with their goals and team stats, and polled
    # at the rate the gem asks for. It loads the gem, which nothing else here needs.
    #
    # @return [Scoreboard::Feed]
    # @raise [LoadError] if the gem isn't installed.
    # @example
    #   Scoreboard::MainLoop.new(feeds: [Scoreboard::NHL.feed], display: display, picker: picker)
    def self.feed
      require "sports_ingest/nhl"

      api = SportsIngest::NHL
      live = LiveGames.new(goals: ->(id) { api.goals(id) }, player: ->(id) { api.player(id) }, team_stats: ->(id) { api.team_stats(id) })
      Feed.new(name: SPORT.key.to_s, source: DayScores.new(scores: ->(date) { live.call(api.scores(date: date)) }),
        poll_interval: ->(game) { api::PollInterval.for_phase(game.phase) })
    end
  end
end
