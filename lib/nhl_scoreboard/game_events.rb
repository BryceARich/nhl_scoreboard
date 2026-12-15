# frozen_string_literal: true

module NhlScoreboard
  # Finds the events that get a team animation (C1-40, ADR 0085) by comparing each read of the games
  # with the one before: `goal` (the scoring team), `win` (the winner), `power_play` (the team with
  # the advantage) and `penalty_kill` (the team that killed a penalty without being scored on).
  #
  # A game's first read on a board is history: it sets what to compare with and gives no events, so
  # nothing replays after a restart mid-game. A repeated read changes nothing, so it gives none either.
  #
  # What a read is compared with is the last one that had the game on a board, so a game that was
  # off the boards for a while gets its events, all at once, the first time it is back: what changed
  # while it was away, counted as one change. Going back to the boards with nothing changed gives none.
  #
  # With a favorite team, nothing plays for the team playing against it.
  #
  # - **Goal:** a team has more goals in the list than before, and its latest one has a period and
  #   clock not seen yet. A team that scored twice while the game was away gets one. A changed scorer or clock, or a goal that drops out of the feed and comes
  #   back, isn't a new one; a goal after an overturned one is. Shootout goals aren't in the list.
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
  #   events = NhlScoreboard::GameEvents.new
  #   events.call([state_at_0_0])  # => []
  #   events.call([state_at_1_0]).map(&:name) # => ["goal"]
  class GameEvents
    # One event: +game+ is the game's identity (its home and away tri-codes), +tri_code+ the team
    # whose animation it is, and +name+ one of {AnimationLibrary::EVENTS}.
    Event = Struct.new(:game, :tri_code, :name)

    # What was last seen of a game. +power+ is nil until the game's skaters have been seen.
    Seen = Struct.new(:goal_counts, :goal_times, :final, :power)

    # The skaters on the ice and the scores when they were last seen, each a hash by side, and the
    # scores when the sides last went from level to uneven.
    Power = Struct.new(:skaters, :scores, :since)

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

    # @param favorite [String, nil] the favorite team's tri-code. In its games nothing plays for the
    #   other team; nil plays for both teams everywhere.
    # @example
    #   NhlScoreboard::GameEvents.new(favorite: "COL")
    def initialize(favorite: nil)
      @favorite = favorite&.upcase
      @seen = {}
    end

    # The events since the last call, game by game, each game's in the order to play them. Only the
    # games on a board are compared; the others wait, and their changes come with the first call
    # that has them on a board.
    #
    # @param games [Array<GameState>] every game of the read, on a board or not.
    # @param on_boards [Array<Array<String>>] the {.key} of each game that is on a board; all by default.
    # @return [Array<Event>]
    # @example
    #   events.call(games, on_boards: [["COL", "DAL"]])
    def call(games, on_boards: nil)
      keys = games.map { |game| self.class.key(game) }
      on_boards ||= keys
      events = games.flat_map do |game|
        key = self.class.key(game)
        next [] unless on_boards.include?(key)

        before = @seen[key]
        @seen[key] ||= Seen.new({}, Set.new, game.final?, nil)
        found = events_for(key, game, @seen[key])
        before ? found.select { |event| wanted?(game, event) } : []
      end
      @seen.select! { |key, _| keys.include?(key) }
      events
    end

    private

    # @return [Boolean] false for the team playing against the favorite.
    def wanted?(game, event)
      return true unless @favorite

      tri_codes = [game.home_team.tri_code, game.away_team.tri_code].map(&:upcase)
      !tri_codes.include?(@favorite) || event.tri_code.upcase == @favorite
    end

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

    # @return [Array<Event>] the power play and penalty kill that this read, against the last one that
    #   had the game on a board, starts or ends.
    def power_play_events(key, game, seen)
      if game.final?
        seen.power = nil
        return []
      end
      return [] unless ON_ICE_PHASES.include?(game.phase)

      skaters = skaters_on(game.situation)
      scores = {home: score_of(game, :home), away: score_of(game, :away)}
      before = seen.power || Power.new(skaters, scores, scores)
      level = skaters[:home] == skaters[:away]
      now = Power.new(skaters, scores, (level || before.skaters[:home] == before.skaters[:away]) ? scores : before.since)
      seen.power = now
      %i[home away].flat_map do |side|
        name = power_play_name(side, before, now)
        name ? [Event.new(key, team(game, side).tri_code, name)] : []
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
