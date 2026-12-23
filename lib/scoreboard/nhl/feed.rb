# frozen_string_literal: true

require_relative "../day_scores"
require_relative "../feed"
require_relative "live_games"

module Scoreboard
  module NHL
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
