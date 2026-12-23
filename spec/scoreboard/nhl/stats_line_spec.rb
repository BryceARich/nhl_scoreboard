# frozen_string_literal: true

require_relative "../../../lib/scoreboard"

RSpec.describe Scoreboard::NHL::StatsLine do
  # Synthetic font: every character is a 3×5 box that advances 4 columns.
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../../fixtures/blocks.bdf", __dir__)) }
  let(:line) { described_class.new(font) }
  let(:canvas) { Scoreboard::FakeCanvas.new(width: 128, height: 32) }
  let(:drawn) { [] }

  before do
    allow(canvas).to receive(:draw_text).and_wrap_original do |original, used, x, y, r, g, b, text|
      drawn << [text, x]
      original.call(used, x, y, r, g, b, text)
    end
  end

  def state(phase: :regulation, home: 18, away: 7, home_stats: {}, away_stats: {})
    Scoreboard::NHL::GameState.new(
      phase: phase, period: 1, period_type: :regulation, clock: "12:34",
      home_team: Scoreboard::NHL::GameState::Team.new(tri_code: "COL", score: 1, shots: home, **home_stats),
      away_team: Scoreboard::NHL::GameState::Team.new(tri_code: "CHI", score: 0, shots: away, **away_stats),
      goals: []
    )
  end

  # Every stat, for one side.
  def full(hits)
    {hits: hits, blocked_shots: 4, faceoff_pct: 0.488889, giveaways: 6, takeaways: 3, penalty_minutes: 8, power_play: "1/3"}
  end

  def full_state(**options)
    state(home_stats: full(21), away_stats: full(17), **options)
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

  it "rotates through every stat in order and starts over" do
    labels = (0..8).map do |tick|
      drawn.clear
      line.draw(canvas, full_state, tick: tick)
      drawn[1].first
    end
    expect(labels).to eq(["SOG", "HITS", "BLK", "FO%", "GV", "TK", "PIM", "PP", "SOG"])
  end

  it "draws the faceoff share as a whole percentage and the power play as goals/opportunities" do
    line.draw(canvas, full_state, tick: 3)
    line.draw(canvas, full_state, tick: 7)
    expect(drawn.map(&:first)).to eq(["49", "FO%", "49", "1/3", "PP", "1/3"])
  end

  it "skips a stat either team lacks, rather than drawing a blank" do
    game = state(home_stats: full(21).merge(hits: nil), away_stats: full(17).merge(blocked_shots: nil))
    line.draw(canvas, game, tick: 1)
    expect(drawn.map(&:first)).to eq(["49", "FO%", "49"])
  end

  it "keeps a wide value on its board, against the outer edge" do
    wide = full(1).merge(power_play: "10/12")
    line.draw(canvas, state(home_stats: wide, away_stats: wide), tick: 7, x: 64)
    # Five 4-column characters are 20 columns, as wide as a logo; six would hang over the edge.
    expect(drawn.values_at(0, 2).map(&:last)).to eq([64, 108])
    drawn.clear
    wider = full(1).merge(power_play: "100/12")
    line.draw(canvas, state(home_stats: wider, away_stats: wider), tick: 7, x: 64)
    expect(drawn.values_at(0, 2).map(&:last)).to eq([64, 104])
  end

  describe "on the display" do
    let(:matrix) { Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2)) }
    let(:grid) { Scoreboard::BoardGrid.new(boards: 2, columns: 2) }
    let(:time) { [0.0] }
    let(:display) do
      Scoreboard::GameDisplay.for_font(matrix, font, Scoreboard::LogoLibrary.load, grid: grid, stat_seconds: 5, clock: -> { time.first })
    end
    let(:goal) { Scoreboard::NHL::GameState::Goal.new(tri_code: "CHI", period: 1, clock: "12:34", scorer: "0") }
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
      expect(band(during)).to eq([Scoreboard::NHL::TeamColors.rgb_for("CHI")])

      allow(display.bottom_line).to receive(:draw).and_call_original
      after = display.show(scored, step: 1000)
      expect(band(after)).to eq([white])
      expect(display.bottom_line).to have_received(:draw).with(anything, scored.first, tick: 1, x: 0, top: 24)
      expect(display.bottom_line).to have_received(:draw).with(anything, scored.last, tick: 1, x: 64, top: 24)
    end

    # The stat labels drawn at a time on the fake clock.
    def label_at(seconds, games = [full_state], step: 0)
      time[0] = seconds
      drawn.clear
      display.show(games, step: step)
      drawn.map(&:first) & Scoreboard::NHL::TeamStat::ALL.map(&:label)
    end

    describe "rotation" do
      # The display swaps between two canvases, so record what every fake canvas draws.
      before do
        allow_any_instance_of(Scoreboard::FakeCanvas).to receive(:draw_text).and_wrap_original do |original, *args|
          drawn << [args.last, args[1]]
          original.call(*args)
        end
      end

      it "holds a stat for the interval, then moves to the next" do
        expect(label_at(0.0)).to eq(["SOG"])
        expect(label_at(4.9)).to eq(["SOG"])
        expect(label_at(5.0)).to eq(["HITS"])
        expect(label_at(9.9)).to eq(["HITS"])
        expect(label_at(10.0)).to eq(["BLK"])
        expect(label_at(40.0)).to eq(["SOG"])
      end

      it "stops for a goal and resumes at the next stat, with a full interval, once the scorer has scrolled off" do
        scored = [full_state.with(goals: [goal])]
        expect(label_at(0.0, step: 0)).to eq(["SOG"])
        expect(label_at(1.0, scored, step: 10)).to eq([])
        expect(label_at(30.0, scored, step: 30)).to eq([])
        expect(label_at(31.0, scored, step: 1000)).to eq(["HITS"])
        expect(label_at(35.9, scored, step: 1049)).to eq(["HITS"])
        expect(label_at(36.0, scored, step: 1050)).to eq(["BLK"])
      end

      it "shows every game every stat when the games also take turns on a board" do
        games = %w[COL TOR BOS NYR DAL].map do |code|
          full_state.with(home_team: Scoreboard::NHL::GameState::Team.new(tri_code: code, score: 1, shots: 18, **full(21)))
        end
        picker = Scoreboard::GamePicker.new(favorites: {nhl: "COL"}, dwell: 10, board_count: 2)
        seen = Hash.new { |hash, code| hash[code] = [] }
        allow(display.bottom_line).to receive(:draw) do |_canvas, game, tick:, **|
          seen[game.home_team.tri_code] |= [tick % Scoreboard::NHL::TeamStat::ALL.size]
        end

        # Four games share the second board, 10 s each: a rotation per board would show each only two.
        (0..160).each do |second|
          time[0] = second.to_f
          display.show(picker.boards(games, now: second), step: second)
        end

        expect(seen.keys).to match_array(%w[COL TOR BOS NYR DAL])
        expect(seen.values.map(&:size)).to all(eq(Scoreboard::NHL::TeamStat::ALL.size))
      end

      it "starts a game's next turn on a board at the stat after the last it showed" do
        other = full_state.with(home_team: Scoreboard::NHL::GameState::Team.new(tri_code: "TOR", score: 1, shots: 18, **full(21)))
        expect(label_at(0.0)).to eq(["SOG"])
        expect(label_at(5.0)).to eq(["HITS"])
        expect(label_at(10.0, [other])).to eq(["SOG"])
        expect(label_at(20.0)).to eq(["BLK"])
      end

      it "stays on shots for a game with no other stat" do
        expect(label_at(0.0, [state])).to eq(["SOG"])
        expect(label_at(5.0, [state])).to eq(["SOG"])
      end
    end

    it "leaves an idle band empty for a recording without shots" do
      shown = display.show([state(home: nil, away: nil)], step: 0)
      expect(band(shown)).to eq([])
    end
  end
end
