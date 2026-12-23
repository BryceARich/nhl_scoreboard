# frozen_string_literal: true

require_relative "game_state"

module Scoreboard
  module NHL
    # Turns the day's live games from `sports_ingest` into {GameState}s the display can draw. The
    # scores (`SportsIngest::NHL::GameScore`) have no goals, and the ticker needs them, so each live or
    # final game also gets its goals (read through the gem) with the scorer's name, and its team stats.
    # The power play or empty net under way comes with the score too.
    # Goals and stats are read only for games that have started, and each scorer's name is looked up
    # once. A failed stats read doesn't fail the whole read: it is logged, and the game keeps the last
    # stats read for it (ADR 0060). A final game's stats are read once, since a slow read holds up the
    # newer scores. Shots on goal come with the score.
    #
    # The reads are passed in, so this class calls no endpoint itself. `bin/scoreboard` and
    # `bin/fake_panels --live` pass `SportsIngest::NHL.goals`, `.player` and `.team_stats`.
    #
    # @example
    #   live = Scoreboard::NHL::LiveGames.new(goals: ->(id) { SportsIngest::NHL.goals(id) },
    #     player: ->(id) { SportsIngest::NHL.player(id) })
    #   live.call(SportsIngest::NHL.scores(date: "2026-11-27")) # => [GameState, ...]
    class LiveGames
      # @return [#call] reads a game's goals by its NHL ID, in the gem's goal shape.
      attr_reader :goals

      # @return [#call] reads a player by NHL ID, with +full_name+.
      attr_reader :player

      # @return [#call] reads a game's team stats by its NHL ID.
      attr_reader :team_stats

      # @param goals [#call] given a game ID, returns its goals (see +SportsIngest::NHL.goals+).
      # @param player [#call] given a player ID, returns the player with +full_name+ (see +SportsIngest::NHL.player+).
      # @param team_stats [#call] given a game ID, returns both sides' stats (see +SportsIngest::NHL.team_stats+),
      #   or nil for none.
      # @param logger [IO, #puts] where a failed stats read is reported.
      # @example
      #   Scoreboard::NHL::LiveGames.new(goals: ->(_id) { [] }, player: ->(_id) { nil })
      def initialize(goals:, player:, team_stats: ->(_id) {}, logger: $stderr)
        @goals = goals
        @player = player
        @team_stats = team_stats
        @logger = logger
        @names = {}
        @last_stats = {}
        @settled = Set.new
      end

      # The games as states, in the order given, with each team's stats. Games that haven't started get no goal or stats read.
      #
      # @param scores [Array<#id, #home_team, #away_team, #home_shots, #away_shots, #situation, #phase, #live?, #final?>]
      #   the day's games.
      # @return [Array<GameState>] one state per game.
      # @raise [StandardError] whatever the goal or player read raises when it fails.
      # @example
      #   live.call(scores).map(&:phase)
      def call(scores)
        scores.map { |score| state_for(score) }
      end

      private

      # @param score [#id, #home_team, #away_team, #home_shots, #away_shots, #situation, #phase, #live?, #final?]
      #   one game.
      # @return [GameState] the game as the display draws it, with its goals.
      def state_for(score)
        started = score.live? || score.final?
        stats = started ? stats_for(score) : nil
        home = team_for(score.home_team, score.home_shots, stats&.home)
        away = team_for(score.away_team, score.away_shots, stats&.away)
        GameState.new(
          phase: score.phase, period: score.period, period_type: score.period_type, clock: score.clock,
          home_team: home, away_team: away,
          goals: started ? goals_for(score, home, away) : [],
          situation: situation_for(score.situation)
        )
      end

      # @param situation [#away_skaters, #home_skaters, #away_goalie_in, #home_goalie_in, nil] the
      #   score's situation; nil at five-on-five.
      # @return [GameState::Situation, nil] it as the display draws it.
      def situation_for(situation)
        return nil unless situation

        GameState::Situation.new(**GameState::Situation.members.to_h { |member| [member, situation.public_send(member)] })
      end

      # @param team [#tri_code, #score] one side of the score.
      # @param shots [Integer, nil] its shots on goal, from the score.
      # @param stats [#hits, nil] its side of the team stats, or nil with none.
      # @return [GameState::Team]
      def team_for(team, shots, stats)
        taken = stats&.faceoffs_taken
        GameState::Team.new(
          tri_code: team.tri_code, score: team.score, shots: shots,
          hits: stats&.hits, blocked_shots: stats&.blocked_shots,
          faceoff_pct: taken&.positive? ? stats.faceoff_pct : nil,
          giveaways: stats&.giveaways, takeaways: stats&.takeaways,
          penalty_minutes: stats&.penalty_minutes, power_play: stats&.power_play&.to_s
        )
      end

      # @param score [#id] a game that has started.
      # @return [#home, #away, nil] its team stats, the last ones read if this read fails, or nil. Once
      #   a final game's stats have been read, they aren't read again.
      def stats_for(score)
        return @last_stats[score.id] if @settled.include?(score.id)

        @last_stats[score.id] = team_stats.call(score.id)
        @settled << score.id if score.final?
        @last_stats[score.id]
      rescue => e
        @logger.puts "scoreboard: team stats read for game #{score.id} failed (#{e.class}: #{e.message}); keeping the last ones"
        @last_stats[score.id]
      end

      # @param score [#id] the game.
      # @param home [GameState::Team] the home side, for the goals' team codes.
      # @param away [GameState::Team] the away side.
      # @return [Array<GameState::Goal>] the game's goals, in the NHL's order.
      def goals_for(score, home, away)
        goals.call(score.id).map do |goal|
          team = (goal.side == :home) ? home : away
          GameState::Goal.new(tri_code: team.tri_code, period: goal.period, clock: goal.time_remaining, scorer: scorer_name(goal.scorer_id),
            feed_id: "#{goal.game_id}-#{goal.event_id}")
        end
      end

      # @param id [Integer] a player's NHL ID.
      # @return [String] the player's full name, looked up once per ID; the ID as text if the player has no name.
      def scorer_name(id)
        @names[id] ||= begin
          name = player.call(id).full_name.to_s.strip
          name.empty? ? id.to_s : name
        end
      end
    end
  end
end
