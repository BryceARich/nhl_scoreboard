# frozen_string_literal: true

require_relative "background_reader"
require_relative "delayed_games"

module Scoreboard
  # Reads one {Feed} on its own schedule for {MainLoop}, and keeps the games to show from it. Each feed
  # has its own, so one that is slow or down changes nothing for the others (ADR 0159).
  #
  # - **Adaptive polling:** the next read comes after the shortest wait the feed's +poll_interval+
  #   gives any game. With no game left to poll, it rereads every {IDLE_SECONDS}, which catches the next
  #   day's games.
  # - **Reads on their own thread (C1-26, ADR 0062):** {BackgroundReader} runs one read at a time while
  #   the loop keeps drawing the last finished one.
  # - **Offline tolerance (ADR 0007):** when a read fails, the last good games stay, and it retries after
  #   a backoff that doubles from {RETRY_SECONDS} up to {RETRY_MAX_SECONDS}. Each failure is logged.
  # - **Delay (C1-12, ADR 0030):** the games to show are the ones {DelayedGames} holds back. Polling
  #   still follows the newest read.
  #
  # @example
  #   reader = Scoreboard::FeedReader.new(feed)
  #   reader.games(now) # => the feed's games to show now; never waits
  class FeedReader
    # @return [Integer] seconds between reads when no game needs polling (all final, or none today).
    IDLE_SECONDS = 300

    # @return [Integer] seconds before the first retry after a failed read.
    RETRY_SECONDS = 5

    # @return [Integer] the longest wait between retries while the feed stays down.
    RETRY_MAX_SECONDS = 300

    # @param feed [Feed] what to read.
    # @param clock [#call] returns the current time in seconds, monotonic.
    # @param logger [IO, #puts] where reads and their failures are reported.
    # @param delay [Numeric] seconds to hold each read back.
    # @param spawner [#call] starts each read's thread (see {BackgroundReader#initialize}).
    # @raise [ArgumentError] if +delay+ is negative.
    # @example
    #   Scoreboard::FeedReader.new(feed, delay: 30)
    def initialize(feed, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) }, logger: $stderr, delay: 0, spawner: BackgroundReader::THREAD)
      @feed = feed
      @logger = logger
      @reader = BackgroundReader.new(read: method(:read), clock: clock, logger: self, spawner: spawner)
      @reads = DelayedGames.new(delay: delay)
      @next_read_at = nil
      @failures = 0
    end

    # Starts a read if one is due, takes the one that has finished, and gives the games to show. It
    # never waits for a read.
    #
    # @param now [Numeric] the current time, on the same clock as +clock+.
    # @return [Array<Object>] the feed's games, held back by the delay; empty until a read is old enough.
    # @raise [Error] if a hung read's thread won't stop (see {BackgroundReader}).
    # @example
    #   reader.games(now)
    def games(now)
      @reader.start(now) if due?(now)
      take_read(now)
      @reads.at(now) || []
    end

    # Logs a line with the feed's name at its end. {BackgroundReader} reports slow reads through it.
    #
    # @param line [String] the line.
    # @return [void]
    # @example
    #   reader.puts "scoreboard: read took 0.80s" # logs it with "(nhl)" after it
    def puts(line)
      @logger.puts "#{line} (#{@feed.name})"
    end

    private

    # @param now [Numeric] the current time.
    # @return [Boolean] true when it's time to read and no read is running.
    def due?(now)
      !@reader.reading? && (@next_read_at.nil? || now >= @next_read_at)
    end

    # One read, run on the read thread: the games, and the wait they ask for before the next read.
    #
    # @return [Array(Array<Object>, Numeric)] a list of the reader's own, and the seconds to poll after.
    # @raise [StandardError] whatever the feed raises.
    def read
      games = Array(@feed.source.call).dup
      [games, poll_seconds(games)]
    end

    # Takes the read that has finished, if any, and sets when the next one is due, counted from when
    # this one started. The read is kept under that start time (see {DelayedGames}). A failure keeps the
    # last good games. Each successful read logs how long it took.
    #
    # @param now [Numeric] the current time.
    # @return [void]
    def take_read(now)
      result = @reader.finished(now)
      return unless result
      return back_off(result) if result.error

      games, wait = result.value
      puts format("scoreboard: read took %.2fs", result.seconds)
      @reads.record(result.at, games)
      @failures = 0
      @next_read_at = result.at + wait
    end

    # @param result [BackgroundReader::Result] a failed read.
    # @return [void]
    def back_off(result)
      @failures += 1
      wait = [RETRY_SECONDS * 2**(@failures - 1), RETRY_MAX_SECONDS].min
      @next_read_at = result.at + wait
      puts "scoreboard: read failed (#{result.error.class}: #{result.error.message}); keeping the last games, retry in #{wait}s"
    end

    # @param games [Array<Object>] the games just read.
    # @return [Numeric] the shortest wait any game asks for, or {IDLE_SECONDS} when none does.
    def poll_seconds(games)
      games.filter_map { |game| @feed.poll_interval.call(game) }.min || IDLE_SECONDS
    end
  end
end
