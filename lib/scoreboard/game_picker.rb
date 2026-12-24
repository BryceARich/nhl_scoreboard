# frozen_string_literal: true

require_relative "favorites"

module Scoreboard
  # Chooses the games for the boards (C1-06), for any number of boards: +board_count+ comes from the
  # board grid (see {BoardGrid}). The first boards are the favorite teams', one for each sport: while a
  # favorite plays today, its game takes a board, pre-game and final included, in the order the games
  # are given. The other boards rotate through the remaining games, each game holding its board for
  # +dwell+ seconds, and live games are preferred.
  #
  # With fewer boards than favorites playing (two sports, one board), the live favorite gets it
  # (C1-83). If both are live, or neither, they take turns.
  #
  # The rules, in order:
  # - **Games at or below the board count:** nothing rotates. Favorites come first, then live
  #   games, then the rest, and the order holds until a game's state changes.
  # - **More games than boards:** the boards show different games, never the same one twice. The
  #   rotation takes the live games when there are enough for the free boards, else live games
  #   first and then the rest.
  #
  # Games are duck-typed: anything that answers +sport+, +live?+, and +home_team+ and +away_team+ (each
  # with +tri_code+), as every {Sport}'s state does. The picker keeps no game data, only the
  # time the rotation started, so a game list that changes between calls still rotates.
  #
  # @example
  #   picker = Scoreboard::GamePicker.new(favorites: {nhl: "COL"}, dwell: 10, board_count: 2)
  #   picker.boards(games, now: Process.clock_gettime(Process::CLOCK_MONOTONIC)) # => [board1, board2]
  class GamePicker
    # @return [Integer] seconds each game holds its board in the rotation.
    DEFAULT_DWELL = 10

    # @return [Integer] the boards on a 128-column canvas (two 64-column units), the RESUME default.
    DEFAULT_BOARDS = 2

    # @return [Favorites] the favorite teams.
    attr_reader :favorites

    # @return [Numeric] seconds each game holds its board in the rotation.
    attr_reader :dwell

    # @return [Integer] how many games the panels show at once.
    attr_reader :board_count

    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams, by {Sport#key}.
    # @param dwell [Numeric] seconds each game holds its board in the rotation; must be positive.
    # @param board_count [Integer] how many games the panels show at once; must be a positive Integer.
    # @raise [ArgumentError] if +dwell+ isn't positive, or +board_count+ isn't a positive Integer.
    # @example
    #   Scoreboard::GamePicker.new(favorites: {nhl: "TOR"}, board_count: 3).board_count # => 3
    def initialize(favorites: {}, dwell: DEFAULT_DWELL, board_count: DEFAULT_BOARDS)
      raise ArgumentError, "dwell must be positive, got #{dwell.inspect}" unless dwell.is_a?(Numeric) && dwell.positive?
      raise ArgumentError, "board_count must be a positive Integer, got #{board_count.inspect}" unless board_count.is_a?(Integer) && board_count.positive?

      @favorites = Favorites.from(favorites)
      @dwell = dwell
      @board_count = board_count
      @rotation_started_at = nil
    end

    # The games to show now, first board first.
    #
    # @param games [Array<#live?, #home_team, #away_team>] today's games.
    # @param now [Numeric] the current time in seconds, on one clock for every call (such as
    #   +Process.clock_gettime(Process::CLOCK_MONOTONIC)+).
    # @return [Array<Object>] up to {#board_count} games, all different: none when +games+ is empty,
    #   and every game, in a fixed order, when there are no more games than boards.
    # @example
    #   picker.boards([], now: 0) # => []
    def boards(games, now:)
      return [] if games.empty?
      return ordered(games) if games.size <= board_count

      @rotation_started_at ||= now
      slot = ((now - @rotation_started_at) / dwell).floor
      favs = favorite_games(games)
      return turns(favs, slot) if favs.size > board_count

      free = board_count - favs.size
      pool = games.reject { |game| favs.any? { |fav| fav.equal?(game) } }
      shown = free.zero? ? [] : window(pool_for(pool, free), free, slot)
      [*favs, *shown]
    end

    private

    # @param games [Array<#sport, #home_team, #away_team>] today's games.
    # @return [Array<Object>] each sport's favorite's game, live or not, in the games' order.
    def favorite_games(games)
      games.select { |game| favorites.playing?(game) }.uniq { |game| game.sport.key }
    end

    # The boards when there are more favorites than boards: the live ones have them first, and
    # those level take turns.
    #
    # @param favs [Array<#live?>] the favorites' games.
    # @param slot [Integer] the rotation step.
    # @return [Array<Object>] {#board_count} of them.
    def turns(favs, slot)
      live, other = favs.partition(&:live?)
      return window(live, board_count, slot) if live.size > board_count
      return window(other, board_count, slot) if live.empty?

      live + window(other, board_count - live.size, slot)
    end

    # The fixed order for a day with no more games than boards: favorites, then live, then the rest.
    #
    # @param games [Array<#live?, #home_team, #away_team>] today's games.
    # @return [Array<Object>] every game, in that order, keeping the input order within each group.
    def ordered(games)
      favs = favorite_games(games)
      live, other = games.reject { |game| favs.any? { |fav| fav.equal?(game) } }.partition(&:live?)
      favs + live + other
    end

    # The games the free boards rotate through: the live ones when there are enough for every free
    # board, else all the live ones first and then the rest.
    #
    # @param pool [Array<#live?>] the games that aren't on the favorite's board.
    # @param free [Integer] how many boards rotate.
    # @return [Array<Object>] the rotation pool, live games first.
    def pool_for(pool, free)
      live = pool.select(&:live?)
      return live if live.size >= free

      rest = pool.reject { |game| live.any? { |l| l.equal?(game) } }
      live + rest
    end

    # The games on the free boards at this rotation step. Each step moves the window on by one
    # board's width, so every game gets a turn, and the window never holds the same game twice.
    #
    # @param pool [Array<Object>] the rotation pool, longer than +free+.
    # @param free [Integer] how many boards rotate.
    # @param slot [Integer] the rotation step.
    # @return [Array<Object>] +free+ different games.
    def window(pool, free, slot)
      start = (slot * free) % pool.size
      Array.new(free) { |i| pool[(start + i) % pool.size] }
    end
  end
end
