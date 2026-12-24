# frozen_string_literal: true

require_relative "day_scores"
require_relative "feed"
require_relative "sport"
require_relative "nfl/bottom_line"
require_relative "nfl/event_rules"
require_relative "nfl/event_text"
require_relative "nfl/field_position_bar"
require_relative "nfl/game_state"
require_relative "nfl/live_games"
require_relative "nfl/play_by_play"
require_relative "nfl/scoreboard_layout"
require_relative "nfl/team_colors"
require_relative "nfl/team_logos"
require_relative "nfl/team_names"

module Scoreboard
  # American football, as the scoreboard shows it (C1-78). Everything here is the NFL's own.
  module NFL
    # The events a team has an animation for, in the order the animation player goes through them.
    EVENTS = %w[touchdown field_goal two_point safety interception fumble_recovery win].freeze

    # @return [Sport] the NFL: its teams and the parts the shared classes ask for.
    SPORT = Sport.new(key: :nfl, logos: TeamLogos, colors: TeamColors, names: TeamNames, events: EVENTS,
      state: GameState, layout: ScoreboardLayout, bottom_line: BottomLine, ticker_text: EventText,
      event_rules: EventRules, play_by_play: PlayByPlay)

    # Today's NFL games, read through the `sports_ingest` gem with their scores and turnovers
    # ({LiveGames}), and polled at the rate it asks for. The
    # gem gives the whole week, so this keeps the games that start today, on the machine's clock, and
    # any still being played (ADR 0161). It loads the gem, which nothing else here needs.
    #
    # @return [Scoreboard::Feed]
    # @raise [LoadError] if the gem isn't installed.
    # @example
    #   Scoreboard::MainLoop.new(feeds: [Scoreboard::NFL.feed], display: display, picker: picker)
    def self.feed
      require "sports_ingest/nfl"

      api = SportsIngest::NFL
      live = LiveGames.new(plays: ->(id) { api.plays(id) })
      Feed.new(name: SPORT.key.to_s, source: DayScores.new(scores: ->(date) { live.call(todays(api.scores, date)) }),
        poll_interval: ->(game) { api::PollInterval.for_phase(live.pending?(game) ? :in_progress : game.phase) })
    end

    # @param games [Array<SportsIngest::NFL::GameScore>] the week's games.
    # @param date [Date] today.
    # @return [Array<SportsIngest::NFL::GameScore>] the games to follow today.
    # @example
    #   Scoreboard::NFL.todays(SportsIngest::NFL.scores, Date.today)
    def self.todays(games, date)
      games.select { |game| game.live? || game.start_time.getlocal.to_date == date }
    end
  end
end
