# frozen_string_literal: true

require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::Ticker do
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:ticker) { described_class.new(font) }
  let(:canvas) { Scoreboard::FakeCanvas.new(width: 128, height: 32) }

  def goal(tri_code: "COL", scorer: "ILL", clock: "12:34", period: 1)
    Scoreboard::NHL::GameState::Goal.new(tri_code: tri_code, period: period, clock: clock, scorer: scorer)
  end

  # Every lit pixel on the canvas, as [x, y, rgb].
  def lit_pixels(canvas)
    (0...canvas.width).flat_map do |x|
      (0...canvas.height).filter_map do |y|
        rgb = canvas.pixel(x, y)
        [x, y, rgb] if rgb.any?(&:positive?)
      end
    end
  end

  it "draws nothing for a nil goal" do
    ticker.draw(canvas, nil, step: 10)
    expect(lit_pixels(canvas)).to be_empty
  end

  it "keeps the text inside the band below the boards" do
    ticker.draw(canvas, goal, step: 10)
    rows = lit_pixels(canvas).map { |_, y, _| y }
    expect(rows.min).to be >= Scoreboard::Ticker::DEFAULT_TOP
    expect(rows.max).to be < Scoreboard::Ticker::DEFAULT_TOP + Scoreboard::Ticker::DEFAULT_HEIGHT
  end

  it "draws the goal in the scoring team's color" do
    ticker.draw(canvas, goal(tri_code: "CHI"), step: 10)
    colors = lit_pixels(canvas).map(&:last).uniq
    expect(colors).to eq([Scoreboard::NHL::TeamColors.rgb_for("CHI")])
  end

  it "enters from the right edge, so nothing shows before the first step" do
    ticker.draw(canvas, goal, step: 0)
    expect(lit_pixels(canvas)).to be_empty
  end

  it "scrolls one column per step" do
    ticker.draw(canvas, goal, step: 10)
    first = lit_pixels(canvas)
    canvas.clear
    ticker.draw(canvas, goal, step: 11)
    second = lit_pixels(canvas)
    expect(first).not_to be_empty
    # The text runs past the right edge, so compare only the columns both frames show.
    expect(second.map { |x, y, rgb| [x + 1, y, rgb] }.select { |x, _, _| x < 128 }).to eq(first.select { |x, _, _| x < 128 })
  end

  it "runs the text across the whole canvas width, so it can cross a board edge" do
    ticker.draw(canvas, goal, step: 10)
    expect(lit_pixels(canvas).map(&:first).max).to be <= 127
    canvas.clear
    ticker.draw(canvas, goal, step: 70)
    expect(lit_pixels(canvas).map(&:first).min).to be < 64
  end

  it "describes the goal by team, scorer, clock and period" do
    expect(ticker.text_for(goal(tri_code: "COL", scorer: "MacKinnon", clock: "03:21", period: 2))).to eq("Goal (COL) MacKinnon 03:21 P2")
  end

  it "shouts the favorite team's goal by its team name" do
    favorite = described_class.new(font, favorites: {nhl: "col"})
    expect(favorite.text_for(goal(tri_code: "COL", scorer: "MacKinnon"))).to eq("AVALANCHE GOAL!!! MacKinnon 12:34 P1")
  end

  it "describes another team's goal normally when a favorite is set" do
    favorite = described_class.new(font, favorites: {nhl: "COL"})
    expect(favorite.text_for(goal(tri_code: "CHI", scorer: "Kane", clock: "01:02", period: 3))).to eq("Goal (CHI) Kane 01:02 P3")
  end

  it "names a team by its nickname, with the full name for a two-word team" do
    expect(Scoreboard::NHL::TeamNames.name_for("VGK")).to eq("Golden Knights")
    expect(Scoreboard::NHL::TeamNames.name_for("XYZ")).to eq("XYZ")
  end
end
