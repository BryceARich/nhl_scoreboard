# frozen_string_literal: true

require_relative "animation_library"
require_relative "game_events"

module NhlScoreboard
  # Plays team animations for the events in the games on the boards (C1-40, ADR 0085). The main loop
  # asks it, before each draw, which game goes on which board.
  #
  # An event plays on its game's block. A game's events play one after another, so an overtime goal
  # plays before the win. A game off the boards is left alone: what changed while it was away plays
  # the first time it is back on one (see {GameEvents}), just before its new goals scroll on the
  # ticker. While a game has an animation playing or waiting it keeps its board, though the rotation
  # or a final game's dwell would move it off. An event with no animation file changes nothing. With
  # a favorite team, nothing plays for the team playing against it.
  #
  # The games are the delayed reads the boards show, so animations follow `--delay`.
  #
  # @example
  #   animations = NhlScoreboard::TeamAnimations.new(display: display, board_count: 2)
  #   display.show(animations.boards(games, picked))
  class TeamAnimations
    # @param display [GameDisplay, #play, #playing?] plays an animation on a board.
    # @param board_count [Integer] how many boards there are.
    # @param library [AnimationLibrary, #find] the teams' animations.
    # @param favorite [String, nil] the favorite team's tri-code; ignored when +events+ is given.
    # @param events [GameEvents, #call] finds the events in each read.
    # @example
    #   NhlScoreboard::TeamAnimations.new(display: display, board_count: 4, favorite: "COL")
    def initialize(display:, board_count:, favorite: nil, library: AnimationLibrary.new, events: GameEvents.new(favorite: favorite))
      @display = display
      @board_count = board_count
      @library = library
      @events = events
      @waiting = {}
      @playing = {}
      @shown = []
    end

    # Takes in a read, starts any animation due, and says what to put on the boards. Call it once
    # before each {GameDisplay#show}.
    #
    # @param games [Array<GameState>] every game of the read the boards show.
    # @param picked [Array<GameState>] the games the picker chose, board order.
    # @return [Array<GameState, nil>] the boards to show: +picked+, with each animating game on its
    #   board. A nil is a blank board, left so that an animating game doesn't move.
    # @example
    #   animations.boards(games, picked) # => picked, when nothing is animating
    def boards(games, picked)
      on_boards = @shown.compact + picked.map { |game| GameEvents.key(game) }
      queue(@events.call(games, on_boards: on_boards))
      @playing.delete_if { |board, _| !@display.playing?(board) }
      by_key = games.to_h { |game| [GameEvents.key(game), game] }
      @waiting.delete_if { |key, waiting| waiting.empty? || !by_key.key?(key) }

      held = held_boards(picked)
      arranged = arrange(picked, held, by_key)
      start(held)
      @shown = arranged.map { |game| game && GameEvents.key(game) }
      arranged
    end

    private

    # Keeps each event's animation, if there is one. Its game is on a board, or about to be.
    def queue(events)
      events.each do |event|
        animation = @library.find(event.tri_code, event.name)
        (@waiting[event.game] ||= []) << animation if animation
      end
    end

    # The board each animating game keeps: the one it's playing on, else the one it had on the last
    # frame, else the one the picker gave it. A game with no board left loses its animations.
    #
    # @return [Hash{Array<String> => Integer}] board by game.
    def held_boards(picked)
      held = @playing.invert
      @waiting.keys.each do |key|
        next if held.key?(key)

        board = @shown.index(key) || picked.index { |game| GameEvents.key(game) == key }
        if board && board < @board_count && !held.value?(board)
          held[key] = board
        else
          @waiting.delete(key)
        end
      end
      held
    end

    def arrange(picked, held, by_key)
      arranged = picked.dup
      held.each do |key, board|
        game = by_key[key]
        next unless game

        current = arranged.index { |other| other && GameEvents.key(other) == key }
        arranged[current] = arranged[board] if current
        arranged[board] = game
      end
      arranged.pop while !arranged.empty? && arranged.last.nil?
      arranged
    end

    def start(held)
      held.each do |key, board|
        next if @playing.key?(board) || !@waiting.key?(key)

        @display.play(@waiting[key].shift, board: board)
        @playing[board] = key
      end
    end
  end
end
