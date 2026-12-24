# frozen_string_literal: true

require_relative "day_scores"
require_relative "feed"
require_relative "sport"
require_relative "nfl/bottom_line"
require_relative "nfl/field_position_bar"
require_relative "nfl/game_state"
require_relative "nfl/scoreboard_layout"
require_relative "nfl/team_colors"
require_relative "nfl/team_logos"
require_relative "nfl/team_names"

module Scoreboard
  # American football, as the scoreboard shows it (C1-78). Everything here is the NFL's own.
  module NFL
    # The events a team has an animation for, in the order the animation player goes through them.
    EVENTS = %w[touchdown field_goal two_point safety interception fumble_recovery win].freeze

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

    # Stands in until finished games can be replayed (C1-82).
    module PlayByPlay
      # @raise [Error] always.
      # @example
      #   Scoreboard::NFL::PlayByPlay.snapshots(payload)
      def self.snapshots(_payload, **)
        raise Error, "NFL games can't be replayed yet"
      end
    end

    # The ticker has no NFL items to word until C1-81.
    TICKER_TEXT = ->(_item, favorite:) { "" }

    # @return [Sport] the NFL: its teams and the parts the shared classes ask for.
    SPORT = Sport.new(key: :nfl, logos: TeamLogos, colors: TeamColors, names: TeamNames, events: EVENTS,
      state: GameState, layout: ScoreboardLayout, bottom_line: BottomLine, ticker_text: TICKER_TEXT,
      event_rules: EventRules, play_by_play: PlayByPlay)

    # Today's NFL games, read through the `sports_ingest` gem and polled at the rate it asks for. The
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
      Feed.new(name: SPORT.key.to_s, source: DayScores.new(scores: ->(date) { todays(api.scores, date) }),
        poll_interval: ->(game) { api::PollInterval.for_phase(game.phase) })
    end

    # @param games [Array<SportsIngest::NFL::GameScore>] the week's games.
    # @param date [Date] today.
    # @return [Array<GameState>] the games to follow today.
    # @example
    #   Scoreboard::NFL.todays(SportsIngest::NFL.scores, Date.today)
    def self.todays(games, date)
      games.map { |game| GameState.from_score(game) }
        .select { |state| state.live? || state.start_time.getlocal.to_date == date }
    end
  end
end
