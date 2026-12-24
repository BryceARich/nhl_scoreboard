# frozen_string_literal: true

require_relative "background_reader"
require_relative "feed_reader"
require_relative "game_key"

module Scoreboard
  # The scoreboard's loop (C1-06): takes the day's games from each sport's {Feed}, picks the boards with
  # {GamePicker}, draws them with {GameDisplay}, and sleeps until the next thing to do. It only decides what
  # to show; {FeedReader} decides when to read, and the drawing comes from +display+.
  #
  # - **Feeds (C1-76, ADR 0159):** each has its own {FeedReader}, so each sport is read on its own schedule
  #   and fails on its own. The loop shows all their games together, in the order the feeds are given.
  #   It never waits for a read, and never exits on a read error (ADRs 0007 and 0062).
  # - **A day of games (ADR 0029):** each read is the day's games, so a game that starts mid-run joins
  #   the rotation and its score shows on the next read. A final game holds its board for one dwell
  #   after it is first seen final, then leaves the rotation, except a favorite's: a win or a tie
  #   stays on its board, and a loss leaves at once (C1-15, ADRs 0039 and 0159). With no game left to
  #   show, the boards go blank (the idle state) rather than keep the last frame. Until a first read
  #   finishes, the boards are blank too.
  # - **A final still coming in:** a sport's game may answer +settled+, false while what happened at
  #   the end hasn't all been read. Such a final keeps the board it is on, and its dwell starts once
  #   it is settled, or after {SETTLE_SECONDS}.
  # - **Scroll clock (C1-10):** the loop wakes every {SCROLL_SECONDS} and redraws, and the ticker
  #   moves one column per wake, so the text scrolls ten columns a second. Reads and rotation
  #   still follow their own times, not the wake-ups (ADR 0025).
  # - **Animations (C1-39):** while the display plays one, the loop also wakes for its next frame, so
  #   frames shorter than {SCROLL_SECONDS} aren't skipped. The ticker still moves by the clock.
  # - **Team animations (C1-40, ADR 0085):** with +animations+, {TeamAnimations} finds the events in
  #   the delayed read, plays them, and keeps an animating game on its board.
  # - **Unattended:** a Ruby error in drawing is not rescued; the process exits and its service
  #   manager restarts it (C1-07).
  #
  # @example
  #   loop = Scoreboard::MainLoop.new(feeds: [feed], display: display, picker: Scoreboard::GamePicker.new)
  #   loop.run
  class MainLoop
    # @return [Float] seconds between wake-ups, and so between draws: the ticker scrolls one
    #   column per wake. The same rate as `bin/fake_panels --demo ticker`.
    SCROLL_SECONDS = 0.1

    # @return [Float] the shortest sleep, however soon an animation's next frame is.
    MIN_SLEEP_SECONDS = 0.01

    # @return [Integer] the longest a final game is waited on to be settled.
    SETTLE_SECONDS = 30

    # @return [GameDisplay] draws the chosen games.
    attr_reader :display

    # @return [GamePicker] chooses the games to show.
    attr_reader :picker

    # @param feeds [Array<Feed>] where each sport's games come from.
    # @param display [GameDisplay, #show] draws the boards with +show(boards, step:)+, where +step+ is the ticker's scroll step.
    #   One that also has +frame_due_in+ is drawn again when that says an animation's next frame is due.
    # @param picker [GamePicker] chooses which games to show.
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
    #   Scoreboard::MainLoop.new(feeds: [feed], display: display, picker: picker, delay: 30)
    def initialize(feeds:, display:, picker:, clock: -> { Process.clock_gettime(Process::CLOCK_MONOTONIC) },
      logger: $stderr, delay: 0, spawner: BackgroundReader::THREAD, animations: nil)
      @animations = animations
      @display = display
      @picker = picker
      @clock = clock
      @readers = feeds.map { |feed| FeedReader.new(feed, clock: clock, logger: logger, delay: delay, spawner: spawner) }
      @finished_at = {}
      @final_at = {}
      @on_boards_last = []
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

    # One pass: let each feed start or take a read, draw the games the picker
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
      shown = @readers.flat_map { |reader| reader.games(now) }
      remember_finals(shown, now)
      boards = keep_unsettled(picker.boards(on_boards(shown, now), now: now), shown, now)
      boards = @animations.boards(shown, boards) if @animations
      @on_boards_last = boards.map { |game| game && GameKey.for(game) }
      display.show(boards, step: scroll_step(now))
      sleep_seconds
    end

    private

    # @return [Float] seconds until the next wake-up: the scroll's, or an animation's if sooner.
    def sleep_seconds
      due = display.frame_due_in if display.respond_to?(:frame_due_in)
      due ? due.clamp(MIN_SLEEP_SECONDS, SCROLL_SECONDS) : SCROLL_SECONDS
    end

    # How far the ticker has scrolled: one column per {SCROLL_SECONDS} since the first tick.
    #
    # @param now [Numeric] the current time.
    # @return [Integer] the scroll step, in columns. Rounded before the floor, so float error
    #   (3 × 0.1 comes out just under 0.3) can't cost a column.
    def scroll_step(now)
      ((now - @scroll_started_at) / SCROLL_SECONDS).round(6).floor
    end

    # Records when each final game was first shown final, and when its dwell started, which is then
    # unless it isn't settled. Forgets games no longer shown, so a rematch on a later day starts
    # afresh. With no delay this is the read's time.
    #
    # @param shown [Array<Object>] the games the boards are showing, from the delayed reads.
    # @param now [Numeric] the current time.
    # @return [void]
    def remember_finals(shown, now)
      finals = shown.select(&:final?)
      @final_at = finals.to_h { |game| [GameKey.for(game), @final_at.fetch(GameKey.for(game), now)] }
      @finished_at = finals.reject { |game| unsettled?(game, now) }
        .to_h { |game| [GameKey.for(game), @finished_at.fetch(GameKey.for(game), now)] }
    end

    # @param game [#final?] a game on the delayed reads.
    # @param now [Numeric] the current time.
    # @return [Boolean] true for a final still waited on to be settled.
    def unsettled?(game, now)
      game.final? && game.respond_to?(:settled) && !game.settled && now - @final_at.fetch(GameKey.for(game)) < SETTLE_SECONDS
    end

    # Puts each unsettled final back on the board it was on, so what is still coming has somewhere to
    # play. A favorite's game isn't moved off its board for it.
    #
    # @param boards [Array<Object>] the picker's games, board order.
    # @param shown [Array<Object>] the games on the delayed reads.
    # @param now [Numeric] the current time.
    # @return [Array<Object>] the boards.
    def keep_unsettled(boards, shown, now)
      shown.select { |game| unsettled?(game, now) && !leaves_boards?(game, now) }.each do |game|
        board = @on_boards_last.index(GameKey.for(game))
        next unless board && board < boards.size && !picker.favorites.playing?(boards[board])

        current = boards.index { |other| other.equal?(game) }
        boards = boards.dup
        boards[current] = boards[board] if current
        boards[board] = game
      end
      boards
    end

    # The games still in the rotation. A final game leaves once it has held its board for one dwell,
    # except the favorite's (C1-15): a favorite that wins or ties stays on its board after the final,
    # and one that loses leaves at once.
    #
    # @param shown [Array<Object>] the games on the delayed reads.
    # @param now [Numeric] the current time.
    # @return [Array<Object>] the games the picker may choose from.
    def on_boards(shown, now)
      shown.reject { |game| leaves_boards?(game, now) }
    end

    # @param game [#sport, #final?, #home_team, #away_team] a game on the delayed reads.
    # @param now [Numeric] the current time.
    # @return [Boolean] true when a final game is off the boards: the favorite's after a loss, and any
    #   other after one dwell from when it was first seen final.
    def leaves_boards?(game, now)
      return false unless game.final?
      return favorite_lost?(game) if picker.favorites.playing?(game)

      started = @finished_at[GameKey.for(game)]
      !started.nil? && now - started >= picker.dwell
    end

    # @param game [#sport, #home_team, #away_team] the favorite's game, final.
    # @return [Boolean] true when the other team outscored the favorite; false for a tie.
    def favorite_lost?(game)
      home, away = game.home_team, game.away_team
      favorite_side, other_side = picker.favorites.team?(game.sport, home.tri_code) ? [home, away] : [away, home]
      favorite_side.score < other_side.score
    end
  end
end
