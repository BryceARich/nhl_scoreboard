# frozen_string_literal: true

require_relative "animation_library"
require_relative "animation_overlay"
require_relative "error"

module Scoreboard
  # Plays team animations one after another on the first board, with no game and no live event, so
  # the maintainer can check each team's art on the panels (`bin/play_animation`). It draws and
  # plays through {GameDisplay#play}, the path a live game uses, and shows a scoreboard between
  # animations, or a blank board for a sport with no scoreboard to show yet. It stops cleanly on
  # Ctrl-C and leaves the boards blank.
  #
  # @example
  #   entries = Scoreboard::AnimationTour.plan(library, state.sport, team: "col")
  #   Scoreboard::AnimationTour.new(display: display, library: library, state: state).run(entries)
  class AnimationTour
    # @return [Float] seconds of scoreboard between two animations unless told otherwise.
    DEFAULT_PAUSE = 2.0

    # @return [Float] the longest wait between two draws, as in the main loop's tick.
    TICK = 0.1

    # One animation to play.
    Entry = Struct.new(:tri_code, :event)

    # What to play, checked before anything draws.
    #
    # @param library [AnimationLibrary] the animations to look in.
    # @param sport [Sport] the teams' sport.
    # @param team [String, nil] a team's code, any case; nil with +all+.
    # @param event [String, nil] one of {Sport#events}; nil for all of them.
    # @param all [Boolean] true for every team.
    # @return [Array<Entry>] in play order. With +all+, a team without a file is skipped, and no
    #   file is read until it plays.
    # @raise [Error] for an unknown team or event, a file that's missing, or a bad mix of arguments;
    #   the message lists what's valid.
    # @example
    #   Scoreboard::AnimationTour.plan(library, state.sport, team: "COL", event: "win")
    def self.plan(library, sport, team: nil, event: nil, all: false)
      raise Error, "give a team, or --all, not both" if all && team
      raise Error, "give a team, such as COL, or --all" if !all && team.nil?
      raise Error, "no event #{event.inspect}; the events are #{sport.events.join(", ")}" if event && !sport.events.include?(event)

      events = event ? [event] : sport.events
      if all
        return sport.team_codes.product(events).map { |tri, ev| Entry.new(tri, ev) }
            .select { |entry| library.exist?(sport, entry.tri_code, entry.event) }
      end

      tri = team.upcase
      raise Error, "no team #{team.inspect}; the teams are #{sport.team_codes.join(", ")}" unless sport.logo_name(tri)

      events.map do |ev|
        raise Error, "no #{ev} animation file for #{tri}" unless library.find(sport, tri, ev)

        Entry.new(tri, ev)
      end
    end

    # @param display [GameDisplay] draws the boards; animations play through its +play+.
    # @param library [AnimationLibrary] where the animations come from.
    # @param state [#sport, #home_team, #with, nil] the scoreboard shown between animations; its home team becomes the
    #   team being checked. nil leaves the boards blank between them, and needs +sport+.
    # @param sport [Sport, #key] the sport the entries were planned for.
    # @param pause [Numeric] seconds of scoreboard between animations.
    # @param out [IO, #puts] where each animation's label is printed.
    # @param clock [#call] seconds, monotonic; the same clock the display was built with.
    # @param sleeper [#call] waits the given seconds.
    # @param publish [#call, nil] given each canvas drawn, such as a preview server's publish.
    # @raise [ArgumentError] if +pause+ is negative, or there is neither a +state+ nor a +sport+.
    # @example
    #   Scoreboard::AnimationTour.new(display: display, library: library, state: state, pause: 1)
    def initialize(display:, library:, state: nil, sport: state&.sport, pause: DEFAULT_PAUSE, out: $stdout,
      clock: AnimationOverlay::CLOCK, sleeper: ->(seconds) { sleep(seconds) }, publish: nil)
      raise ArgumentError, "pause can't be negative" if pause.negative?
      raise ArgumentError, "give a state or a sport" unless sport

      @display = display
      @library = library
      @state = state
      @sport = sport
      @pause = pause
      @out = out
      @clock = clock
      @sleeper = sleeper
      @publish = publish
    end

    # Plays each entry in turn, with the pause after each but the last (or after every one, in a
    # loop). Ctrl-C stops it and blanks the boards.
    #
    # @param entries [Array<Entry>] from {.plan}.
    # @param repeat [Boolean] true to go round the entries until interrupted.
    # @return [void]
    # @example
    #   tour.run(entries, repeat: true)
    def run(entries, repeat: false)
      return if entries.empty?

      begin
        loop do
          entries.each_with_index do |entry, index|
            play(entry, "#{index + 1} of #{entries.size}")
            rest(entry) if repeat || index < entries.size - 1
          end
          break unless repeat
        end
      rescue Interrupt
        @out.puts "stopped"
      ensure
        blank
      end
    end

    private

    # Plays one animation through the display and waits for it to end.
    #
    # @param entry [Entry] what to play.
    # @param position [String] such as "2 of 4", for the label.
    # @return [void]
    def play(entry, position)
      @out.puts "#{entry.tri_code} #{entry.event} (#{position})"
      @display.play(@library.find(@sport, entry.tri_code, entry.event), board: 0)
      draw(entry)
      while @display.animations.playing?(0)
        @sleeper.call((@display.frame_due_in || TICK).clamp(0.01, TICK))
        draw(entry)
      end
    end

    # Shows the scoreboard for the pause.
    #
    # @param entry [Entry] the team whose scoreboard shows.
    # @return [void]
    def rest(entry)
      until_time = @clock.call + @pause
      loop do
        draw(entry)
        remaining = until_time - @clock.call
        break if remaining <= 0

        @sleeper.call([remaining, TICK].min)
      end
    end

    # @param entry [Entry] the team whose scoreboard is under the animation.
    # @return [void]
    def draw(entry)
      canvas = @display.show(scoreboards(entry))
      @publish&.call(canvas)
    end

    # @param entry [Entry] the team being checked.
    # @return [Array] the games to draw: the one scoreboard, or none without a state.
    def scoreboards(entry)
      return [] unless @state

      home = @state.home_team.dup.tap { |team| team.tri_code = entry.tri_code }
      [@state.with(home_team: home)]
    end

    # Leaves the boards black.
    #
    # @return [void]
    def blank
      @display.animations.clear
      @publish&.call(@display.show([]))
    end
  end
end
