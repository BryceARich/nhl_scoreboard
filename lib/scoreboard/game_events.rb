# frozen_string_literal: true

require_relative "favorites"
require_relative "game_key"

module Scoreboard
  # Finds the events that get a team animation (C1-40, ADR 0085) by comparing each read of the games
  # with the one before. What counts as an event is the sport's ({Sport#new_event_rules}); the rules
  # here hold for every sport (ADR 0159):
  #
  # - **The first read is history.** A game's first read on a board sets what to compare with and gives no
  #   events, so nothing replays after a restart mid-game.
  # - **Each event plays once.** A change with an id is dropped if that id was in an earlier read, even one
  #   that gave no event, so something that drops out of the feed and comes back isn't new.
  # - **Nothing plays for the team playing against a favorite.**
  # - **A game off the boards waits.** What a read is compared with is the last one that had the game on a
  #   board, so a game that was away gets its events, all at once, the first time it is back. Going back to
  #   the boards with nothing changed gives none.
  #
  # @example
  #   events = Scoreboard::GameEvents.new
  #   events.call([before]) # => []
  #   events.call([after]).map(&:name)
  class GameEvents
    # One event: +game+ is the game's {GameKey}, +sport+ its {Sport}, +tri_code+ the team whose animation
    # it is, and +name+ one of {Sport#events}.
    Event = Struct.new(:game, :sport, :tri_code, :name, :item_id, :sound)

    # One thing a sport's rules found since the last read: the team, the event's name, and an +id+ that
    # stays the same from read to read. The id is nil for a change that can happen again.
    Change = Struct.new(:tri_code, :name, :id, :sound)

    # What is kept of a game: its sport's rules, and the ids seen so far.
    Seen = Struct.new(:rules, :ids)

    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams, by sport. In their games
    #   nothing plays for the other team; every other game plays for both.
    # @example
    #   Scoreboard::GameEvents.new(favorites: {nhl: "COL"})
    def initialize(favorites: {})
      @favorites = Favorites.from(favorites)
      @seen = {}
    end

    # The events since the last call, game by game, each game's in the order to play them. Only the
    # games on a board are compared; the others wait, and their changes come with the first call
    # that has them on a board.
    #
    # @param games [Array<#sport, #home_team, #away_team>] every game of the read, on a board or not.
    # @param on_boards [Array<GameKey>] the {GameKey} of each game that is on a board; all by default.
    # @return [Array<Event>]
    # @example
    #   events.call(games, on_boards: [Scoreboard::GameKey.for(games.first)])
    def call(games, on_boards: nil)
      keys = games.map { |game| GameKey.for(game) }
      on_boards ||= keys
      events = games.zip(keys).flat_map do |game, key|
        on_boards.include?(key) ? events_for(key, game) : []
      end
      @seen.select! { |key, _| keys.include?(key) }
      events
    end

    private

    # Updates what was seen of one game.
    #
    # @return [Array<Event>] what to play; none for the game's first read.
    def events_for(key, game)
      first = !@seen.key?(key)
      seen = @seen[key] ||= Seen.new(game.sport.new_event_rules, Set.new)
      fresh = seen.rules.changes(game).reject { |change| change.id && seen.ids.include?(change.id) }
      seen.ids.merge(seen.rules.ids(game))
      return [] if first

      fresh.select { |change| wanted?(game, change) }.map { |change| Event.new(key, game.sport, change.tri_code, change.name, change.id, change.sound) }
    end

    # @return [Boolean] false for the team playing against the favorite.
    def wanted?(game, change)
      !@favorites.playing?(game) || @favorites.team?(game.sport, change.tri_code)
    end
  end
end
