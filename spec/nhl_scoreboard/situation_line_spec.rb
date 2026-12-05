# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::SituationLine do
  # Synthetic font: every character is a 3×5 box that advances 4 columns.
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/blocks.bdf", __dir__)) }
  let(:line) { described_class.new(font) }
  let(:canvas) { NhlScoreboard::FakeCanvas.new(width: 128, height: 32) }
  let(:drawn) { [] }

  before do
    allow_any_instance_of(NhlScoreboard::FakeCanvas).to receive(:draw_text).and_wrap_original do |original, *args|
      drawn << [args.last, args[1]]
      original.call(*args)
    end
  end

  def state(code, phase: :regulation, period_type: :regulation, home: "COL", away: "CHI", goals: [])
    team = ->(tri_code, shots) { NhlScoreboard::GameState::Team.new(tri_code: tri_code, score: 1, shots: shots, hits: 3) }
    NhlScoreboard::GameState.new(
      phase: phase, period: 2, period_type: period_type, clock: "12:34",
      home_team: team.call(home, 18), away_team: team.call(away, 7), goals: goals,
      situation: code && NhlScoreboard::GameState::Situation.from_code(code)
    )
  end

  def overtime(code) = state(code, phase: :overtime, period_type: :overtime)

  def texts(game)
    drawn.clear
    line.draw(canvas, game)
    drawn.map(&:first)
  end

  # A situationCode reads away goalie, away skaters, home skaters, home goalie. The strength reads
  # away-home, like the score.
  {
    "an away 5v4 power play" => ["1541", ["PP", "5v4"]],
    "a home 5v4 power play" => ["1451", ["4v5", "PP"]],
    "an away 5v3 power play" => ["1531", ["PP", "5v3"]],
    "a home 5v3 power play" => ["1351", ["3v5", "PP"]],
    "an away 4v3 power play" => ["1431", ["PP", "4v3"]],
    "a home 4v3 power play" => ["1341", ["3v4", "PP"]],
    "4v4" => ["1441", ["4v4"]],
    "3v3 outside overtime" => ["1331", ["3v3"]],
    "an away empty net at 6v5" => ["0651", ["EN", "6v5"]],
    "a home empty net at 6v5" => ["1560", ["5v6", "EN"]],
    "an away empty net on a power play" => ["0641", ["EN", "6v4"]],
    "a home empty net on a power play" => ["1460", ["4v6", "EN"]],
    "a short-handed away side's empty net" => ["0551", ["EN", "5v5"]],
    "a short-handed home side's empty net" => ["1550", ["5v5", "EN"]],
    "two empty nets" => ["0560", ["EN", "5v6", "EN"]]
  }.each do |name, (code, expected)|
    it "shows #{name}" do
      expect(texts(state(code))).to eq(expected)
    end
  end

  it "puts the away label under the left logo, the strength in the middle and the home label on the right" do
    line.draw(canvas, state("1541"), x: 64)
    expect(drawn).to eq([["PP", 70], ["5v4", 90]])
    drawn.clear
    line.draw(canvas, state("1451"), x: 64)
    expect(drawn).to eq([["4v5", 90], ["PP", 114]])
  end

  it "shows nothing at five-on-five" do
    expect(line.shows?(state("1551"))).to be(false)
    expect(line.shows?(state(nil))).to be(false)
    full = NhlScoreboard::GameState::Situation.new(away_skaters: 5, home_skaters: 5, away_goalie_in: true, home_goalie_in: true)
    expect(line.shows?(state(nil).with(situation: full))).to be(false)
  end

  it "shows nothing before the game, in intermission, in a shootout or when final" do
    %i[pre intermission shootout final].each do |phase|
      expect(texts(state("1451", phase: phase))).to eq([])
    end
  end

  it "shows nothing for a penalty shot, one skater against none" do
    expect(line.shows?(state("1010"))).to be(false)
    expect(line.shows?(state("0101"))).to be(false)
  end

  it "treats three-on-three with both goalies in as normal overtime" do
    expect(line.shows?(overtime("1331"))).to be(false)
  end

  it "shows a power play or an empty net in overtime" do
    expect(texts(overtime("1341"))).to eq(["3v4", "PP"])
    expect(texts(overtime("0431"))).to eq(["EN", "4v3"])
  end

  describe "on the display" do
    let(:matrix) { NhlScoreboard::FakeMatrix.new(NhlScoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 2)) }
    let(:grid) { NhlScoreboard::BoardGrid.new(boards: 2, columns: 2) }
    let(:time) { [0.0] }
    let(:display) do
      NhlScoreboard::GameDisplay.for_font(matrix, font, NhlScoreboard::LogoLibrary.load, grid: grid, stat_seconds: 5, clock: -> { time.first })
    end
    let(:other) { state(nil, home: "VGK", away: "TOR") }

    # The band's texts at a time on the fake clock, by board.
    def bands(seconds, game, step: 0)
      time[0] = seconds
      drawn.clear
      display.show([game, other], step: step)
      band = drawn.select { |text, _| text.match?(/\A(PP|EN|SOG|HITS|\dv\d)\z/) }
      band.partition { |_, x| x < 64 }.map { |texts| texts.map(&:first) }
    end

    it "takes only its own board, while the other board keeps rotating" do
      expect(bands(0.0, state("1451"))).to eq([["4v5", "PP"], ["SOG"]])
      expect(bands(5.0, state("1451"))).to eq([["4v5", "PP"], ["HITS"]])
    end

    it "resumes the game's stats at the next one when the situation ends" do
      expect(bands(0.0, state(nil))).to eq([["SOG"], ["SOG"]])
      expect(bands(1.0, state("1451"))).to eq([["4v5", "PP"], ["SOG"]])
      expect(bands(12.0, state(nil))).to eq([["HITS"], ["SOG"]])
      expect(bands(17.0, state(nil))).to eq([["SOG"], ["HITS"]])
    end

    it "keeps cycling stats at overtime three-on-three, with a power play or empty net over them" do
      expect(bands(0.0, overtime("1331"))).to eq([["SOG"], ["SOG"]])
      expect(bands(5.0, overtime("1331"))).to eq([["HITS"], ["HITS"]])
      expect(bands(6.0, overtime("1341")).first).to eq(["3v4", "PP"])
      expect(bands(7.0, overtime("1331")).first).to eq(["SOG"])
      expect(bands(8.0, overtime("0431")).first).to eq(["EN", "4v3"])
      expect(bands(9.0, overtime("1331")).first).to eq(["HITS"])
    end

    it "gives the whole row's band to a goal, then brings the situation back if it's still on" do
      goal = NhlScoreboard::GameState::Goal.new(tri_code: "CHI", period: 2, clock: "12:34", scorer: "0")
      scored = state("1451", goals: [goal])
      bands(0.0, state("1451"))
      expect(bands(1.0, scored, step: 1)).to eq([[], []])
      expect(bands(2.0, scored, step: 40)).to eq([[], []])
      expect(bands(30.0, scored, step: 1000).first).to eq(["4v5", "PP"])
    end

    it "shows a situation for a game with no stats" do
      bare = state("1451")
      bare = bare.with(home_team: NhlScoreboard::GameState::Team.new(tri_code: "COL", score: 1),
        away_team: NhlScoreboard::GameState::Team.new(tri_code: "CHI", score: 1))
      expect(bands(0.0, bare).first).to eq(["4v5", "PP"])
    end
  end
end
