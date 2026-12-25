# frozen_string_literal: true

require_relative "../game_events"

module Scoreboard
  module NHL
    # Hockey's animation events in one game (C1-40, ADR 0085): `goal` (the scoring team), `win` (the
    # winner), `power_play` (the team with the advantage) and `penalty_kill` (the team that killed a
    # penalty without being scored on). {GameEvents} keeps one of these for each game, and has the rules
    # every sport shares.
    #
    # - **Goal:** a team has more goals in the list than before; its latest one is the event. A team that
    #   scored twice while the game was away gets one. A changed scorer or clock, or a goal that drops out
    #   of the feed and comes back, isn't a new one, nor is one with a feed id credited to the other team; a goal after an overturned one is. Shootout goals
    #   aren't in the list.
    # - **Power play:** a side's advantage in skaters is bigger than before, not counting the extra
    #   attacker for a pulled goalie, so a delayed penalty or a late empty net isn't one. Going from
    #   five-on-four to five-on-three is one again.
    # - **Penalty kill** (the "1-up"): a side that was short got a skater back, and the other team
    #   didn't score meanwhile. Five-on-three to five-on-four is one. A goal on the power play isn't, even
    #   though it ends a penalty; nor is a penalty that evens the sides up, or the end of the game.
    # - **Win:** a game turns final. The higher score wins.
    #
    # Intermissions and shootouts leave a power play as it was, since the penalty carries over.
    #
    # @example
    #   rules = Scoreboard::NHL::EventRules.new
    #   rules.changes(state_at_0_0)
    #   rules.changes(state_at_1_0).map(&:name) # => ["goal"]
    class EventRules
      # @return [Array<String>] the events, in the order the animation player goes through them.
      EVENTS = %w[goal win power_play penalty_kill].freeze

      # The skaters on the ice and the scores when they were last seen, each a hash by side, and the
      # scores when the sides last went from level to uneven.
      Power = Struct.new(:skaters, :scores, :since)

      # The phases in which the skaters on the ice say whether there's a power play.
      ON_ICE_PHASES = %i[regulation overtime].freeze

      # What {#ids} calls the end of the game.
      FINAL_ID = :final

      # @example
      #   Scoreboard::NHL::EventRules.new
      def initialize
        @goal_counts = {}
        @power = nil
      end

      # What happened since the last call, in the order to play it. The first call compares with an empty
      # game, so its changes mean nothing; {GameEvents} drops them.
      #
      # @param game [GameState] the game now.
      # @return [Array<GameEvents::Change>]
      # @example
      #   rules.changes(state)
      def changes(game)
        goals(game) + power_play(game) + win(game)
      end

      # Everything in this read that happens only once: each goal, and the end of the game.
      #
      # @param game [GameState] the game now.
      # @return [Array<Object>] the ids {#changes} gives the same things.
      # @example
      #   rules.ids(state) # => [["COL", 1, "09:00"]]
      def ids(game)
        game.goals.map { |goal| goal_id(goal) } + (game.final? ? [FINAL_ID] : [])
      end

      private

      # @return [Array<GameEvents::Change>] a goal for each team that scored, earliest goal first.
      def goals(game)
        scored = game.goals.group_by(&:tri_code).filter_map do |tri_code, goals|
          goals.last if goals.size > @goal_counts.fetch(tri_code, 0)
        end
        @goal_counts = game.goals.map(&:tri_code).tally
        scored.sort_by { |goal| [goal.period, -seconds(goal.clock)] }
          .map { |goal| GameEvents::Change.new(goal.tri_code, "goal", goal_id(goal), true) }
      end

      # @return [String, Array] what tells one goal from another: {GameState::Goal#id}, which a goal
      #   credited to the other team keeps, so it doesn't play again.
      def goal_id(goal)
        goal.id
      end

      # @return [Integer] the seconds on an `MM:SS` clock.
      def seconds(clock)
        clock.to_s.split(":").reduce(0) { |total, part| total * 60 + part.to_i }
      end

      # @return [Array<GameEvents::Change>] the power play and penalty kill that this read, against the
      #   last one, starts or ends.
      def power_play(game)
        if game.final?
          @power = nil
          return []
        end
        return [] unless ON_ICE_PHASES.include?(game.phase)

        skaters = skaters_on(game.situation)
        scores = {home: score_of(game, :home), away: score_of(game, :away)}
        before = @power || Power.new(skaters, scores, scores)
        level = skaters[:home] == skaters[:away]
        now = Power.new(skaters, scores, (level || before.skaters[:home] == before.skaters[:away]) ? scores : before.since)
        @power = now
        %i[home away].filter_map do |side|
          name = power_play_name(side, before, now)
          GameEvents::Change.new(team(game, side).tri_code, name, nil) if name
        end
      end

      # @param side [Symbol] +:home+ or +:away+.
      # @return [String, nil] "power_play" when the side's lead in skaters grew; "penalty_kill" when it
      #   was short, got a skater back, and the other team didn't score; else nil.
      def power_play_name(side, before, now)
        foe = other(side)
        lead_before = before.skaters[side] - before.skaters[foe]
        lead_now = now.skaters[side] - now.skaters[foe]
        return "power_play" if lead_now > 0 && lead_now > lead_before

        killed = lead_before < 0 && lead_now > lead_before && now.skaters[side] > before.skaters[side]
        "penalty_kill" if killed && now.scores[foe] <= before.since[foe]
      end

      # @param situation [GameState::Situation, nil] nil at five-on-five.
      # @return [Hash{Symbol => Integer}] each side's skaters, less the extra attacker for a pulled goalie.
      def skaters_on(situation)
        return {home: 5, away: 5} unless situation

        {home: situation.home_skaters - (situation.home_goalie_in ? 0 : 1),
         away: situation.away_skaters - (situation.away_goalie_in ? 0 : 1)}
      end

      def other(side)
        (side == :home) ? :away : :home
      end

      def team(game, side)
        (side == :home) ? game.home_team : game.away_team
      end

      def score_of(game, side)
        team(game, side).score.to_i
      end

      # @return [Array<GameEvents::Change>] the winner's, while the game reads as final; none for a tie.
      def win(game)
        home, away = score_of(game, :home), score_of(game, :away)
        return [] if !game.final? || home == away

        [GameEvents::Change.new(team(game, (home > away) ? :home : :away).tri_code, "win", FINAL_ID)]
      end
    end
  end
end
