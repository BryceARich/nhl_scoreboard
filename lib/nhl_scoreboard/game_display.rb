# frozen_string_literal: true

require_relative "animation_overlay"
require_relative "board_grid"
require_relative "goal_ticker"
require_relative "scoreboard_layout"
require_relative "situation_line"
require_relative "stat_rotation"
require_relative "stats_line"
require_relative "team_logos"

module NhlScoreboard
  # Shows games on a matrix (ADR 0007): each game on its board in a {BoardGrid}, with each row of
  # boards getting its own goal ticker under it. It picks each team's logo, lays the frame out, and
  # swaps it in. The fake panels and the main loop both draw through it, so a demo and a live game
  # look the same.
  #
  # Each goal is queued on its row's band once and scrolls across it once, from the right edge to the
  # left, in its team's color, then is dropped (C1-10). Goals follow one another: each enters once the
  # one before it has passed the right edge, with a space between. A game's goals that are already there when
  # the game first appears are history: they aren't queued, unless +scroll_history+ says to replay them.
  #
  # While a row's band has no goal on it, it shows one team stat of each of the row's games under that
  # game's board ({StatsLine}), moving each game to its next stat every few seconds ({StatRotation},
  # ADRs 0054 and 0060). A goal takes the whole row's band until its queue is empty. A game with a
  # power play, short-handed play or an empty net shows that under its own board instead of a stat
  # ({SituationLine}, ADR 0063); its stats resume at the next one when it ends.
  #
  # {#play} puts an animation over one board's block, its scoreboard and the band rows under it,
  # until it has played once; the other boards and bands carry on ({AnimationOverlay}). A goal new to
  # a row's band waits while any board in the row is animating, so its text isn't hidden (ADR 0085).
  #
  # Without a grid, the games sit side by side in one row, as they did before the grid existed.
  #
  # @example
  #   grid = NhlScoreboard::BoardGrid.for_canvas(width: 128, height: 32)
  #   display = NhlScoreboard::GameDisplay.new(matrix, layout, NhlScoreboard::LogoLibrary.load,
  #     ticker: NhlScoreboard::GoalTicker.new(font), grid: grid)
  #   display.show([home_game, away_game], step: 12)
  class GameDisplay
    # @return [Matrix, FakeMatrix] the matrix to draw on.
    attr_reader :matrix

    # @return [ScoreboardLayout] the layout that draws each board.
    attr_reader :layout

    # @return [Hash{String => PpmImage}] the logos by name, as {LogoLibrary.load} returns them.
    attr_reader :logos

    # @return [GoalTicker, nil] the ticker for each row's band, or nil for none.
    attr_reader :ticker

    # @return [StatsLine, nil] draws a team stat in an idle band, or nil to leave it empty.
    attr_reader :stats_line

    # @return [StatRotation] says which stat each game's idle band shows.
    attr_reader :stat_rotation

    # @return [SituationLine, nil] draws a game's power play or empty net in place of its stats, or
    #   nil to leave the stats.
    attr_reader :situation_line

    # @return [BoardGrid, nil] where the boards sit, or nil to lay the games out in one row.
    attr_reader :grid

    # @return [AnimationOverlay] the animations playing over the boards.
    attr_reader :animations

    # @param matrix [Matrix, FakeMatrix] the matrix to draw on.
    # @param layout [ScoreboardLayout] the layout, built with a font.
    # @param logos [Hash{String => PpmImage}] the logos by name.
    # @param ticker [GoalTicker, nil] the goal ticker; nil draws the boards with no bands.
    # @param grid [BoardGrid, nil] the board grid; nil lays the games out side by side.
    # @param scroll_history [Boolean] true to scroll a game's goals from before it first appeared,
    #   too; for a demo, where the goals are all history.
    # @param stats_line [StatsLine, nil] draws each game's team stats in an idle band; needs a
    #   +ticker+, which is what gives the boards their bands. nil leaves an idle band empty.
    # @param stat_rotation [StatRotation] times the move from one stat to the next.
    # @param situation_line [SituationLine, nil] draws a game's power play or empty net in an idle
    #   band; needs a +ticker+, as +stats_line+ does. nil shows the stats through them.
    # @param animations [AnimationOverlay] plays the animations {#play} is given.
    # @return [GameDisplay]
    # @example
    #   NhlScoreboard::GameDisplay.new(matrix, layout, logos, ticker: ticker, grid: grid)
    def initialize(matrix, layout, logos, ticker: nil, grid: nil, scroll_history: false, stats_line: nil,
      stat_rotation: StatRotation.new, situation_line: nil, animations: AnimationOverlay.new)
      @animations = animations
      @matrix = matrix
      @layout = layout
      @logos = logos
      @ticker = ticker
      @grid = grid
      @scroll_history = scroll_history
      @stats_line = stats_line
      @stat_rotation = stat_rotation
      @situation_line = situation_line
      @known_games = Set.new
      @queued_goals = Set.new
      @queues = Hash.new { |hash, row| hash[row] = [] }
      @row_free_at = {}
    end

    # A display built the way every command builds one: the boards laid out with +font+, and a goal
    # ticker in the same font, in +favorite+'s colors for its goals, with team stats and
    # situations in an idle band. Use it rather than wiring the layout, ticker, band lines and
    # display by hand, so they can't drift apart.
    #
    # @param matrix [Matrix, FakeMatrix] the matrix to draw on.
    # @param font [Font, BdfFont] the font for the boards and the ticker; either kind works.
    # @param logos [Hash{String => PpmImage}] the logos by name, from {LogoLibrary.load}.
    # @param favorite [String, nil] the favorite team's code, whose goals read as a shout; nil for none.
    # @param grid [BoardGrid, nil] the board grid; nil lays the games out side by side.
    # @param scroll_history [Boolean] as for {#initialize}.
    # @param stat_seconds [Numeric] seconds each team stat holds an idle band.
    # @param clock [#call, nil] the stat rotation's and the animations' clock, in seconds; nil uses
    #   the monotonic clock.
    # @return [GameDisplay] the display, ready to {#show} games.
    # @raise [ArgumentError] if +stat_seconds+ isn't positive.
    # @example
    #   display = NhlScoreboard::GameDisplay.for_font(matrix, font, logos, favorite: "COL", grid: grid)
    def self.for_font(matrix, font, logos, favorite: nil, grid: nil, scroll_history: false,
      stat_seconds: StatRotation::DEFAULT_SECONDS, clock: nil)
      rotation = StatRotation.new(seconds: stat_seconds, **(clock ? {clock: clock} : {}))
      new(matrix, ScoreboardLayout.new(font), logos, ticker: GoalTicker.new(font, favorite: favorite),
        grid: grid, scroll_history: scroll_history, stats_line: StatsLine.new(font), stat_rotation: rotation,
        situation_line: SituationLine.new(font), animations: AnimationOverlay.new(**(clock ? {clock: clock} : {})))
    end

    # Plays an animation once over a board's block, from the next {#show}. It takes the place of one
    # already playing there.
    #
    # @param animation [GifImage, nil] from {AnimationLibrary#find}; nil changes nothing.
    # @param board [Integer] the board's index, 0 for the first.
    # @return [void]
    # @raise [ArgumentError] if +board+ is negative or not an Integer, or isn't in the grid.
    # @example
    #   display.play(NhlScoreboard::AnimationLibrary.new.find("COL", "goal"), board: 0)
    def play(animation, board: 0)
      on_grid = board.is_a?(Integer) && board >= 0 && (grid.nil? || board < grid.boards)
      raise ArgumentError, "no board #{board.inspect}" unless on_grid

      animations.play(animation, board: board)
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

    # Draws the games on the offscreen canvas, each on its board, queues any goals scored since the
    # last call on their row's band, and draws each row's queued goals at their place, then swaps the
    # canvas onto the matrix.
    #
    # @param states [Array<GameState, nil>, GameState] the games, first board first; one state is one board.
    #   A nil leaves its board blank.
    # @param step [Integer] the scroll clock, in columns. The caller advances it, and it must never go back.
    # @return [Canvas, FakeCanvas] the canvas now showing.
    # @raise [ArgumentError] if there are more games than the grid has boards, or the grid is bigger than the canvas.
    # @example
    #   display.show(NhlScoreboard::GameState.load("assets/demo_game.json"), step: 4)
    def show(states, step: 0)
      states = [states] unless states.is_a?(Array)
      layout_grid = grid || BoardGrid.new(boards: [states.size, 1].max, columns: [states.size, 1].max)
      # One back buffer for the life of the display: swap_on_vsync hands back the free buffer, so each
      # frame reuses it. Creating a canvas per frame leaks one in the C library (it warns after 500).
      canvas = @back ||= matrix.offscreen_canvas
      check_fit!(layout_grid, states, canvas)
      canvas.fill(0, 0, 0)
      states.each_with_index do |state, index|
        next unless state

        x, y = layout_grid.origin(index)
        layout.draw(canvas, state, home_logo: logo_for(state.home_team), away_logo: logo_for(state.away_team), x: x, y: y)
      end
      draw_tickers(canvas, states, layout_grid, step) if ticker
      animations.draw(canvas) { |board| layout_grid.origin(board) if board < layout_grid.boards }
      @back = matrix.swap_on_vsync(canvas)
      matrix.canvas
    end

    private

    # Queues new goals and draws each row's queue. A goal leaves its band's queue once its text has
    # left the band's left edge. A row with nothing queued shows its games' situations and team stats.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param states [Array<GameState>] the games, board order.
    # @param layout_grid [BoardGrid] the grid.
    # @param step [Integer] the scroll step.
    # @return [void]
    def draw_tickers(canvas, states, layout_grid, step)
      idle_rows = []
      layout_grid.rows.times do |row|
        band = layout_grid.ticker_band(row)
        unless layout_grid.boards_in_row(row).any? { |index| animations.playing?(index) }
          layout_grid.boards_in_row(row).each do |index|
            queue_new_goals(canvas, row, band, states[index], step) if states[index]
          end
        end
        queue = @queues[row]
        queue.reject! { |entry| step - entry[:start] >= entry[:span] }
        idle_rows << row if queue.empty?
        queue.each do |entry|
          ticker.draw_once(canvas, entry[:goal], step: step - entry[:start], x: band.x, top: band.top, width: band.width) if step >= entry[:start]
        end
      end
      draw_idle_bands(canvas, idle_rows, states, layout_grid)
    end

    # Draws under each game in the idle rows its situation, or a stat when it has none to show. The
    # rotation is told about all the games showing a stat at once, so the games in a row with a goal,
    # those with a situation and those off the boards wait.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param rows [Array<Integer>] the rows whose bands are idle.
    # @param states [Array<GameState>] the games, board order.
    # @param layout_grid [BoardGrid] the grid.
    # @return [void]
    def draw_idle_bands(canvas, rows, states, layout_grid)
      boards = rows.flat_map do |row|
        top = layout_grid.ticker_band(row).top
        layout_grid.boards_in_row(row).filter_map { |index| [states[index], layout_grid.origin(index).first, top] if states[index] }
      end
      special, plain = boards.partition { |state, _x, _top| situation_line&.shows?(state) }
      special.each { |state, x, top| situation_line.draw(canvas, state, x: x, top: top) }
      draw_stats(canvas, plain) if stats_line
    end

    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param boards [Array<Array(GameState, Integer, Integer)>] each game with its board's left
    #   column and its band's top row.
    # @return [void]
    def draw_stats(canvas, boards)
      positions = stat_rotation.positions(boards.map { |state, _x, _top| key(state) })
      boards.each do |state, x, top|
        stats_line.draw(canvas, state, tick: positions.fetch(key(state)), x: x, top: top)
      end
    end

    # @param state [GameState] a game.
    # @return [Array<String>] its identity across frames: the two teams' codes.
    def key(state)
      [state.home_team.tri_code, state.away_team.tri_code]
    end

    # Queues a game's goals that aren't queued yet. The first time a game appears its goals are
    # history, unless {#initialize}'s +scroll_history+ is set.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas, to measure the goals' text on.
    # @param row [Integer] the row the game sits in.
    # @param band [#x, #top, #width] the row's band, from {BoardGrid#ticker_band}.
    # @param state [GameState] the game.
    # @param step [Integer] the scroll step the goal is queued at.
    # @return [void]
    def queue_new_goals(canvas, row, band, state, step)
      game = key(state)
      new_game = @known_games.add?(game)
      state.goals.each do |goal|
        next unless @queued_goals.add?([game, goal.tri_code, goal.period, goal.clock, goal.scorer])
        next if new_game && !@scroll_history

        enqueue(canvas, row, band, goal, step)
      end
    end

    # Starts a goal on its row's band. It follows the goal before it: it enters once that goal's last
    # column has passed the right edge and a space's width has gone past behind it, so the goals read
    # one after another. Starts now when the band is free.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas, to measure the text on.
    # @param row [Integer] the row.
    # @param band [#x, #top, #width] the row's band.
    # @param goal [GameState::Goal] the goal.
    # @param step [Integer] the scroll step now.
    # @return [void]
    def enqueue(canvas, row, band, goal, step)
      span = ticker.span(canvas, goal, top: band.top, width: band.width)
      start = [step, @row_free_at.fetch(row, step)].max
      @queues[row] << {goal: goal, start: start, span: span}
      @row_free_at[row] = start + (span - band.width) + ticker.gap_width
    end

    # @param layout_grid [BoardGrid] the grid the boards sit in.
    # @param states [Array<GameState>] the games to show.
    # @param canvas [Canvas, FakeCanvas] the back buffer, for its size.
    # @return [void]
    # @raise [ArgumentError] if the games outnumber the boards, or the grid is bigger than the canvas.
    def check_fit!(layout_grid, states, canvas)
      raise ArgumentError, "#{states.size} games don't fit #{layout_grid.boards} boards" if states.size > layout_grid.boards

      layout_grid.fit!(width: canvas.width, height: canvas.height)
    end

    # The logo for a team, or nil for a team with no logo, which the layout draws as a placeholder.
    #
    # @param team [GameState::Team] the team.
    # @return [PpmImage, nil]
    def logo_for(team)
      name = TeamLogos.name_for(team.tri_code)
      name && logos[name]
    end
  end
end
