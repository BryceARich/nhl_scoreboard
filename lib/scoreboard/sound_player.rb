# frozen_string_literal: true

module Scoreboard
  # Plays sound files through a USB sound card, one at a time (C1-30, C1-128, ADRs 0070 and 0188).
  # It starts +aplay+ in the background and returns at once, so the render loop never waits on the
  # speaker. A missing file, a missing card or a failing +aplay+ is logged once, and the boards carry
  # on: the next sound tries again quietly, and a play that works re-arms the log.
  #
  # Only one sound plays. A new one cuts off the one playing, except when the one playing is a
  # favorite's and the new one isn't: then the new one is dropped.
  #
  # @example
  #   player = Scoreboard::SoundPlayer.new(card: "Device")
  #   player.play("/home/pi/horn.wav", favorite: true)
  class SoundPlayer
    # Starts a command without waiting for it.
    #
    # @return [#call] a launcher taking an argv array and returning a handle that answers +pid+,
    #   +alive?+ and +value+ (the finished command's status, which answers +success?+). Specs pass a fake.
    SPAWN = lambda do |argv|
      Process.detach(Process.spawn(*argv, in: File::NULL, out: File::NULL, err: File::NULL))
    end

    # Ends a running command.
    #
    # @return [#call] a stopper taking a handle. Specs pass a fake.
    STOP = lambda do |handle|
      Process.kill("TERM", handle.pid)
    rescue Errno::ESRCH
      nil
    end

    # What is playing: its handle, whether it is a favorite's, and whether it was cut off on purpose.
    Playing = Struct.new(:handle, :favorite, :cut)

    # @return [String, nil] the ALSA card name, or nil for the ALSA default.
    attr_reader :card

    # @param card [String, nil] the card's ALSA name, as in +aplay -l+ (+plughw:CARD=name+ is built
    #   from it, so it doesn't change between boots the way an index does); nil uses the default.
    # @param launcher [#call] starts the command; see {SPAWN}.
    # @param stopper [#call] ends a command; see {STOP}.
    # @param logger [IO, #puts] where a failure is reported.
    # @return [SoundPlayer]
    # @example
    #   Scoreboard::SoundPlayer.new(card: "Device")
    def initialize(card: nil, launcher: SPAWN, stopper: STOP, logger: $stderr)
      @card = card.to_s.empty? ? nil : card
      @launcher = launcher
      @stopper = stopper
      @logger = logger
      @reported = false
      @watchers = []
      @current = nil
      @lock = Mutex.new
    end

    # The command that plays a file.
    #
    # @param file [String] the sound file.
    # @return [Array<String>] the +aplay+ argv.
    # @example
    #   player.command("horn.wav") # => ["aplay", "-q", "-D", "plughw:CARD=Device", "horn.wav"]
    def command(file)
      ["aplay", "-q", *(card ? ["-D", "plughw:CARD=#{card}"] : []), file]
    end

    # Starts a sound in the background, by the overlap rules. Never raises and never waits.
    #
    # @param file [String] a sound file +aplay+ can play, such as a WAV.
    # @param favorite [Boolean] whether it is a favorite team's sound.
    # @return [Boolean] true if it started; false if it was dropped or couldn't start.
    # @example
    #   player.play("horn.wav", favorite: true) # => true
    def play(file, favorite: false)
      return failed("file not found: #{file}") && false unless File.file?(file)
      return false if protected_by_favorite?(favorite)

      stop_current
      handle = @launcher.call(command(file))
      @lock.synchronize { @current = Playing.new(handle, favorite, false) }
      watch(@current)
      true
    rescue SystemCallError, IOError => e
      failed("couldn't start aplay (#{e.class}: #{e.message})")
      false
    end

    # Waits for the sounds started so far to finish; for specs and shutdown, not the render loop.
    #
    # @return [nil]
    # @example
    #   player.wait
    def wait
      @lock.synchronize { @watchers.dup }.each(&:join)
      nil
    end

    private

    # @return [Boolean] true when a favorite's sound is playing and the new one isn't a favorite's.
    def protected_by_favorite?(favorite)
      current = @lock.synchronize { @current }
      !favorite && current&.favorite && current.handle.alive?
    end

    # Cuts off the sound playing, if any. The watcher is told it was on purpose, so it isn't logged.
    #
    # @return [void]
    def stop_current
      current = @lock.synchronize { @current }
      return unless current&.handle&.alive?

      current.cut = true
      @stopper.call(current.handle)
    rescue SystemCallError
      nil
    end

    # Watches a started command on its own thread, so a failure after the start is logged too.
    #
    # @param playing [Playing] what was started.
    # @return [void]
    def watch(playing)
      thread = Thread.new do
        status = playing.handle.value
        if playing.cut
          nil
        elsif status.success?
          @reported = false
        else
          failed("aplay exited with #{status.exitstatus.inspect}; is the sound card plugged in?")
        end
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
    # @return [true] so a caller can return false after it.
    def failed(reason)
      first = @lock.synchronize { !@reported && (@reported = true) }
      @logger.puts "scoreboard: sound failed, #{reason}; further failures aren't logged until it plays again" if first
      true
    end
  end
end
