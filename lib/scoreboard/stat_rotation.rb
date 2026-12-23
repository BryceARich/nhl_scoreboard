# frozen_string_literal: true

module Scoreboard
  # When each game's idle band moves to the next team stat (C1-25, ADR 0060). Every game has its own
  # position, which goes up by one each {#seconds} while the game's band is idle on the boards. A game
  # that stops being shown, because the ticker took its row's band or another game took its board, keeps
  # its place: when it's shown again it resumes at the next stat, with a full interval. So the rotation
  # of games on a board can't lock a game to the same few stats.
  #
  # @example
  #   rotation = Scoreboard::StatRotation.new(seconds: 5, clock: -> { now })
  #   rotation.positions([game]) # => {game => 0}, and {game => 1} five seconds later
  class StatRotation
    # @return [Integer] the seconds each stat holds the band by default.
    DEFAULT_SECONDS = 5

    # @return [Numeric] the seconds each stat holds the band.
    attr_reader :seconds

    # @param seconds [Numeric] seconds each stat holds the band.
    # @param clock [#call] returns the current time in seconds, never going back.
    # @raise [ArgumentError] if +seconds+ isn't positive.
    # @example
    #   Scoreboard::StatRotation.new(seconds: 8)
    def initialize(seconds: DEFAULT_SECONDS, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) })
      raise ArgumentError, "the seconds per stat must be positive, got #{seconds}" unless seconds.positive?

      @seconds = seconds
      @clock = clock
      @games = {}
    end

    # The positions now of the games whose bands are idle. Call it once a frame with all of them: any
    # other game stops its rotation until it is passed again. A game's first call starts it at 0.
    #
    # @param keys [Array<Object>] a key for each game showing a stat this frame, equal from frame to frame.
    # @return [Hash{Object => Integer}] by key, how many stats the game has moved past; the line
    #   wraps it around the game's stats.
    # @example
    #   key = Scoreboard::GameKey.for(game)
    #   rotation.positions([key]) # => {key => 0}
    def positions(keys)
      now = @clock.call
      @games.each { |key, game| game[:since] = nil unless keys.include?(key) }
      keys.to_h { |key| [key, advance(@games[key] ||= {position: 0, since: now}, now)] }
    end

    private

    # @param game [Hash] one game's position and the time its current stat started, nil while it's stopped.
    # @param now [Numeric] the current time.
    # @return [Integer] the position after moving it on to +now+.
    def advance(game, now)
      if game[:since].nil?
        game[:position] += 1
        game[:since] = now
      else
        # Rounded before the floor, so float error can't hold a stat a frame too long.
        steps = ((now - game[:since]) / seconds.to_f).round(6).floor
        game[:position] += steps
        game[:since] += steps * seconds
      end
      game[:position]
    end
  end
end
