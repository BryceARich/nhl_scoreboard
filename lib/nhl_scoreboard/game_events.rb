# frozen_string_literal: true

module NhlScoreboard
  # Finds the events that get a team animation (C1-40, ADR 0085) by comparing each read of the games
  # with the one before: `goal` (the scoring team), `win` (the winner), `power_play` (the team with
  # the advantage) and `penalty_kill` (the team that killed a penalty without being scored on).
  #
  # A game's first read is history: it sets what to compare with and gives no events, so nothing
  # replays after a restart mid-game. A repeated read changes nothing, so it gives none either.
  #
  # - **Goal:** a team has more goals in the list than before, and its latest one has a period and
  #   clock not seen yet. A changed scorer or clock, or a goal that drops out of the feed and comes
  #   back, isn't a new one; a goal after an overturned one is. Shootout goals aren't in the list.
  # - **Power play:** one side has more skaters than the other, not counting the extra attacker for a
  #   pulled goalie, so a delayed penalty or a late empty net isn't one.
  # - **Penalty kill:** the advantage ends because the short side got a skater back, and the other
  #   team didn't score during it. A penalty that evens the sides up, or the end of the game, is no
  #   kill.
  # - **Win:** a game turns final. The higher score wins.
  #
  # Intermissions and shootouts leave a power play as it was, since the penalty carries over.
  #
  # @example
  #   events = NhlScoreboard::GameEvents.new
  #   events.call([state_at_0_0])  # => []
  #   events.call([state_at_1_0]).map(&:name) # => ["goal"]
  class GameEvents
    # One event: +game+ is the game's identity (its home and away tri-codes), +tri_code+ the team
    # whose animation it is, and +name+ one of {AnimationLibrary::EVENTS}.
    Event = Struct.new(:game, :tri_code, :name)

    # What was last seen of a game. +advantage+ is nil with no power play.
    Seen = Struct.new(:goal_counts, :goal_times, :final, :advantage)

    # A power play under way: the side with the advantage, its score when first seen, and the
    # skaters the other side has.
    Advantage = Struct.new(:side, :score, :short_skaters)

    # The phases in which the skaters on the ice say whether there's a power play.
    ON_ICE_PHASES = %i[regulation overtime].freeze

    # A game's identity across reads.
    #
    # @param game [#home_team, #away_team] a game.
    # @return [Array<String>] the home and away tri-codes.
    # @example
    #   NhlScoreboard::GameEvents.key(state) # => ["COL", "DAL"]
    def self.key(game)
      [game.home_team.tri_code, game.away_team.tri_code]
    end

    # @example
    #   NhlScoreboard::GameEvents.new
    def initialize
      @seen = {}
    end

    # The events since the last call, game by game, each game's in the order to play them.
    #
    # @param games [Array<GameState>] every game of the read, on a board or not.
    # @return [Array<Event>]
    # @example
    #   events.call(games)
    def call(games)
      seen = {}
      events = games.flat_map do |game|
        key = self.class.key(game)
        before = @seen[key]
        seen[key] = before || Seen.new({}, Set.new, game.final?, nil)
        found = events_for(key, game, seen[key])
        before ? found : []
      end
      @seen = seen
      events
    end

    private

    # Updates what was seen of one game and returns what changed.
    #
    # @return [Array<Event>]
    def events_for(key, game, seen)
      goals = goal_events(key, game, seen)
      special = power_play_events(key, game, seen)
      goals + special + win_events(key, game, seen)
    end

    # @return [Array<Event>] a goal for each team that scored, earliest goal first.
    def goal_events(key, game, seen)
      scored = game.goals.group_by(&:tri_code).filter_map do |tri_code, goals|
        latest = goals.last
        new_goal = goals.size > seen.goal_counts.fetch(tri_code, 0) && !seen.goal_times.include?(time_of(latest))
        [latest, Event.new(key, tri_code, "goal")] if new_goal
      end
      seen.goal_counts = game.goals.map(&:tri_code).tally
      seen.goal_times.merge(game.goals.map { |goal| time_of(goal) })
      scored.sort_by { |goal, _| [goal.period, -seconds(goal.clock)] }.map(&:last)
    end

    # @return [Array] what tells one goal from another: the team, period and clock.
    def time_of(goal)
      [goal.tri_code, goal.period, goal.clock]
    end

    # @return [Integer] the seconds on an `MM:SS` clock.
    def seconds(clock)
      clock.to_s.split(":").reduce(0) { |total, part| total * 60 + part.to_i }
    end

    # @return [Array<Event>] the penalty kill and power play that this read starts or ends.
    def power_play_events(key, game, seen)
      if game.final?
        seen.advantage = nil
        return []
      end
      return [] unless ON_ICE_PHASES.include?(game.phase)

      skaters = skaters_on(game.situation)
      side = advantaged_side(skaters)
      events = []
      before = seen.advantage
      if before && before.side != side
        short = other(before.side)
        killed = skaters.fetch(short) > before.short_skaters && score_of(game, before.side) <= before.score
        events << Event.new(key, team(game, short).tri_code, "penalty_kill") if killed
        before = nil
      end
      if side
        events << Event.new(key, team(game, side).tri_code, "power_play") unless before
        seen.advantage = Advantage.new(side, before ? before.score : score_of(game, side), skaters.fetch(other(side)))
      else
        seen.advantage = nil
      end
      events
    end

    # @param situation [GameState::Situation, nil] nil at five-on-five.
    # @return [Hash{Symbol => Integer}] each side's skaters, less the extra attacker for a pulled goalie.
    def skaters_on(situation)
      return {home: 5, away: 5} unless situation

      {home: situation.home_skaters - (situation.home_goalie_in ? 0 : 1),
       away: situation.away_skaters - (situation.away_goalie_in ? 0 : 1)}
    end

    # @return [Symbol, nil] the side with more skaters.
    def advantaged_side(skaters)
      return nil if skaters[:home] == skaters[:away]

      (skaters[:home] > skaters[:away]) ? :home : :away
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

    # @return [Array<Event>] the winner's, the first time the game reads as final.
    def win_events(key, game, seen)
      return [] if seen.final || !game.final?

      seen.final = true
      home, away = score_of(game, :home), score_of(game, :away)
      return [] if home == away

      [Event.new(key, team(game, (home > away) ? :home : :away).tri_code, "win")]
    end
  end
end
