# frozen_string_literal: true

require "time"

require_relative "../error"
require_relative "../game_recording"
require_relative "game_state"

module Scoreboard
  module NHL
    # Turns one game's play-by-play into a recording of reads, one a second of game time, so the
    # replay (GameSequence.replay) shows the game as it went (ADR 0020). The fetch is not here: the
    # payload comes from `/gamecenter/{id}/play-by-play` through `sports_ingest`, and this class only
    # interprets it.
    #
    # Each team's stats are counted as the game goes, leaving out the shootout, as the NHL counts them
    # (ADRs 0054 and 0060): shots on goal from its `shot-on-goal` and `goal` plays; hits, giveaways and
    # takeaways from the plays it owns; faceoff share from the faceoffs it won; penalty minutes from the
    # durations of its penalties; and blocked shots from the other team's `blocked-shot` plays, except
    # those a teammate blocked. Power plays aren't counted: opportunities can't be read off the plays
    # simply.
    #
    # A shootout's winner isn't among the goals, so the finished game takes its score from the
    # payload's teams, when it has them, as the live score does.
    #
    # Who is on the ice comes from each play's `situationCode` ({GameState::Situation}), so it only
    # changes when a play happens. A play without one leaves it as it was.
    #
    # Between two plays the clock is interpolated in a straight line, so a stoppage runs down at the
    # same rate as play. A live clock stops at whistles, so a replay drifts from the real clock by the
    # length of each stoppage.
    #
    # Each snapshot's `at` is the game's start plus the game time, in seconds since the epoch. The
    # start is the payload's `startTimeUTC`, or the +start:+ given, so games on one night line up on
    # one clock (see {NightReplay}). A payload with neither starts at 0.
    #
    # @example
    #   payload = JSON.parse(File.read("game.json"))
    #   Scoreboard::NHL::PlayByPlay.snapshots(payload).first.state.phase # => :regulation
    class PlayByPlay
      # One play that the timeline uses: when it happened, the state it leaves behind, and the goal it
      # scored (if any).
      #
      # @!attribute [r] elapsed
      #   @return [Integer] seconds from the start of the first period.
      # @!attribute [r] period
      #   @return [Integer] the period number.
      # @!attribute [r] period_type
      #   @return [Symbol] `:regulation`, `:overtime` or `:shootout`.
      # @!attribute [r] remaining
      #   @return [Integer] seconds left in the period when the play happened.
      # @!attribute [r] final
      #   @return [Boolean] whether this play ends the game.
      # @!attribute [r] goal
      #   @return [GameState::Goal, nil] the goal this play scored, if any.
      # @!attribute [r] score
      #   @return [Array(Integer, Integer), nil] the home and away scores after a goal.
      # @!attribute [r] tally
      #   @return [Array(String, Symbol, Integer), nil] the team, the counter and the amount this play
      #     adds to a stat, if any.
      # @!attribute [r] situation_code
      #   @return [String, nil] the play's `situationCode`, if it has one.
      Event = Struct.new(:elapsed, :period, :period_type, :remaining, :final, :goal, :score, :tally, :situation_code)

      # The play types that add one to a counter for the team that owns them. A goal is a shot on goal
      # too.
      COUNTED_PLAYS = {"shot-on-goal" => :shots, "goal" => :shots, "hit" => :hits, "giveaway" => :giveaways,
                       "takeaway" => :takeaways, "faceoff" => :faceoff_wins}.freeze

      # The period types the layout knows, keyed by the NHL's code.
      PERIOD_TYPES = {"REG" => :regulation, "OT" => :overtime, "SO" => :shootout}.freeze

      # Reads the timeline of one game.
      #
      # @param payload [Hash] the parsed `/gamecenter/{id}/play-by-play` JSON.
      # @param start [Numeric, nil] when the game started, in seconds since the epoch; nil reads
      #   `startTimeUTC` from the payload, or uses 0.
      # @return [Array<GameRecording::Snapshot>] one snapshot a second, from the first play through
      #   the last; empty if the game has no plays.
      # @raise [Error] if the payload isn't shaped as expected.
      # @example
      #   Scoreboard::NHL::PlayByPlay.snapshots(payload, start: 1_800_000_000).first.at # => 1800000000.0
      def self.snapshots(payload, start: nil, pace: :game, step: 1)
        new(payload, start: start, pace: pace, step: step).snapshots
      end

      # @param payload [Hash] the parsed play-by-play JSON, as {.snapshots} takes it.
      # @param start [Numeric, nil] the game's start in seconds since the epoch, or nil for the payload's.
      # @param pace [Symbol] `:game` for one snapshot a second of game time, or `:events` for one per play.
      # @param step [Numeric] with `pace: :events`, the seconds between plays (default 1); `at` is the
      #   play's number times this.
      # @raise [Error] if the payload isn't shaped as expected, +pace+ isn't `:game` or `:events`, or
      #   +step+ isn't positive.
      def initialize(payload, start: nil, pace: :game, step: 1)
        raise Error, "pace must be :game or :events, got #{pace.inspect}" unless %i[game events].include?(pace)
        raise Error, "step must be positive, got #{step.inspect}" unless step.is_a?(Numeric) && step.positive?

        @payload = payload
        @pace = pace
        @step = step
        @start = start&.to_f || start_from_payload
        @events = build_events
        @totals = running_totals
        @situations = running_situations
      end

      # @return [Array<GameRecording::Snapshot>] one snapshot a second, or one per play with +pace: :events+;
      #   see {.snapshots}.
      def snapshots
        return [] if @events.empty?
        return event_snapshots if @pace == :events

        last = @events.last.elapsed
        (@events.first.elapsed..last).map do |second|
          index = @events.rindex { |event| event.elapsed <= second } || 0
          GameRecording::Snapshot.new(@start + second, state_at(second, index))
        end
      end

      private

      # One snapshot per play, at the play's number times the step, with the clock as the play left it.
      # By default a play comes a second after the last, as the feed would hand them over.
      def event_snapshots
        @events.each_index.map do |index|
          event = @events[index]
          GameRecording::Snapshot.new(index * @step.to_f, state_at(event.elapsed, index, clock: event.remaining))
        end
      end

      def state_at(second, index, clock: nil)
        event = @events[index]
        nxt = @events[index + 1]
        scores = (event.final && event.period_type == :shootout && final_score) || last_score(second)
        GameState.new(
          phase: event.final ? :final : event.period_type,
          period: event.period,
          period_type: event.period_type,
          clock: clock ? format("%02d:%02d", *clock.divmod(60)) : clock_at(second, event, nxt),
          home_team: team_at(event.elapsed, home_code, away_code, scores[0]),
          away_team: team_at(event.elapsed, away_code, home_code, scores[1]),
          goals: goals_by(second),
          situation: @situations.fetch(event.elapsed)
        )
      end

      def clock_at(second, event, nxt)
        remaining = if nxt && nxt.period == event.period && nxt.elapsed > event.elapsed
          ratio = (second - event.elapsed) / (nxt.elapsed - event.elapsed).to_f
          event.remaining - ((event.remaining - nxt.remaining) * ratio).round
        else
          event.remaining - (second - event.elapsed)
        end
        format("%02d:%02d", *remaining.clamp(0, event.remaining).divmod(60))
      end

      def last_score(second)
        scored = @events.select { |event| event.score && event.elapsed <= second }
        scored.empty? ? [0, 0] : scored.last.score
      end

      # @return [Array(Integer, Integer), nil] the home and away scores the payload's teams carry.
      def final_score
        scores = %w[homeTeam awayTeam].map { |team| @payload.dig(team, "score") }
        scores if scores.all?
      end

      def goals_by(second)
        @events.select { |event| event.goal && event.elapsed <= second }.map(&:goal)
      end

      # @return [Hash{Integer => Hash}] by a play's second, each counter's total up to and including
      #   that second, keyed by team code and counter.
      def running_totals
        totals = Hash.new(0)
        @events.each_with_object({}) do |event, by_second|
          if event.tally
            code, counter, amount = event.tally
            totals[[code, counter]] += amount
          end
          by_second[event.elapsed] = totals.dup
        end
      end

      # @return [Hash{Integer => GameState::Situation, nil}] by a play's second, the situation after
      #   the last play at that second.
      def running_situations
        situation = nil
        @events.each_with_object({}) do |event, by_second|
          situation = GameState::Situation.from_code(event.situation_code) if event.situation_code
          by_second[event.elapsed] = situation
        end
      end

      # @param elapsed [Integer] the second of the latest play.
      # @param code [String] the team.
      # @param other [String] its opponent, for the faceoff share.
      # @param score [Integer] the team's goals.
      # @return [GameState::Team] the team with its stats so far.
      def team_at(elapsed, code, other, score)
        totals = @totals.fetch(elapsed)
        count = ->(counter) { totals.fetch([code, counter], 0) }
        won = count.call(:faceoff_wins)
        taken = won + totals.fetch([other, :faceoff_wins], 0)
        GameState::Team.new(
          tri_code: code, score: score, shots: count.call(:shots), hits: count.call(:hits),
          blocked_shots: count.call(:blocked_shots), faceoff_pct: taken.zero? ? nil : won.fdiv(taken),
          giveaways: count.call(:giveaways), takeaways: count.call(:takeaways),
          penalty_minutes: count.call(:penalty_minutes)
        )
      end

      def home_code
        @payload.fetch("homeTeam").fetch("abbrev")
      end

      # @return [Float] the game's start from `startTimeUTC`, or 0 when the payload has none.
      # @raise [Error] if `startTimeUTC` isn't an ISO 8601 time.
      def start_from_payload
        raw = @payload["startTimeUTC"]
        return 0.0 if raw.nil?

        Time.iso8601(raw).to_f
      rescue ArgumentError, TypeError
        raise Error, "startTimeUTC isn't an ISO 8601 time: #{raw.inspect}"
      end

      def away_code
        @payload.fetch("awayTeam").fetch("abbrev")
      end

      # Every play with a period, in game order, with the time it happened as seconds from the start
      # of the game. A period's length is worked out from its own plays (time in period plus time
      # remaining), so overtime and playoff periods need no special case.
      def build_events
        plays = @payload.fetch("plays")
        raise Error, "play-by-play plays must be a list" unless plays.is_a?(Array)

        timed = plays.select { |play| play["periodDescriptor"] }
        lengths = {}
        timed.each do |play|
          number = play.fetch("periodDescriptor").fetch("number")
          total = seconds_for(play.fetch("timeInPeriod")) + seconds_for(play.fetch("timeRemaining"))
          lengths[number] = [lengths[number] || 0, total].max
        end
        offsets = offsets_for(lengths)

        home_code
        away_code
        events = timed.map do |play|
          descriptor = play.fetch("periodDescriptor")
          number = descriptor.fetch("number")
          period_type = PERIOD_TYPES.fetch(descriptor.fetch("periodType")) { :regulation }
          event = Event.new(
            offsets.fetch(number) + seconds_for(play.fetch("timeInPeriod")), number, period_type,
            seconds_for(play.fetch("timeRemaining")), play.fetch("typeDescKey") == "game-end"
          )
          event.situation_code = play["situationCode"]
          tally_for(play, event)
          goal_for(play, event)
        end
        # Plays come in game order; sorting keeps ties in that order, so the last one at a second wins.
        events.each_with_index.sort_by { |event, index| [event.elapsed, index] }.map(&:first)
      rescue KeyError, TypeError, NoMethodError => e
        raise Error, "play-by-play isn't shaped as expected: #{e.message}"
      end

      # @param play [Hash] one play.
      # @param event [Event] the play as an event.
      # @return [Event] the event, with the goal and the score after it if the play was a goal.
      def goal_for(play, event)
        return event unless play.fetch("typeDescKey") == "goal" && event.period_type != :shootout

        details = play.fetch("details")
        goal = GameState::Goal.new(
          tri_code: owner_code(details), period: event.period,
          clock: format("%02d:%02d", *event.remaining.divmod(60)), scorer: scorer_name(details.fetch("scoringPlayerId")),
          feed_id: play["eventId"] && "#{@payload["id"]}-#{play["eventId"]}"
        )
        event.goal = goal
        event.score = [details.fetch("homeScore"), details.fetch("awayScore")]
        event
      end

      # Notes what a play adds to a team's stats, outside the shootout. A play with no owning team
      # adds nothing.
      #
      # @param play [Hash] one play.
      # @param event [Event] the play as an event.
      # @return [void]
      def tally_for(play, event)
        return if event.period_type == :shootout

        type = play.fetch("typeDescKey")
        details = play["details"]
        return unless details&.key?("eventOwnerTeamId")

        owner = owner_code(details)
        event.tally =
          case type
          when "penalty" then [owner, :penalty_minutes, details["duration"].to_i]
          when "blocked-shot"
            # The shooter's team owns the play, so the block is the other team's.
            [(owner == home_code) ? away_code : home_code, :blocked_shots, 1] unless details["reason"] == "teammate-blocked"
          else
            COUNTED_PLAYS[type] && [owner, COUNTED_PLAYS[type], 1]
          end
      end

      # @param details [Hash] a play's details.
      # @return [String] the code of the team that owns the play.
      def owner_code(details)
        (details.fetch("eventOwnerTeamId") == @payload.fetch("homeTeam").fetch("id")) ? home_code : away_code
      end

      def scorer_name(player_id)
        spot = Array(@payload["rosterSpots"]).find { |candidate| candidate["playerId"] == player_id }
        name = spot && [spot.dig("firstName", "default"), spot.dig("lastName", "default")].compact.join(" ")
        (name.nil? || name.empty?) ? player_id.to_s : name
      end

      # @param lengths [Hash{Integer => Integer}] each period's length in seconds, by number.
      # @return [Hash{Integer => Integer}] the seconds from the start of the game to each period's start.
      def offsets_for(lengths)
        offset = 0
        lengths.keys.sort.to_h do |number|
          start = offset
          offset += lengths.fetch(number)
          [number, start]
        end
      end

      # @param clock [String] a clock as `MM:SS`.
      # @return [Integer] the seconds on it.
      # @raise [Error] if the clock isn't `MM:SS`.
      def seconds_for(clock)
        raise Error, "clock must be MM:SS, got #{clock.inspect}" unless clock.is_a?(String) && clock.match?(/\A\d+:\d{2}\z/)

        minutes, seconds = clock.split(":").map(&:to_i)
        minutes * 60 + seconds
      end
    end
  end
end
