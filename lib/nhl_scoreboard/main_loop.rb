# frozen_string_literal: true

require_relative "background_reader"
require_relative "delayed_games"

module NhlScoreboard
  # The scoreboard's loop (C1-06): reads the day's games, picks the boards with {GamePicker}, draws them with
  # {GameDisplay}, and sleeps until the next thing to do. It only decides when to read and what to
  # show; the data comes from +source+ and the drawing from +display+.
  #
  # - **Adaptive polling:** the next read comes after the shortest wait +poll_interval+ gives any
  #   game (for `SportsIngest::NHL::PollInterval.for`, 10 s while live, 60 s before the puck drops).
  #   With no game left to poll, it rereads every {IDLE_SECONDS}, which catches the next day's games.
  # - **A day of games (ADR 0029):** each read is the day's games, so a game that starts mid-run joins
  #   the rotation and its score shows on the next read. A final game holds its board for one dwell
  #   after it is first seen final, then leaves the rotation, except the favorite's: a win stays on its
  #   board, and a loss leaves at once (C1-15, ADR 0039). With no game left to show, the boards
  #   go blank (the idle state) rather than keep the last frame.
  # - **Reads on their own thread (C1-26, ADR 0062):** {BackgroundReader} runs one read at a time while
  #   the loop keeps drawing the last finished one, so a slow read doesn't stop the ticker, the stats or
  #   the rotation. Until the first read finishes, the boards are blank. +source+ and +poll_interval+ are
  #   only called on the read thread.
  # - **Offline tolerance:** when a read fails, the loop keeps the last good games on the panels,
  #   retries after a backoff that doubles from {RETRY_SECONDS} up to {RETRY_MAX_SECONDS}, and
  #   logs the failure. It never exits on a read error (ADR 0007).
  # - **Scroll clock (C1-10):** the loop wakes every {SCROLL_SECONDS} and redraws, and the goal ticker
  #   moves one column per wake, so the text scrolls ten columns a second. Reads and rotation
  #   still follow their own times, not the wake-ups (ADR 0025).
  # - **Animations (C1-39):** while the display plays one, the loop also wakes for its next frame, so
  #   frames shorter than {SCROLL_SECONDS} aren't skipped. The ticker still moves by the clock.
  # - **Team animations (C1-40, ADR 0085):** with +animations+, {TeamAnimations} finds the events in
  #   the delayed read, plays them, and keeps an animating game on its board.
  # - **Delay (C1-12, ADR 0030):** with +delay+, the boards show each read {DelayedGames} holds back, so
  #   a viewer whose TV feed is behind the game can line the scoreboard up with it. Polling still
  #   follows the newest read.
  # - **Unattended:** a Ruby error in drawing is not rescued; the process exits and its service
  #   manager restarts it (C1-07).
  #
  # @example
  #   loop = NhlScoreboard::MainLoop.new(
  #     source: -> { SportsIngest::NHL.scores },
  #     display: display, picker: NhlScoreboard::GamePicker.new(favorite: "COL"),
  #     poll_interval: ->(game) { SportsIngest::NHL::PollInterval.for(game) }
  #   )
  #   loop.run
  class MainLoop
    # @return [Integer] seconds between reads when no game needs polling (all final, or none today).
    IDLE_SECONDS = 300

    # @return [Integer] seconds before the first retry after a failed read.
    RETRY_SECONDS = 5

    # @return [Integer] the longest wait between retries while the source stays down.
    RETRY_MAX_SECONDS = 300

    # @return [Float] seconds between wake-ups, and so between draws: the goal ticker scrolls one
    #   column per wake. The same rate as `bin/fake_panels --demo ticker`.
    SCROLL_SECONDS = 0.1

    # @return [Float] the shortest sleep, however soon an animation's next frame is.
    MIN_SLEEP_SECONDS = 0.01

    # @return [#call] returns the day's games, such as `-> { SportsIngest::NHL.scores }`.
    attr_reader :source

    # @return [GameDisplay] draws the chosen game.
    attr_reader :display

    # @return [GamePicker] chooses the game to show.
    attr_reader :picker

    # @param source [#call] returns the day's games (an Array of game objects); raises on failure.
    #   Called on the read thread.
    # @param display [GameDisplay, #show] draws the boards with +show(boards, step:)+, where +step+ is the ticker's scroll step.
    #   One that also has +frame_due_in+ is drawn again when that says an animation's next frame is due.
    # @param picker [GamePicker] chooses which game to show.
    # @param poll_interval [#call] given a game, returns seconds until it should be read again, or
    #   nil when it needs no more reads. Called on the read thread.
    # @param clock [#call] returns the current time in seconds, monotonic.
    # @param logger [IO, #puts] where read failures are reported.
    # @param delay [Numeric] seconds to hold each read back before the boards show it (C1-12). The
    #   default 0 shows each read at once.
    # @param spawner [#call] starts each read's thread (see {BackgroundReader#initialize}); a test can
    #   pass one that waits for the read.
    # @param animations [TeamAnimations, #boards, nil] plays team animations for game events; nil
    #   plays none.
    # @raise [ArgumentError] if +delay+ is negative.
    # @example
    #   NhlScoreboard::MainLoop.new(source: -> { [] }, display: display, picker: picker,
    #     poll_interval: ->(_game) { 60 }, delay: 30)
    def initialize(source:, display:, picker:, poll_interval:,
      clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) }, logger: $stderr, delay: 0,
      spawner: BackgroundReader::THREAD, animations: nil)
      @animations = animations
      @source = source
      @display = display
      @picker = picker
      @poll_interval = poll_interval
      @clock = clock
      @logger = logger
      @reader = BackgroundReader.new(read: method(:read_games), clock: clock, logger: logger, spawner: spawner)
      @reads = DelayedGames.new(delay: delay)
      @finished_at = {}
      @next_read_at = nil
      @failures = 0
    end

    # Runs {#tick} forever, sleeping between ticks. Stop it with Ctrl-C or a signal.
    #
    # @param sleeper [#call] sleeps for the given seconds; a test can pass one that records them.
    # @return [void]
    # @example
    #   loop.run
    def run(sleeper: Kernel.method(:sleep))
      loop { sleeper.call(tick(@clock.call)) }
    end

    # One pass: start a read if one is due, take the read that has finished, draw the games the picker
    # chooses with the ticker's scroll step, and say how long to sleep before the next pass. It never
    # waits for a read.
    #
    # @param now [Numeric] the current time, on the same clock as +clock+. The first call starts the
    #   scroll clock.
    # @return [Float] seconds to sleep: {SCROLL_SECONDS}, or less when an animation's next frame is
    #   due sooner.
    # @raise [Error] if a hung read's thread won't stop (see {BackgroundReader}).
    # @example
    #   loop.tick(0) # => 0.1
    def tick(now)
      @scroll_started_at ||= now
      @reader.start(now) if read_due?(now)
      take_read(now)
      shown = @reads.at(now) || []
      remember_finals(shown, now)
      boards = picker.boards(on_boards(shown, now), now: now)
      boards = @animations.boards(shown, boards) if @animations
      display.show(boards, step: scroll_step(now))
      sleep_seconds
    end

    private

    # @return [Float] seconds until the next wake-up: the scroll's, or an animation's if sooner.
    def sleep_seconds
      due = display.frame_due_in if display.respond_to?(:frame_due_in)
      due ? due.clamp(MIN_SLEEP_SECONDS, SCROLL_SECONDS) : SCROLL_SECONDS
    end

    # How far the goal ticker has scrolled: one column per {SCROLL_SECONDS} since the first tick.
    #
    # @param now [Numeric] the current time.
    # @return [Integer] the scroll step, in columns. Rounded before the floor, so float error
    #   (3 × 0.1 comes out just under 0.3) can't cost a column.
    def scroll_step(now)
      ((now - @scroll_started_at) / SCROLL_SECONDS).round(6).floor
    end

    # @param now [Numeric] the current time.
    # @return [Boolean] true when it's time to read and no read is running.
    def read_due?(now)
      !@reader.reading? && (@next_read_at.nil? || now >= @next_read_at)
    end

    # One read, run on the read thread: the games, and the wait they ask for before the next read.
    #
    # @return [Array(Array<Object>, Numeric)] a list of the loop's own, and the seconds to poll after.
    # @raise [StandardError] whatever +source+ or +poll_interval+ raises.
    def read_games
      games = Array(source.call).dup
      [games, next_poll_seconds(games)]
    end

    # Takes the read that has finished, if any, and sets when the next one is due, counted from when
    # this one started. The read is kept for the boards under that start time (see {DelayedGames}). A
    # failure keeps the last good games. Each successful read logs how long it took.
    #
    # @param now [Numeric] the current time.
    # @return [void]
    def take_read(now)
      result = @reader.finished(now)
      return unless result
      return back_off(result) if result.error

      games, poll_seconds = result.value
      @logger.puts format("scoreboard: read took %.2fs", result.seconds)
      @reads.record(result.at, games)
      @failures = 0
      @next_read_at = result.at + poll_seconds
    end

    # @param result [BackgroundReader::Result] a failed read.
    # @return [void]
    def back_off(result)
      @failures += 1
      wait = [RETRY_SECONDS * 2**(@failures - 1), RETRY_MAX_SECONDS].min
      @next_read_at = result.at + wait
      @logger.puts "scoreboard: read failed (#{result.error.class}: #{result.error.message}); keeping the last games, retry in #{wait}s"
    end

    # @param games [Array<Object>] the games just read.
    # @return [Numeric] the shortest wait any game asks for, or {IDLE_SECONDS} when none does.
    def next_poll_seconds(games)
      waits = games.filter_map { |game| @poll_interval.call(game) }
      waits.empty? ? IDLE_SECONDS : waits.min
    end

    # Records when each final game was first shown final, and forgets games no longer shown, so a
    # rematch on a later day starts its dwell afresh. With no delay this is the read's time, as before.
    #
    # @param shown [Array<Object>] the games the boards are showing, from the delayed read.
    # @param now [Numeric] the current time.
    # @return [void]
    def remember_finals(shown, now)
      @finished_at = shown.select(&:final?).to_h { |game| [key(game), @finished_at.fetch(key(game), now)] }
    end

    # The games still in the rotation. A final game leaves once it has held its board for one dwell,
    # except the favorite's (C1-15): a favorite that wins stays on its board after the final, and one
    # that loses leaves at once.
    #
    # @param shown [Array<Object>] the games on the delayed read.
    # @param now [Numeric] the current time.
    # @return [Array<Object>] the games the picker may choose from.
    def on_boards(shown, now)
      shown.reject { |game| leaves_boards?(game, now) }
    end

    # @param game [#final?, #home_team, #away_team] a game on the delayed read.
    # @param now [Numeric] the current time.
    # @return [Boolean] true when a final game is off the boards: the favorite's after a loss, and any
    #   other after one dwell from when it was first seen final.
    def leaves_boards?(game, now)
      return false unless game.final?
      return !favorite_won?(game) if favorite?(game)

      now - @finished_at.fetch(key(game)) >= picker.dwell
    end

    # @param game [#home_team, #away_team] a game from the source.
    # @return [Boolean] true when the favorite team plays in +game+.
    def favorite?(game)
      !picker.favorite.nil? && key(game).any? { |tri_code| tri_code.upcase == picker.favorite }
    end

    # @param game [#home_team, #away_team] the favorite's game, final.
    # @return [Boolean] true when the favorite scored more goals than the other team.
    def favorite_won?(game)
      home, away = game.home_team, game.away_team
      favorite_side, other_side = (home.tri_code.upcase == picker.favorite) ? [home, away] : [away, home]
      favorite_side.score > other_side.score
    end

    # A game's identity across reads: the two teams' tri-codes. A day never has the same pair twice,
    # and the reads give new objects each time, so the object itself can't be the key.
    #
    # @param game [#home_team, #away_team] a game from the source.
    # @return [Array<String>] the home and away tri-codes.
    def key(game)
      [game.home_team.tri_code, game.away_team.tri_code]
    end
  end
end
