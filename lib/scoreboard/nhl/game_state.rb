# frozen_string_literal: true

require "json"

require_relative "../error"

module Scoreboard
  module NHL
    # One game's state as the scoreboard shows it: the period, the clock, both teams with their
    # scores and team stats, the goals so far, and who is on the ice when it isn't five-on-five. It has the same readers the layout uses on a
    # `SportsIngest::NHL::GameScore` (ADR 0005), so the live game and a hand-written one draw the
    # same way.
    #
    # Build one from a JSON file with {.load}, or from a Hash with {.from_h}. Change one with {#with}.
    #
    # @example
    #   state = Scoreboard::NHL::GameState.load("assets/demo_game.json")
    #   state.with(clock: "05:00").clock # => "05:00"
    class GameState < Struct.new(:phase, :period, :period_type, :clock, :home_team, :away_team, :goals, :situation)
      # @return [Array<Symbol>] the phases the layout knows, as {GameScore#phase} gives them.
      PHASES = %i[pre regulation overtime shootout intermission final].freeze

      # @return [Array<Symbol>] the period types a period can have.
      PERIOD_TYPES = %i[regulation overtime shootout].freeze

      # One team's side of the score.
      #
      # @!attribute [rw] tri_code
      #   @return [String] the NHL's three-letter code, such as "COL"; {TeamLogos} maps it to a logo.
      # @!attribute [rw] score
      #   @return [Integer, nil] the team's goals, or nil before the game starts.
      # @!attribute [rw] shots
      #   @return [Integer, nil] the team's shots on goal, or nil when unknown (before the game starts,
      #     or in a recording made without them).
      # @!attribute [rw] hits
      #   @return [Integer, nil] hits, or nil when unknown, as for every stat below.
      # @!attribute [rw] blocked_shots
      #   @return [Integer, nil] shots the team blocked.
      # @!attribute [rw] faceoff_pct
      #   @return [Float, nil] the share of faceoffs won, from 0.0 to 1.0; nil before the first faceoff.
      # @!attribute [rw] giveaways
      #   @return [Integer, nil]
      # @!attribute [rw] takeaways
      #   @return [Integer, nil]
      # @!attribute [rw] penalty_minutes
      #   @return [Integer, nil]
      # @!attribute [rw] power_play
      #   @return [String, nil] power-play goals and opportunities, as "1/3".
      Team = Struct.new(:tri_code, :score, :shots, :hits, :blocked_shots, :faceoff_pct, :giveaways, :takeaways,
        :penalty_minutes, :power_play)

      # @return [Array<Symbol>] a team's stats, the fields a recording may lack.
      TEAM_STATS = (Team.members - %i[tri_code score]).freeze

      # One goal, for the goal ticker (C1-05).
      #
      # @!attribute [rw] tri_code
      #   @return [String] the scoring team's code.
      # @!attribute [rw] period
      #   @return [Integer] the period the goal was scored in.
      # @!attribute [rw] clock
      #   @return [String] the time left in the period, as `MM:SS`.
      # @!attribute [rw] scorer
      #   @return [String] who scored, as the ticker will show it.
      # @!attribute [rw] feed_id
      #   @return [String, nil] the NHL's name for this goal, its game's ID and the play's, or nil in a
      #     recording or a made-up state without one.
      Goal = Struct.new(:tri_code, :period, :clock, :scorer, :feed_id) do
        # What tells this goal from another, and stays the same when the NHL corrects it, so the ticker
        # can say it is a correction (C1-93). Without a {#feed_id} it is the team, period and clock, so
        # only a changed scorer reads as one.
        #
        # @return [String, Array]
        # @example
        #   goal.id # => "2026020378-151"
        def id
          feed_id || [tri_code, period, clock]
        end

        # @return [Sport] the scoring team's sport.
        # @example
        #   goal.sport.color(goal.tri_code)
        def sport
          NHL::SPORT
        end

        # @return [Boolean] true: a goal gets the goal sound as it starts on the ticker (C1-30).
        # @example
        #   goal.sound? # => true
        def sound?
          true
        end
      end

      # Who is on the ice while a game isn't at five-on-five with both goalies in: a power play,
      # short-handed play or an empty net (C1-27). It has the same readers as the gem's
      # `SportsIngest::NHL::Situation` for these.
      #
      # @!attribute [rw] away_skaters
      #   @return [Integer] away skaters on the ice, goalie not counted.
      # @!attribute [rw] home_skaters
      #   @return [Integer] home skaters on the ice, goalie not counted.
      # @!attribute [rw] away_goalie_in
      #   @return [Boolean] whether the away goalie is in net.
      # @!attribute [rw] home_goalie_in
      #   @return [Boolean] whether the home goalie is in net.
      Situation = Struct.new(:away_skaters, :home_skaters, :away_goalie_in, :home_goalie_in) do
        # Reads the NHL's four-digit `situationCode`: away goalie, away skaters, home skaters, home
        # goalie.
        #
        # @param code [String] such as "1451", a home power play.
        # @return [GameState::Situation, nil] nil at five-on-five with both goalies in.
        # @raise [Error] if the code isn't four digits with 0 or 1 for each goalie.
        # @example
        #   Scoreboard::NHL::GameState::Situation.from_code("1451").home_skaters # => 5
        def self.from_code(code)
          unless code.is_a?(String) && code.match?(/\A[01]\d\d[01]\z/)
            raise Error, "situationCode must be four digits such as \"1451\", got #{code.inspect}"
          end

          away_goalie, away_skaters, home_skaters, home_goalie = code.chars.map(&:to_i)
          situation = new(away_skaters: away_skaters, home_skaters: home_skaters,
            away_goalie_in: away_goalie == 1, home_goalie_in: home_goalie == 1)
          situation.full_strength? ? nil : situation
        end

        # @return [Boolean] whether it is plain five-on-five with both goalies in.
        # @example
        #   situation.full_strength? # => false during a power play
        def full_strength?
          away_skaters == 5 && home_skaters == 5 && away_goalie_in && home_goalie_in
        end
      end

      # Reads a state from a Hash with string keys, as JSON gives it. Missing sections are an error;
      # missing `goals` is an empty list, and a
      # missing or null `situation` is five-on-five, as in older recordings.
      #
      # @param data [Hash] the state, with keys `phase`, `period`, `period_type`, `clock`,
      #   `home_team`, `away_team`, and optionally `goals` and `situation`.
      # @return [GameState]
      # @raise [Error] if a key is missing, or a phase or period type isn't one the layout knows.
      # @example
      #   Scoreboard::NHL::GameState.from_h("phase" => "pre", "home_team" => {"tri_code" => "COL"}, ...)
      def self.from_h(data)
        raise Error, "game state must be an object" unless data.is_a?(Hash)

        new(
          phase: coded(data.fetch("phase"), PHASES, "phase"),
          period: data["period"],
          period_type: data["period_type"] && coded(data["period_type"], PERIOD_TYPES, "period_type"),
          clock: data["clock"],
          home_team: team_from(data.fetch("home_team")),
          away_team: team_from(data.fetch("away_team")),
          goals: (data["goals"] || []).map { |goal| goal_from(goal) },
          situation: data["situation"] && situation_from(data["situation"])
        )
      rescue KeyError => e
        raise Error, "game state is missing #{e.key.inspect}"
      end

      # Reads a state from a JSON file.
      #
      # @param path [String] the file to read.
      # @return [GameState]
      # @raise [Error] if the file isn't valid JSON, or the state in it is wrong (see {.from_h}).
      # @example
      #   Scoreboard::NHL::GameState.load("assets/demo_game.json").phase # => :regulation
      def self.load(path)
        from_h(JSON.parse(File.read(path)))
      rescue JSON::ParserError => e
        raise Error, "#{path} is not valid JSON: #{e.message}"
      end

      # @return [Array<GameState::Goal>] what the ticker scrolls for this game: its goals.
      # @example
      #   state.ticker_items.last
      def ticker_items
        goals
      end

      # @return [Sport] the game's sport, which its team codes belong to.
      # @example
      #   state.sport.key # => :nhl
      def sport
        NHL::SPORT
      end

      # A copy of this state with some fields changed. The original is unchanged.
      #
      # @param changes [Hash] the fields to change, by name, such as `clock:`.
      # @return [GameState]
      # @example
      #   state.with(period: 2, clock: "20:00")
      def with(**changes)
        self.class.new(**to_h.merge(changes))
      end

      # Whether the game is under way: a period is being played, or the game is between periods. The
      # game picker reads this, as it reads `SportsIngest::NHL::GameScore#live?`.
      #
      # @return [Boolean]
      # @example
      #   state.live? # => true during the first period
      def live?
        %i[regulation overtime shootout intermission].include?(phase)
      end

      # @return [Boolean] whether the game is over, so the main loop can take it off the boards after its dwell
      # @example
      #   state.final? # => false during the first period
      def final?
        phase == :final
      end

      # The state as a Hash with string keys, in the shape {.from_h} reads. Writing it to JSON and
      # reading it back gives an equal state.
      #
      # @return [Hash{String => Object}] the state, ready for `JSON.generate`.
      # @example
      #   Scoreboard::NHL::GameState.from_h(state.as_hash) == state # => true
      def as_hash
        {
          "phase" => phase.to_s,
          "period" => period,
          "period_type" => period_type&.to_s,
          "clock" => clock,
          "home_team" => team_hash(home_team),
          "away_team" => team_hash(away_team),
          "goals" => goals.map { |goal| goal_hash(goal) },
          "situation" => situation&.to_h&.transform_keys(&:to_s)
        }
      end

      # @api private
      # @param value [String] the JSON value.
      # @param allowed [Array<Symbol>] the symbols it can be.
      # @param field [String] the field's name, for the message.
      # @return [Symbol]
      # @raise [Error] if it isn't one of the allowed symbols.
      def self.coded(value, allowed, field)
        symbol = value.to_s.to_sym
        return symbol if allowed.include?(symbol)

        raise Error, "#{field} must be one of #{allowed.join(", ")}, got #{value.inspect}"
      end

      # @api private
      # @param data [Hash] one team's object.
      # @return [Team]
      def self.team_from(data)
        Team.new(tri_code: data.fetch("tri_code"), score: data["score"],
          **TEAM_STATS.to_h { |stat| [stat, data[stat.to_s]] })
      end

      # @api private
      # @param data [Hash] one goal's object.
      # @return [Goal]
      def self.goal_from(data)
        Goal.new(tri_code: data.fetch("tri_code"), period: data.fetch("period"),
          clock: data.fetch("clock"), scorer: data.fetch("scorer"), feed_id: data["feed_id"])
      end

      # @api private
      # @param data [Hash] the situation's object.
      # @return [Situation]
      def self.situation_from(data)
        Situation.new(**Situation.members.to_h { |member| [member, data.fetch(member.to_s)] })
      end

      # @api private
      # @param team [Team] one team.
      # @return [Hash{String => Object}]
      def team_hash(team)
        team.to_h.transform_keys(&:to_s)
      end

      # @api private
      # @param goal [Goal] one goal.
      # @return [Hash{String => Object}]
      def goal_hash(goal)
        {"tri_code" => goal.tri_code, "period" => goal.period, "clock" => goal.clock, "scorer" => goal.scorer,
         "feed_id" => goal.feed_id}.compact
      end

      private :team_hash, :goal_hash
      private_class_method :coded, :team_from, :goal_from, :situation_from
    end
  end
end
