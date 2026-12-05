# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::ShotsLine do
  # Synthetic font: every character is a 3×5 box that advances 4 columns.
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/blocks.bdf", __dir__)) }
  let(:line) { described_class.new(font) }
  let(:canvas) { NhlScoreboard::FakeCanvas.new(width: 128, height: 32) }
  let(:drawn) { [] }

  before do
    allow(canvas).to receive(:draw_text).and_wrap_original do |original, used, x, y, r, g, b, text|
      drawn << [text, x]
      original.call(used, x, y, r, g, b, text)
    end
  end

  def state(phase: :regulation, home: 18, away: 7)
    NhlScoreboard::GameState.new(
      phase: phase, period: 1, period_type: :regulation, clock: "12:34",
      home_team: NhlScoreboard::GameState::Team.new(tri_code: "COL", score: 1, shots: home),
      away_team: NhlScoreboard::GameState::Team.new(tri_code: "CHI", score: 0, shots: away),
      goals: []
    )
  end

  def lit_rows
    (0...32).select { |y| (0...128).any? { |x| canvas.pixel(x, y) != [0, 0, 0] } }
  end

  it "draws the away count under the left logo, SOG in the middle and the home count under the right" do
    line.draw(canvas, state, x: 0, top: 24)
    expect(drawn).to eq([["7", 8], ["SOG", 26], ["18", 50]])
  end

  it "keeps to the band under its board" do
    line.draw(canvas, state, x: 64, top: 24)
    expect(drawn.map(&:last)).to all(be >= 64)
    expect(lit_rows).not_to be_empty
    expect(lit_rows).to all(be_between(24, 31))
  end

  it "draws in intermission and on a finished game" do
    line.draw(canvas, state(phase: :intermission))
    line.draw(canvas, state(phase: :final))
    expect(drawn.size).to eq(6)
  end

  it "draws nothing before the game starts or in a shootout" do
    line.draw(canvas, state(phase: :pre))
    line.draw(canvas, state(phase: :shootout))
    expect(drawn).to be_empty
  end

  it "draws nothing when either count is unknown, as in a recording without shots" do
    line.draw(canvas, state(home: nil, away: nil))
    line.draw(canvas, state(away: nil))
    expect(drawn).to be_empty
  end

  describe "on the display" do
    let(:matrix) { NhlScoreboard::FakeMatrix.new(NhlScoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2)) }
    let(:grid) { NhlScoreboard::BoardGrid.new(boards: 2, columns: 2) }
    let(:display) { NhlScoreboard::GameDisplay.for_font(matrix, font, NhlScoreboard::LogoLibrary.load, grid: grid) }
    let(:goal) { NhlScoreboard::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "0") }
    let(:white) { [255, 255, 255] }

    def band(shown, columns = 0...128)
      columns.flat_map { |x| (24...32).map { |y| shown.pixel(x, y) } }.uniq - [[0, 0, 0]]
    end

    it "shows every board's shots under it while no goal is ticking" do
      shown = display.show([state, state], step: 0)
      expect(band(shown, 0...64)).to eq([white])
      expect(band(shown, 64...128)).to eq([white])
    end

    it "gives the whole row's band to a goal, then brings the shots back with the new counts" do
      display.show([state, state], step: 0)
      scored = [state(away: 8).with(goals: [goal]), state]
      display.show(scored, step: 1)
      during = display.show(scored, step: 41)
      expect(band(during)).to eq([NhlScoreboard::TeamColors.rgb_for("CHI")])

      allow(display.shots_line).to receive(:draw).and_call_original
      after = display.show(scored, step: 1000)
      expect(band(after)).to eq([white])
      expect(display.shots_line).to have_received(:draw).with(anything, scored.first, x: 0, top: 24)
      expect(display.shots_line).to have_received(:draw).with(anything, scored.last, x: 64, top: 24)
    end

    it "leaves an idle band empty for a recording without shots" do
      shown = display.show([state(home: nil, away: nil)], step: 0)
      expect(band(shown)).to eq([])
    end
  end
end
