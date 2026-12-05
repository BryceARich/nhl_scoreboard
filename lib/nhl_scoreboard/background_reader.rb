# frozen_string_literal: true

require_relative "error"

module NhlScoreboard
  # Runs one read at a time on its own thread, so {MainLoop} keeps drawing while the NHL answers
  # (C1-26, ADR 0062). The read's outcome is handed back whole, as one {Result}, once its thread has
  # ended: the caller never sees a half-built one. Whatever the read uses is only touched from read
  # threads, and never from two at once.
  #
  # - **Slow reads:** a read still running after {SLOW_SECONDS} is logged, and again each
  #   {SLOW_SECONDS} after that.
  # - **Hung reads:** a read still running after {HUNG_SECONDS} is stopped (+Thread#kill+) and handed
  #   back as a failed read, so later reads still happen. No new read starts until its thread has
  #   ended. If it hasn't ended {STOP_SECONDS} later, {#finished} raises, which ends the process and
  #   lets its service restart it.
  # - **Errors:** a +StandardError+ from the read is part of its result. Anything worse is raised by
  #   {#finished}, on the caller's thread.
  #
  # Time comes from the caller (+now+), so the limits are on the caller's clock.
  #
  # @example
  #   reader = NhlScoreboard::BackgroundReader.new(read: -> { SportsIngest::NHL.scores })
  #   reader.start(now)
  #   reader.finished(now) # => nil while it runs, then once a Result with the games or the error
  class BackgroundReader
    # One finished read. +at+ is the time the read counts from: when it started, or when it was given
    # up on if it hung. +value+ is what the read returned, +seconds+ how long it took, and +error+
    # why it failed; a failed read has only +at+ and +error+.
    Result = Data.define(:at, :value, :seconds, :error)

    # @return [Integer] seconds a read runs before it is logged as slow, and between those logs.
    SLOW_SECONDS = 30

    # @return [Integer] seconds a read runs before it is stopped. Far past a normal read, since a
    #   read of a busy night through a struggling NHL can take minutes and still succeed.
    HUNG_SECONDS = 300

    # @return [Integer] seconds a stopped read's thread has to end before {#finished} raises.
    STOP_SECONDS = 30

    # @return [#call] starts a thread running the given block.
    THREAD = ->(&work) { Thread.new(&work) }

    # @param read [#call] does one read and returns what it read; runs on the read thread.
    # @param clock [#call] returns the current time in seconds, monotonic; times each read.
    # @param logger [IO, #puts] where slow and hung reads are reported.
    # @param spawner [#call] given a block, runs it and returns its thread (+alive?+, +value+,
    #   +kill+); a test can pass one that waits for it.
    # @example
    #   NhlScoreboard::BackgroundReader.new(read: -> { [] })
    def initialize(read:, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) }, logger: $stderr, spawner: THREAD)
      @read = read
      @clock = clock
      @logger = logger
      @spawner = spawner
      @thread = nil
    end

    # @return [Boolean] true from {#start} until {#finished} has handed the read back.
    # @example
    #   reader.reading? # => false
    def reading?
      !@thread.nil?
    end

    # Starts a read on a new thread.
    #
    # @param now [Numeric] the current time.
    # @return [void]
    # @raise [Error] if the last read hasn't been handed back yet.
    # @example
    #   reader.start(0)
    def start(now)
      raise Error, "a read is already running" if reading?

      @started_at = now
      @slow_at = SLOW_SECONDS
      @stopped_at = nil
      began = @clock.call
      @thread = @spawner.call { run(now, began) }
    end

    # The read's result, once, after its thread has ended. While it runs, this logs it as slow and
    # stops it if it hangs. It never waits.
    #
    # @param now [Numeric] the current time.
    # @return [Result, nil] the finished read, or nil with no read or one still running.
    # @raise [Error] if a stopped read's thread won't end.
    # @raise [Exception] whatever the read raised, if it isn't a +StandardError+.
    # @example
    #   result = reader.finished(now)
    #   result.value if result && !result.error
    def finished(now)
      return nil unless reading?
      return watch(now) if @thread.alive?

      # A killed thread has no value.
      result = @thread.value || gave_up(now)
      @thread = nil
      result
    end

    private

    # The read thread's work. Its result is the thread's value, the only thing handed between threads.
    #
    # @param at [Numeric] when the read started, on the caller's time.
    # @param began [Numeric] when it started on {#initialize}'s clock, taken before the thread began.
    # @return [Result] what the read returned, or why it failed.
    def run(at, began)
      value = @read.call
      Result.new(at: at, value: value, seconds: @clock.call - began, error: nil)
    rescue => e
      Result.new(at: at, value: nil, seconds: nil, error: e)
    end

    # @param now [Numeric] the current time, with the read still running.
    # @return [nil]
    # @raise [Error] if the read was stopped {STOP_SECONDS} ago and its thread is still running.
    def watch(now)
      running = now - @started_at
      if @stopped_at
        raise Error, "a hung read won't stop after #{STOP_SECONDS}s; ending the process" if now - @stopped_at >= STOP_SECONDS
      elsif running >= HUNG_SECONDS
        @logger.puts "scoreboard: read hung for #{running.floor}s; stopping it"
        @stopped_at = now
        @thread.kill
      elsif running >= @slow_at
        @logger.puts "scoreboard: read still running after #{running.floor}s"
        @slow_at = (running.floor / SLOW_SECONDS + 1) * SLOW_SECONDS
      end
      nil
    end

    # @param now [Numeric] the current time.
    # @return [Result] the failure a stopped read is handed back as.
    def gave_up(now)
      error = Error.new("no answer after #{(@stopped_at - @started_at).floor}s, read stopped")
      Result.new(at: now, value: nil, seconds: nil, error: error)
    end
  end
end
