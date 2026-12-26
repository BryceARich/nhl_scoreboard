# frozen_string_literal: true

require_relative "animation_overlay"
require_relative "board_grid"
require_relative "board_layout"
require_relative "bottom_line"
require_relative "game_key"
require_relative "stat_rotation"
require_relative "ticker"

module Scoreboard
  # Shows games on a matrix (ADR 0007): each game on its board in a {BoardGrid}, with each row of
  # boards getting its own {Ticker} under it. It picks each team's logo, lays the frame out, and swaps it
  # in. The fake panels and the main loop both draw through it, so a demo and a live game look the same.
  # How a board, its ticker text and the line under it look is up to each game's {Sport}.
  #
  # Each of a game's +ticker_items+ is queued on its row's band once and scrolls across it once, from the
  # right edge to the left, in its team's color, then is dropped (C1-10). Items follow one another: each
  # enters once the one before it has passed the right edge, with a space between. A game's items that are
  # already there when the game first appears are history: they aren't queued, unless +scroll_history+
  # says to replay them. An item with the +id+ of one seen before but other details has been corrected:
  # it scrolls again, marked as a {Ticker::Correction} (C1-93). One that leaves the game and comes back
  # unchanged doesn't.
  #
  # While a row's band has nothing scrolling on it, each of the row's games shows its sport's
  # {BottomLine} under its board. A line that takes turns, such as one stat after another, moves on every
  # few seconds ({StatRotation}, ADRs 0054 and 0060); one that holds still stops the turns, and they
  # resume at the next one after it. An item takes the whole row's band until its queue is empty.
  #
  # {#play} puts an animation over one board's block, its scoreboard and the band rows under it,
  # until it has played once; the other boards and bands carry on ({AnimationOverlay}). An item new to
  # a row's band waits while any board in the row is animating, so its text isn't hidden (ADR 0085).
  #
  # Without a grid, the games sit side by side in one row, as they did before the grid existed.
  #
  # @example
  #   grid = Scoreboard::BoardGrid.for_canvas(width: 128, height: 32)
  #   display = Scoreboard::GameDisplay.new(matrix, layout, Scoreboard::LogoLibrary.load,
  #     ticker: Scoreboard::Ticker.new(font), grid: grid)
  #   display.show([home_game, away_game], step: 12)
  class GameDisplay
    # @return [Matrix, FakeMatrix] the matrix to draw on.
    attr_reader :matrix

    # @return [BoardLayout, #draw] draws each board.
    attr_reader :layout

    # @return [Hash{String => PpmImage}] the logos by name, as {LogoLibrary.load} returns them.
    attr_reader :logos

    # @return [Ticker, nil] the ticker for each row's band, or nil for none.
    attr_reader :ticker

    # @return [BottomLine, nil] draws each game's line in an idle band, or nil to leave it empty.
    attr_reader :bottom_line

    # @return [StatRotation] says which turn each game's bottom line is at.
    attr_reader :stat_rotation

    # @return [BoardGrid, nil] where the boards sit, or nil to lay the games out in one row.
    attr_reader :grid

    # @return [AnimationOverlay] the animations playing over the boards.
    attr_reader :animations

    # @return [#play, nil] plays as each item that asks for a sound starts on its band, or nil for silence.
    attr_reader :sound

    # @param matrix [Matrix, FakeMatrix] the matrix to draw on.
    # @param layout [BoardLayout, #draw] draws each board; built with a font.
    # @param logos [Hash{String => PpmImage}] the logos by name.
    # @param ticker [Ticker, nil] the ticker; nil draws the boards with no bands.
    # @param grid [BoardGrid, nil] the board grid; nil lays the games out side by side.
    # @param scroll_history [Boolean] true to scroll a game's items from before it first appeared,
    #   too; for a demo, where they are all history.
    # @param bottom_line [BottomLine, nil] draws each game's line in an idle band; needs a +ticker+,
    #   which is what gives the boards their bands. nil leaves an idle band empty.
    # @param stat_rotation [StatRotation] times the move from one turn of a line to the next.
    # @param animations [AnimationOverlay] plays the animations {#play} is given.
    # @param clock [#call] returns the current time in seconds, monotonic; read once a frame and given to
    #   every board's layout, for one that moves.
    # @param sound [#play, nil] called once as each item that answers +sound?+ starts scrolling, so it
    #   follows the same (delayed) frames as the board (ADR 0070); needs a +ticker+. nil plays nothing.
    # @return [GameDisplay]
    # @example
    #   Scoreboard::GameDisplay.new(matrix, layout, logos, ticker: ticker, grid: grid)
    def initialize(matrix, layout, logos, ticker: nil, grid: nil, scroll_history: false, bottom_line: nil,
      stat_rotation: StatRotation.new, animations: AnimationOverlay.new, clock: AnimationOverlay::CLOCK, sound: nil)
      @animations = animations
      @clock = clock
      @matrix = matrix
      @layout = layout
      @logos = logos
      @ticker = ticker
      @grid = grid
      @scroll_history = scroll_history
      @bottom_line = bottom_line
      @stat_rotation = stat_rotation
      @sound = sound
      @known_games = Set.new
      @seen_items = {}
      @sounded = Set.new
      @queues = Hash.new { |hash, row| hash[row] = [] }
      @row_free_at = {}
    end

    # A display built the way every command builds one: the boards laid out with +font+, and a
    # ticker in the same font, with each game's bottom line in an idle band. Use it rather than wiring the
    # parts by hand, so they can't drift apart.
    #
    # @param matrix [Matrix, FakeMatrix] the matrix to draw on.
    # @param font [Font, BdfFont] the font for the boards and the ticker; either kind works.
    # @param logos [Hash{String => PpmImage}] the logos by name, from {LogoLibrary.load}.
    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams, by sport, as for {Ticker#initialize}.
    # @param grid [BoardGrid, nil] the board grid; nil lays the games out side by side.
    # @param scroll_history [Boolean] as for {#initialize}.
    # @param stat_seconds [Numeric] seconds each turn of a bottom line holds an idle band.
    # @param clock [#call] the layouts', the stat rotation's and the animations' clock, in seconds, monotonic.
    # @param sound [#play, nil] as for {#initialize}.
    # @return [GameDisplay] the display, ready to {#show} games.
    # @raise [ArgumentError] if +stat_seconds+ isn't positive.
    # @example
    #   display = Scoreboard::GameDisplay.for_font(matrix, font, logos, favorites: {nhl: "COL"}, grid: grid)
    def self.for_font(matrix, font, logos, favorites: {}, grid: nil, scroll_history: false,
      stat_seconds: StatRotation::DEFAULT_SECONDS, clock: AnimationOverlay::CLOCK, sound: nil)
      rotation = StatRotation.new(seconds: stat_seconds, clock: clock)
      new(matrix, BoardLayout.new(font), logos, ticker: Ticker.new(font, favorites: favorites),
        grid: grid, scroll_history: scroll_history, bottom_line: BottomLine.new(font), stat_rotation: rotation,
        animations: AnimationOverlay.new(clock: clock), clock: clock, sound: sound)
    end

    # Plays an animation once over a board's block, from the next {#show}. It takes the place of one
    # already playing there.
    #
    # @param animation [GifImage, nil] from {AnimationLibrary#find}; nil changes nothing.
    # @param board [Integer] the board's index, 0 for the first.
    # @return [void]
    # @raise [ArgumentError] if +board+ is negative or not an Integer, or isn't in the grid.
    # @example
    #   display.play(Scoreboard::AnimationLibrary.new.find(state.sport, "COL", "win"), board: 0)
    def play(animation, board: 0)
      on_grid = board.is_a?(Integer) && board >= 0 && (grid.nil? || board < grid.boards)
      raise ArgumentError, "no board #{board.inspect}" unless on_grid

      animations.play(animation, board: board)
    end

    # Notes that an item has had its sound, so the ticker doesn't play it again. An animation calls this
    # as it starts, after {EventSounds} played the sound.
    #
    # @param game [GameKey] the game.
    # @param id [Object] the item's +id+.
    # @return [nil]
    # @example
    #   display.sounded(GameKey.for(state), state.ticker_items.last.id)
    def sounded(game, id)
      @sounded.add([game, id])
      nil
    end

    # Plays the sound for one of a game's items, unless it has had it. The ticker calls this as the
    # item starts to scroll, unless its animation already sounded it ({#sounded}).
    #
    # @param game [GameKey] the game.
    # @param id [Object] the item's +id+.
    # @return [nil]
    # @example
    #   display.sound_for(GameKey.for(state), state.ticker_items.last.id)
    def sound_for(game, id)
      sound&.play if @sounded.add?([game, id])
      nil
    end

    # @param board [Integer] the board's index, 0 for the first.
    # @return [Boolean] true while the board has an animation that hasn't finished.
    # @example
    #   display.playing?(0) # => false
    def playing?(board)
      animations.playing?(board)
    end

    # When to call {#show} again for an animation's sake.
    #
    # @return [Float, nil] seconds until the next animation frame, or nil with none playing.
    # @example
    #   display.frame_due_in # => nil
    def frame_due_in
      animations.frame_due_in
    end

    # Draws the games on the offscreen canvas, each on its board, queues any ticker items new since the
    # last call on their row's band, and draws each row's queued items at their place, then swaps the
    # canvas onto the matrix.
    #
    # @param states [Array<#sport, nil>, #sport] the games, first board first; one state is one board.
    #   A nil leaves its board blank.
    # @param step [Integer] the scroll clock, in columns. The caller advances it, and it must never go back.
    # @return [Canvas, FakeCanvas] the canvas now showing.
    # @raise [ArgumentError] if there are more games than the grid has boards, or the grid is bigger than the canvas.
    # @example
    #   display.show(state, step: 4)
    def show(states, step: 0)
      states = [states] unless states.is_a?(Array)
      layout_grid = grid || BoardGrid.new(boards: [states.size, 1].max, columns: [states.size, 1].max)
      # One back buffer for the life of the display: swap_on_vsync hands back the free buffer, so each
      # frame reuses it. Creating a canvas per frame leaks one in the C library (it warns after 500).
      canvas = @back ||= matrix.offscreen_canvas
      check_fit!(layout_grid, states, canvas)
      canvas.fill(0, 0, 0)
      now = @clock.call
      states.each_with_index do |state, index|
        next unless state

        x, y = layout_grid.origin(index)
        layout.draw(canvas, state, home_logo: logo_for(state.sport, state.home_team), away_logo: logo_for(state.sport, state.away_team), x: x, y: y, now: now)
      end
      draw_tickers(canvas, states, layout_grid, step) if ticker
      animations.draw(canvas) { |board| layout_grid.origin(board) if board < layout_grid.boards }
      @back = matrix.swap_on_vsync(canvas)
      matrix.canvas
    end

    private

    # Queues new items and draws each row's queue. An item leaves its band's queue once its text has
    # left the band's left edge. A row with nothing queued shows its games' bottom lines.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param states [Array<#sport, nil>] the games, board order.
    # @param layout_grid [BoardGrid] the grid.
    # @param step [Integer] the scroll step.
    # @return [void]
    def draw_tickers(canvas, states, layout_grid, step)
      idle_rows = []
      layout_grid.rows.times do |row|
        band = layout_grid.ticker_band(row)
        unless layout_grid.boards_in_row(row).any? { |index| animations.playing?(index) }
          layout_grid.boards_in_row(row).each do |index|
            queue_new_items(canvas, row, band, states[index], step) if states[index]
          end
        end
        queue = @queues[row]
        queue.reject! { |entry| step - entry[:start] >= entry[:span] }
        idle_rows << row if queue.empty?
        queue.each do |entry|
          next if step < entry[:start]

          play_sound(entry)
          ticker.draw_once(canvas, entry[:item], step: step - entry[:start], x: band.x, top: band.top, width: band.width)
        end
      end
      draw_idle_bands(canvas, idle_rows, states, layout_grid)
    end

    # Plays a queued item's sound as it reaches its start step, unless its animation already did:
    # once per item, however many arrived in one read. Only items that answer +sound?+ make it, so a
    # correction stays silent.
    #
    # @param entry [Hash] a queued item.
    # @return [void]
    def play_sound(entry)
      item = entry[:item]
      sound_for(entry[:game], item.id) if item.respond_to?(:sound?) && item.sound?
    end

    # Draws each game's bottom line in the idle rows. The rotation is told about all the games whose line
    # takes turns at once, so the games in a row with an item, those whose line holds still and those off
    # the boards wait.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param rows [Array<Integer>] the rows whose bands are idle.
    # @param states [Array<#sport, nil>] the games, board order.
    # @param layout_grid [BoardGrid] the grid.
    # @return [void]
    def draw_idle_bands(canvas, rows, states, layout_grid)
      return unless bottom_line

      boards = rows.flat_map do |row|
        top = layout_grid.ticker_band(row).top
        layout_grid.boards_in_row(row).filter_map { |index| [states[index], layout_grid.origin(index).first, top] if states[index] }
      end
      rotating = boards.map(&:first).select { |state| bottom_line.rotates?(state) }
      positions = stat_rotation.positions(rotating.map { |state| GameKey.for(state) })
      boards.each do |state, x, top|
        bottom_line.draw(canvas, state, tick: positions.fetch(GameKey.for(state), 0), x: x, top: top)
      end
    end

    # Queues a game's ticker items that are new or corrected since they were last seen. The first time
    # a game appears they are history, unless {#initialize}'s +scroll_history+ is set.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas, to measure the items' text on.
    # @param row [Integer] the row the game sits in.
    # @param band [#x, #top, #width] the row's band, from {BoardGrid#ticker_band}.
    # @param state [#sport, #ticker_items] the game.
    # @param step [Integer] the scroll step the items are queued at.
    # @return [void]
    def queue_new_items(canvas, row, band, state, step)
      game = GameKey.for(state)
      new_game = @known_games.add?(game)
      state.ticker_items.group_by(&:id).each do |id, items|
        seen = @seen_items.fetch([game, id], [])
        fresh = items.uniq - seen
        next if fresh.empty?

        @seen_items[[game, id]] = items
        next if new_game && !@scroll_history

        corrected = !(seen - items).empty?
        fresh.each { |item| enqueue(canvas, row, band, game, corrected ? Ticker::Correction.new(item) : item, step) }
      end
    end

    # Starts an item on its row's band. It follows the one before it: it enters once that one's last
    # column has passed the right edge and a space's width has gone past behind it, so they read
    # one after another. Starts now when the band is free.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas, to measure the text on.
    # @param row [Integer] the row.
    # @param band [#x, #top, #width] the row's band.
    # @param game [GameKey] the item's game.
    # @param item [Object] the item.
    # @param step [Integer] the scroll step now.
    # @return [void]
    def enqueue(canvas, row, band, game, item, step)
      span = ticker.span(canvas, item, top: band.top, width: band.width)
      start = [step, @row_free_at.fetch(row, step)].max
      @queues[row] << {game: game, item: item, start: start, span: span}
      @row_free_at[row] = start + (span - band.width) + ticker.gap_width
    end

    # @param layout_grid [BoardGrid] the grid the boards sit in.
    # @param states [Array<#sport, nil>] the games to show.
    # @param canvas [Canvas, FakeCanvas] the back buffer, for its size.
    # @return [void]
    # @raise [ArgumentError] if the games outnumber the boards, or the grid is bigger than the canvas.
    def check_fit!(layout_grid, states, canvas)
      raise ArgumentError, "#{states.size} games don't fit #{layout_grid.boards} boards" if states.size > layout_grid.boards

      layout_grid.fit!(width: canvas.width, height: canvas.height)
    end

    # The logo for a team, or nil for a team with no logo, which the layout draws as a placeholder.
    #
    # @param sport [Sport] the team's sport.
    # @param team [#tri_code] the team.
    # @return [PpmImage, nil]
    def logo_for(sport, team)
      name = sport.logo_name(team.tri_code)
      name && logos[name]
    end
  end
end
