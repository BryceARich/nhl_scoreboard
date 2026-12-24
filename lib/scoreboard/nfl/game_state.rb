# frozen_string_literal: true

require "time"

require_relative "../error"
require_relative "event"

module Scoreboard
  module NFL
    # One NFL game as a board shows it (C1-78). The readers are the ones `sports_ingest`'s
    # +GameScore+ has, with +period+ for the quarter and +clock+ as text.
    class GameState < Struct.new(:phase, :period, :clock, :start_time, :home_team, :away_team,
      :possession, :down, :distance, :yards_to_endzone, :red_zone, :events, :settled)
      # Where a game can stand, as `sports_ingest` names them.
      PHASES = %i[pre in_progress end_of_quarter halftime overtime final unknown].freeze

      # The phases of a game that has started and isn't over.
      LIVE_PHASES = %i[in_progress end_of_quarter halftime overtime].freeze

      # The sides +possession+ can name.
      SIDES = %i[home away].freeze

      # One side: its code, score (nil before the game) and timeouts left (nil when the feed gives none).
      Team = Struct.new(:tri_code, :score, :timeouts)

      # Takes the fields in order. +events+, the game's scores and turnovers, is empty unless given,
      # and +settled+, false while a final game's events are still coming, is true unless given.
      def initialize(*fields)
        super
        self.events ||= []
        self.settled = true if settled.nil?
      end

      # @param game [SportsIngest::NFL::GameScore] a game from the feed.
      # @return [GameState]
      # @example
      #   SportsIngest::NFL.scores.map { |game| Scoreboard::NFL::GameState.from_score(game) }
      def self.from_score(game)
        team = ->(side) { Team.new(side.tri_code, side.score, side.timeouts) }
        new(game.phase, game.quarter, game.clock, game.start_time, team.call(game.home_team), team.call(game.away_team),
          game.possession, game.down, game.distance, game.yards_to_endzone, game.red_zone)
      end

      # @param data [Hash] a state with string keys, as {#as_hash} gives it.
      # @return [GameState]
      # @raise [Error] if the state in it is wrong.
      # @example
      #   Scoreboard::NFL::GameState.from_h(JSON.parse(line))
      def self.from_h(data)
        raise Error, "game state must be an object" unless data.is_a?(Hash)

        new(coded(data.fetch("phase"), PHASES, "phase"), data["period"], data["clock"],
          data["start_time"] && Time.parse(data["start_time"]),
          team_from(data.fetch("home_team")), team_from(data.fetch("away_team")),
          data["possession"] && coded(data["possession"], SIDES, "possession"),
          data["down"], data["distance"], data["yards_to_endzone"], data["red_zone"],
          data.fetch("events", []).map { |event| Event.new(*event.values_at(*Event.members.map(&:to_s))) },
          data["settled"])
      rescue KeyError => e
        raise Error, "game state is missing #{e.key.inspect}"
      rescue ArgumentError, TypeError => e
        raise Error, "game state is wrong: #{e.message}"
      end

      def self.coded(value, allowed, field)
        symbol = value.to_s.to_sym
        return symbol if allowed.include?(symbol)

        raise Error, "#{field} must be one of #{allowed.join(", ")}, got #{value.inspect}"
      end

      def self.team_from(data)
        Team.new(data.fetch("tri_code"), data["score"], data["timeouts"])
      end

      private_class_method :coded, :team_from

      # @return [Sport] the NFL.
      # @example
      #   state.sport.key # => :nfl
      def sport
        NFL::SPORT
      end

      # @return [Array<Event>] what the ticker scrolls: the game's scores and turnovers.
      # @example
      #   state.ticker_items.map(&:kind)
      def ticker_items
        events
      end

      # @param changes [Hash] the fields to change.
      # @return [GameState] a copy with them changed.
      # @example
      #   state.with(clock: "0:30")
      def with(**changes)
        self.class.new(*to_h.merge(changes).values_at(*members))
      end

      # @return [Boolean] true when the game has started and isn't over.
      # @example
      #   state.live?
      def live?
        LIVE_PHASES.include?(phase)
      end

      # @return [Boolean] true when the game is over.
      # @example
      #   state.final?
      def final?
        phase == :final
      end

      # @return [Hash] the state with string keys, which {.from_h} reads back.
      # @example
      #   Scoreboard::NFL::GameState.from_h(state.as_hash) == state # => true
      def as_hash
        to_h.transform_keys(&:to_s).merge(
          "phase" => phase.to_s,
          "start_time" => start_time&.utc&.iso8601,
          "possession" => possession&.to_s,
          "home_team" => home_team.to_h.transform_keys(&:to_s),
          "away_team" => away_team.to_h.transform_keys(&:to_s),
          "events" => events.map { |event| event.to_h.transform_keys(&:to_s) }
        )
      end
    end
  end
end
