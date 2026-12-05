# frozen_string_literal: true

module NhlScoreboard
  # When each row's idle band moves to the next team stat (C1-25, ADR 0060). Every row has its own
  # position, which goes up by one each {#seconds}. A goal taking the band {#interrupt}s the row, and
  # when the band is idle again the rotation resumes at the next stat, with a full interval.
  #
  # @example
  #   rotation = NhlScoreboard::StatRotation.new(seconds: 5, clock: -> { now })
  #   rotation.position(0) # => 0, and 1 five seconds later
  class StatRotation
    # @return [Integer] the seconds each stat holds the band by default.
    DEFAULT_SECONDS = 5

    # @return [Numeric] the seconds each stat holds the band.
    attr_reader :seconds

    # @param seconds [Numeric] seconds each stat holds the band.
    # @param clock [#call] returns the current time in seconds, never going back.
    # @raise [ArgumentError] if +seconds+ isn't positive.
    # @example
    #   NhlScoreboard::StatRotation.new(seconds: 8)
    def initialize(seconds: DEFAULT_SECONDS, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) })
      raise ArgumentError, "the seconds per stat must be positive, got #{seconds}" unless seconds.positive?

      @seconds = seconds
      @clock = clock
      @rows = {}
    end

    # The position of an idle row's rotation now. The first call for a row starts it at 0.
    #
    # @param row [Integer] the row of boards.
    # @return [Integer] how many stats the row has moved past; {StatsLine} wraps it around a game's stats.
    # @example
    #   rotation.position(0) # => 0
    def position(row)
      now = @clock.call
      state = (@rows[row] ||= {position: 0, since: now})
      if state[:since].nil?
        state[:position] += 1
        state[:since] = now
      else
        # Rounded before the floor, so float error can't hold a stat a frame too long.
        steps = ((now - state[:since]) / seconds.to_f).round(6).floor
        state[:position] += steps
        state[:since] += steps * seconds
      end
      state[:position]
    end

    # Stops a row's rotation while a goal has its band. A row that never showed a stat still starts
    # at the first.
    #
    # @param row [Integer] the row of boards.
    # @return [void]
    # @example
    #   rotation.interrupt(0)
    def interrupt(row)
      @rows[row]&.store(:since, nil)
    end
  end
end
