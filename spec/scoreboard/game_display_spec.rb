# frozen_string_literal: true

require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::GameDisplay do
  let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1)) }
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:logos) { Scoreboard::LogoLibrary.load }
  let(:display) { described_class.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos) }

  def state(home:, away:)
    Scoreboard::NHL::GameState.new(
      phase: :regulation, period: 1, period_type: :regulation, clock: "12:34",
      home_team: Scoreboard::NHL::GameState::Team.new(tri_code: home, score: 1),
      away_team: Scoreboard::NHL::GameState::Team.new(tri_code: away, score: 0),
      goals: []
    )
  end

  it "shows the state on the matrix, with each team's logo in its slot" do
    shown = display.show(state(home: "COL", away: "CHI"))
    expect(shown.pixel(44, 2)).to eq(logos.fetch("avalanche").pixel(0, 0))
    expect(shown.pixel(0, 2)).to eq(logos.fetch("blackhawks").pixel(0, 0))
  end

  it "reuses one back buffer across frames instead of creating a canvas each time" do
    allow(matrix).to receive(:offscreen_canvas).and_call_original
    3.times { |frame| display.show(state(home: "COL", away: "CHI"), step: frame) }

    expect(matrix).to have_received(:offscreen_canvas).once
  end

  it "shows a different state with a different logo, from the same display" do
    display.show(state(home: "COL", away: "CHI"))
    shown = display.show(state(home: "VGK", away: "CHI"))
    expect(shown.pixel(44, 2)).to eq(logos.fetch("goldenknights").pixel(0, 0))
  end

  it "draws the goal ticker in the band under the boards" do
    ticker = Scoreboard::Ticker.new(font)
    goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
    wide = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2))
    grid = Scoreboard::BoardGrid.new(boards: 2, columns: 2)
    shown_display = described_class.new(wide, Scoreboard::NHL::ScoreboardLayout.new(font), logos, ticker: ticker, grid: grid, scroll_history: true)
    lit = state(home: "COL", away: "CHI").with(goals: [goal])
    shown_display.show(lit, step: 10) # the goal is queued at step 10
    shown = shown_display.show(lit, step: 50) # and has scrolled 40 columns in by step 50
    color = Scoreboard::NHL::TeamColors.rgb_for("CHI")
    right = (64...128).flat_map { |x| (0...32).map { |y| shown.pixel(x, y) } }
    expect(right).to include(color)
    expect(shown.pixel(44, 2)).to eq(logos.fetch("avalanche").pixel(0, 0))
  end

  it "lays a second game out on the next board, 64 columns to the right" do
    wide = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2))
    two = described_class.new(wide, Scoreboard::NHL::ScoreboardLayout.new(font), logos)
    shown = two.show([state(home: "COL", away: "CHI"), state(home: "VGK", away: "CHI")])
    expect(shown.pixel(44, 2)).to eq(logos.fetch("avalanche").pixel(0, 0))
    expect(shown.pixel(108, 2)).to eq(logos.fetch("goldenknights").pixel(0, 0))
  end

  it "leaves a nil board blank" do
    wide = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2))
    two = described_class.new(wide, Scoreboard::NHL::ScoreboardLayout.new(font), logos)
    shown = two.show([nil, state(home: "VGK", away: "CHI")])
    expect((0...64).flat_map { |x| (0...32).map { |y| shown.pixel(x, y) } }.uniq).to eq([[0, 0, 0]])
    expect(shown.pixel(108, 2)).to eq(logos.fetch("goldenknights").pixel(0, 0))
  end

  it "draws a placeholder for a team code that has no logo" do
    shown = display.show(state(home: "XYZ", away: "CHI"))
    expect(shown.pixel(44, 2)).to eq([90, 90, 90])
  end

  it "gives each row of boards its own ticker, from that row's games only" do
    ticker = Scoreboard::Ticker.new(font)
    grid = Scoreboard::BoardGrid.new(boards: 3, columns: 2)
    tall = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 2))
    goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
    games = [state(home: "COL", away: "CHI"), state(home: "VGK", away: "CHI"), state(home: "TOR", away: "BOS")]
    display = described_class.new(tall, Scoreboard::NHL::ScoreboardLayout.new(font), logos, ticker: ticker, grid: grid, scroll_history: true)
    display.show(games, step: 20)
    games[2] = games[2].with(goals: [goal])
    display.show(games, step: 20) # the goal is queued here, at step 20
    shown = display.show(games, step: 60) # so at step 60 it has scrolled 40 columns in
    top_band = (0...128).flat_map { |x| (24...32).map { |y| shown.pixel(x, y) } }
    bottom_band = (0...64).flat_map { |x| (56...64).map { |y| shown.pixel(x, y) } }
    expect(top_band.uniq).to eq([[0, 0, 0]])
    expect(bottom_band).to include(Scoreboard::NHL::TeamColors.rgb_for("CHI"))
  end

  it "keeps a short row's ticker to that row, so text never reaches the empty cells" do
    ticker = Scoreboard::Ticker.new(font)
    grid = Scoreboard::BoardGrid.new(boards: 3, columns: 2)
    tall = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 2))
    goal = Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL")
    lone = state(home: "TOR", away: "BOS")
    display = described_class.new(tall, Scoreboard::NHL::ScoreboardLayout.new(font), logos, ticker: ticker, grid: grid, scroll_history: true)
    games = [state(home: "COL", away: "CHI"), state(home: "VGK", away: "CHI"), lone]
    display.show(games, step: 0)
    games[2] = lone.with(goals: [goal])
    (0..200).step(10).each do |step|
      shown = display.show(games, step: step)
      empty_cells = (64...128).flat_map { |x| (56...64).map { |y| shown.pixel(x, y) } }
      expect(empty_cells.uniq).to eq([[0, 0, 0]])
    end
  end

  describe "the goal queue (C1-10)" do
    let(:ticker) { Scoreboard::Ticker.new(font) }
    let(:wide_matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2)) }
    let(:grid) { Scoreboard::BoardGrid.new(boards: 2, columns: 2) }
    let(:chi_goal) { Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "ILL") }
    let(:col_goal) { Scoreboard::NHL::GameState::Goal.new(tri_code: "COL", period: 2, clock: "03:00", scorer: "Rantanen") }
    let(:plain) { state(home: "COL", away: "CHI") }

    def queue_display
      described_class.new(wide_matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos, ticker: ticker, grid: grid)
    end

    # Every color lit in the band under the boards, across the top row of the canvas.
    def band_colors(shown)
      (0...128).flat_map { |x| (24...32).map { |y| shown.pixel(x, y) } }.uniq
    end

    it "doesn't scroll goals a game already had when it first appeared" do
      display = queue_display
      display.show(plain.with(goals: [chi_goal]), step: 0)
      expect(band_colors(display.show(plain.with(goals: [chi_goal]), step: 30))).to eq([[0, 0, 0]])
    end

    it "scrolls a goal scored later once, then drops it after it has left the band" do
      display = queue_display
      display.show(plain, step: 0)
      display.show(plain.with(goals: [chi_goal]), step: 0)
      expect(band_colors(display.show(plain.with(goals: [chi_goal]), step: 20))).to include(Scoreboard::NHL::TeamColors.rgb_for("CHI"))
      expect(band_colors(display.show(plain.with(goals: [chi_goal]), step: 1000))).to eq([[0, 0, 0]])
    end

    it "starts the next goal once the last one's text and a space have passed the right edge" do
      display = queue_display
      display.show(plain, step: 0)
      both = plain.with(goals: [chi_goal, col_goal])
      display.show(both, step: 0)
      canvas = Scoreboard::FakeCanvas.new(width: 128, height: 32)
      start = ticker.advance(canvas, chi_goal, top: 24) + ticker.gap_width
      col = Scoreboard::NHL::TeamColors.rgb_for("COL")
      expect(band_colors(display.show(both, step: start - 1))).not_to include(col)
      expect(band_colors(display.show(both, step: start + 20))).to include(col)
    end
  end

  it "fails clearly when there are more games than boards" do
    grid = Scoreboard::BoardGrid.new(boards: 1, columns: 1)
    expect { described_class.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos, grid: grid).show([state(home: "COL", away: "CHI"), state(home: "VGK", away: "CHI")]) }
      .to raise_error(ArgumentError, /2 games don't fit 1 boards/)
  end

  it "fails clearly when the grid is bigger than the panels" do
    grid = Scoreboard::BoardGrid.new(boards: 7, columns: 4)
    expect { described_class.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos, grid: grid).show([state(home: "COL", away: "CHI")]) }
      .to raise_error(ArgumentError, /doesn't fit/)
  end

  describe ".for_font" do
    it "lays the boards out with the font and draws the ticker in it, in the favorite's colors" do
      grid = Scoreboard::BoardGrid.new(boards: 1, columns: 1)
      built = described_class.for_font(matrix, font, logos, favorites: {nhl: "COL"}, grid: grid)

      expect(built.layout.for_sport(Scoreboard::NHL::SPORT)).to be_a(Scoreboard::NHL::ScoreboardLayout)
      expect(built.layout.font).to equal(font)
      expect(built.ticker.font).to equal(font)
      expect(built.ticker.favorites.code_for(Scoreboard::NHL::SPORT)).to eq("COL")
      expect(built.grid).to equal(grid)
    end

    it "draws the same frame as a display wired by hand" do
      grid = Scoreboard::BoardGrid.new(boards: 1, columns: 1)
      by_hand = described_class.new(matrix, Scoreboard::NHL::ScoreboardLayout.new(font), logos,
        ticker: Scoreboard::Ticker.new(font, favorites: {nhl: "COL"}), grid: grid)
      built = described_class.for_font(matrix, font, logos, favorites: {nhl: "COL"}, grid: grid)

      expect(built.show(state(home: "COL", away: "CHI")).pixel(0, 2)).to eq(by_hand.show(state(home: "COL", away: "CHI")).pixel(0, 2))
    end
  end
end
