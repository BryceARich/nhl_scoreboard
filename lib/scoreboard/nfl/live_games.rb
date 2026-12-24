# frozen_string_literal: true

require_relative "event"
require_relative "game_state"

module Scoreboard
  module NFL
    # Turns the games from `sports_ingest` into {GameState}s with their scores and turnovers (C1-81,
    # ADR 0164). The scores don't say what happened, so a game's plays are read too, but only when
    # there may be something new in them: the score or possession changed, a new set of downs started
    # (a muffed punt can leave possession where it was), the game ended, or {REFRESH_SECONDS} passed.
    # Each of those reads the plays {READS} times, on successive polls, since a play can show after the
    # score does, and reads go on while the plays' score is behind the game's.
    #
    # Plays already made when a game is first seen under way are history and are never reported, so a
    # restart mid-game replays nothing. A failed read is logged and retried on the next poll; the score
    # shows meanwhile, with the events read before.
    #
    # The read is passed in, so this class calls no endpoint. Call it from one thread.
    #
    # @example
    #   live = Scoreboard::NFL::LiveGames.new(plays: ->(id) { SportsIngest::NFL.plays(id) })
    #   live.call(SportsIngest::NFL.scores) # => [GameState, ...]
    class LiveGames
      # Reads of the plays that follow a change.
      READS = 3

      # The most reads one change gets, so a feed that keeps failing or stays behind is left alone.
      MAX_READS = 30

      # Seconds after which a live game's plays are read with nothing changed.
      REFRESH_SECONDS = 60

      # What is kept of one game. +history+ is nil until the first read of a game found under way.
      Tracked = Struct.new(:teams, :signature, :down, :history, :events, :due, :left, :read_at)

      # @param plays [#call] given a game's ID, returns its plays (see +SportsIngest::NFL.plays+).
      # @param clock [#call] returns the current time in seconds, monotonic.
      # @param logger [IO, #puts] where a failed read is reported.
      # @example
      #   Scoreboard::NFL::LiveGames.new(plays: ->(_id) { [] })
      def initialize(plays:, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) }, logger: $stderr)
        @plays = plays
        @clock = clock
        @logger = logger
        @games = {}
      end

      # @param scores [Array<SportsIngest::NFL::GameScore>] the games to follow.
      # @return [Array<GameState>] one state per game, in the order given.
      # @example
      #   live.call(scores).flat_map(&:events)
      def call(scores)
        scores.map { |score| GameState.from_score(score).with(events: events_for(score)) }
      end

      # @param game [GameState] one of the states {#call} returned.
      # @return [Boolean] true while its plays still have reads to come, so it is worth polling.
      # @example
      #   live.pending?(state)
      def pending?(game)
        teams = [game.home_team.tri_code, game.away_team.tri_code]
        @games.each_value.any? { |tracked| tracked.teams == teams && tracked.due.positive? && tracked.left.positive? }
      end

      private

      def events_for(score)
        tracked = @games[score.id] ||= track(score)
        return tracked.events unless score.live? || score.final?

        notice(score, tracked)
        read(score, tracked) if tracked.due.positive? && tracked.left.positive?
        tracked.events
      end

      # A game not yet under way has no history; one found over has nothing left to report.
      def track(score)
        tracked = Tracked.new([score.home_team.tri_code, score.away_team.tri_code], nil, nil, nil, [], 0, 0, nil)
        tracked.history = Set.new unless score.live? || score.final?
        tracked.signature = signature(score, nil) if score.final?
        tracked
      end

      def signature(score, before)
        [score.home_team.score, score.away_team.score, score.possession || before&.[](2), score.final?]
      end

      # Sets reads due when something may have happened since the last call.
      def notice(score, tracked)
        now = signature(score, tracked.signature)
        new_downs = score.down == 1 && !tracked.down.nil? && tracked.down != 1
        tracked.down = score.down if score.down
        if now != tracked.signature || new_downs
          tracked.due = READS
          tracked.left = MAX_READS
        elsif tracked.due.zero? && score.live? && tracked.read_at && @clock.call - tracked.read_at >= REFRESH_SECONDS
          tracked.due = 1
          tracked.left = MAX_READS
        end
        tracked.signature = now
      end

      def read(score, tracked)
        tracked.left -= 1
        plays = @plays.call(score.id)
        tracked.read_at = @clock.call
        tracked.history ||= plays.to_set(&:id)
        tracked.events = events_in(plays.reject { |play| tracked.history.include?(play.id) }, score)
        tracked.due -= 1
        tracked.due = 1 if tracked.due.zero? && behind?(plays.last, score)
      rescue => e
        @logger.puts "scoreboard: plays read for game #{score.id} failed (#{e.class}: #{e.message}); will retry"
      end

      def behind?(last, score)
        last&.home_score.to_i < score.home_team.score.to_i || last&.away_score.to_i < score.away_team.score.to_i
      end

      def events_in(plays, score)
        codes = [score.home_team, score.away_team].to_h { |team| [team.id, team.tri_code] }
        plays.flat_map do |play|
          clock = play.seconds_remaining && format("%d:%02d", *play.seconds_remaining.divmod(60))
          play.marks.filter_map do |mark|
            code = codes[mark.team_id]
            Event.new("#{play.id}-#{mark.kind}", code, mark.kind.to_s, mark.player, play.quarter, clock) if code
          end
        end
      end
    end
  end
end
