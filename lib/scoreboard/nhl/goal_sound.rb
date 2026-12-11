# frozen_string_literal: true

module Scoreboard
  module NHL
    # Plays a sound file through a USB sound card when a goal starts on the ticker (C1-30, ADR 0070).
    # It starts +aplay+ in the background and returns at once, so the render loop and the ticker's
    # scroll never wait on the speaker. A missing file, a missing card or a failing +aplay+ is logged
    # once, and the boards carry on: the next goal tries again quietly, and a play that works re-arms
    # the log.
    #
    # @example
    #   sound = Scoreboard::NHL::GoalSound.new(file: "/home/pi/horn.wav", card: "Device")
    #   sound.play
    class GoalSound
      # Starts a command without waiting for it.
      #
      # @return [#call] a launcher taking an argv array and returning an object whose +value+ is the
      #   finished command's status (it answers +success?+). Specs pass a fake.
      SPAWN = lambda do |argv|
        Process.detach(Process.spawn(*argv, in: File::NULL, out: File::NULL, err: File::NULL))
      end

      # @return [String] the sound file.
      attr_reader :file

      # @return [String, nil] the ALSA card name, or nil for the ALSA default.
      attr_reader :card

      # @param file [String] a sound file +aplay+ can play, such as a WAV. It lives outside the repo.
      # @param card [String, nil] the card's ALSA name, as in +aplay -l+ (+plughw:CARD=name+ is built
      #   from it, so it doesn't change between boots the way an index does); nil uses the default.
      # @param launcher [#call] starts the command; see {SPAWN}.
      # @param logger [IO, #puts] where a failure is reported.
      # @return [GoalSound]
      # @raise [ArgumentError] if +file+ is empty.
      # @example
      #   Scoreboard::NHL::GoalSound.new(file: "horn.wav", card: "Device")
      def initialize(file:, card: nil, launcher: SPAWN, logger: $stderr)
        raise ArgumentError, "the goal sound file can't be empty" if file.to_s.empty?

        @file = file
        @card = card.to_s.empty? ? nil : card
        @launcher = launcher
        @logger = logger
        @reported = false
        @watchers = []
        @lock = Mutex.new
      end

      # The command that plays the sound.
      #
      # @return [Array<String>] the +aplay+ argv.
      # @example
      #   sound.command # => ["aplay", "-q", "-D", "plughw:CARD=Device", "horn.wav"]
      def command
        ["aplay", "-q", *(card ? ["-D", "plughw:CARD=#{card}"] : []), file]
      end

      # Starts the sound in the background. Never raises and never waits.
      #
      # @return [nil]
      # @example
      #   sound.play
      def play
        return failed("file not found: #{file}") unless File.file?(file)

        handle = @launcher.call(command)
        watch(handle)
        nil
      rescue SystemCallError, IOError => e
        failed("couldn't start aplay (#{e.class}: #{e.message})")
      end

      # Waits for the sounds started so far to finish; for specs and shutdown, not the render loop.
      #
      # @return [nil]
      # @example
      #   sound.wait
      def wait
        @lock.synchronize { @watchers.dup }.each(&:join)
        nil
      end

      private

      # Watches a started command on its own thread, so a failure after the start is logged too.
      #
      # @param handle [#value] the launcher's result.
      # @return [void]
      def watch(handle)
        thread = Thread.new do
          status = handle.value
          status.success? ? @reported = false : failed("aplay exited with #{status.exitstatus.inspect}; is the sound card plugged in?")
        rescue => e
          failed("aplay failed (#{e.class}: #{e.message})")
        end
        @lock.synchronize do
          @watchers.select!(&:alive?)
          @watchers << thread
        end
      end

      # Logs a failure unless one is already logged since the last good play.
      #
      # @param reason [String] what went wrong.
      # @return [nil]
      def failed(reason)
        first = @lock.synchronize { !@reported && (@reported = true) }
        @logger.puts "scoreboard: goal sound failed, #{reason}; further failures aren't logged until it plays again" if first
        nil
      end
    end
  end
end
