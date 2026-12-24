# frozen_string_literal: true

require "date"
require "sports_ingest/nfl"

require_relative "../../support/a_sport"

RSpec.describe Scoreboard::NFL do
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../../fixtures/tiny.bdf", __dir__)) }

  # Records what is drawn: each text with its place, and each lit pixel. Every character is 5 columns,
  # as in the panels' 5x7 font.
  let(:canvas) do
    Class.new do
      attr_reader :texts, :pixels

      def initialize
        @texts = []
        @pixels = {}
      end

      def set_pixel(x, y, *color)
        pixels[[x, y]] = color
      end

      def draw_text(_font, x, y, *color, text)
        texts << [x, y, text]
        text.length * 5
      end

      def words = texts.map(&:last)
    end.new
  end

  before { allow(font).to receive(:character_width).and_return(5) }

  def state(phase: :in_progress, period: 2, clock: "12:34", away: 17, home: 24, timeouts: [3, 3],
    possession: :home, down: 3, distance: 8, yards: 85)
    described_class::GameState.new(phase, period, clock, Time.utc(2026, 12, 27, 18, 0),
      described_class::GameState::Team.new("KC", home, timeouts.last),
      described_class::GameState::Team.new("DEN", away, timeouts.first),
      possession, down, distance, yards, false)
  end

  def draw(game)
    described_class::ScoreboardLayout.new(font).draw(canvas, game)
    canvas
  end

  def line(game) = described_class::BottomLine.new(font).text_for(game)

  def yellow(columns)
    canvas.pixels.count { |(x, y), color| columns.cover?(x) && y == 22 && color == described_class::ScoreboardLayout::YELLOW }
  end

  it_behaves_like "a sport's board" do
    let(:sport) { described_class::SPORT }
    let(:live) { state }
    let(:final) { state(phase: :final, period: 4, clock: "0:00", timeouts: [nil, nil], possession: nil, down: nil, distance: nil, yards: nil) }
  end

  describe "the board in each phase" do
    {
      pre: [{phase: :pre, period: nil, clock: nil, away: nil, home: nil}, "KICK"],
      in_progress: [{}, "Q2", "12:34"],
      end_of_quarter: [{phase: :end_of_quarter, period: 1, clock: "0:00"}, "END", "Q1"],
      halftime: [{phase: :halftime, clock: "0:00"}, "HALF"],
      overtime: [{phase: :overtime, period: 5, clock: "8:00"}, "OT", "8:00"],
      "double overtime": [{phase: :overtime, period: 6, clock: "8:00"}, "2OT", "8:00"],
      final: [{phase: :final, period: 4}, "FINAL"],
      "final in overtime": [{phase: :final, period: 5}, "FINAL", "OT"],
      unknown: [{phase: :unknown, away: nil, home: nil}, "OFF"],
      "live with no quarter yet": [{period: nil, clock: "15:00"}, "LIVE", "15:00"]
    }.each do |name, (changes, *words)|
      it "says #{words.join(" ")} for #{name}" do
        shown = draw(state(**changes)).words

        expect(shown.first(words.size)).to eq(words)
      end
    end

    it "gives the kickoff on a 12-hour clock in the machine's time" do
      expected = Time.utc(2026, 12, 27, 18, 0).getlocal.strftime("%l:%M").strip

      expect(draw(state(phase: :pre, away: nil, home: nil)).words).to eq(["KICK", expected])
    end
  end

  it "fits two-digit scores on both sides between the logos, with a dash" do
    expect(draw(state(away: 24, home: 17)).texts).to include([21, 21, "24"], [34, 21, "17"])
    expect([canvas.pixels[[31, 18]], canvas.pixels[[32, 18]]]).to all(eq([255, 255, 255]))
  end

  describe "the field position bar" do
    def top_row
      canvas.pixels.select { |(_, y), color| y.zero? && color != [0, 0, 0] }
    end

    def columns = top_row.keys.map(&:first).minmax

    it "sits against the away logo in the home team's color when the home team has the ball" do
      draw(state(yards: 50))

      expect([columns, top_row.values.uniq]).to eq([[0, 31], [Scoreboard::NFL::TeamColors.rgb_for("KC")]])
    end

    it "sits against the home logo in the away team's color when the away team has the ball" do
      draw(state(possession: :away, yards: 25))

      expect([columns, top_row.values.uniq]).to eq([[48, 63], [Scoreboard::NFL::TeamColors.rgb_for("DEN")]])
    end

    it "pulses with the clock it is given inside the 20" do
      colors = [0.4, 1.2].map do |now|
        described_class::ScoreboardLayout.new(font).draw(canvas, state(possession: :away, yards: 10), now: now)
        top_row.values.uniq
      end

      expect(colors).to eq([[Scoreboard::NFL::TeamColors.rgb_for("DEN")], [[255, 0, 0]]])
    end

    it "shows during overtime and between quarters" do
      %i[overtime end_of_quarter].each do |phase|
        canvas.pixels.clear
        draw(state(phase: phase))

        expect(top_row).not_to be_empty, phase.to_s
      end
    end

    it "stays dark before, at halftime, after and when the status is unknown" do
      %i[pre halftime final unknown].each do |phase|
        canvas.pixels.clear
        draw(state(phase: phase))

        expect(top_row).to be_empty, phase.to_s
      end
    end

    it "stays dark with no possession, no yards or none to go" do
      [{possession: nil}, {yards: nil}, {yards: 0}].each do |missing|
        canvas.pixels.clear
        draw(state(**missing))

        expect(top_row).to be_empty, missing.to_s
      end
    end
  end

  [0, 1, 2, 3].each do |left|
    it "lights #{left} timeout dashes under each team" do
      draw(state(timeouts: [left, left]))

      expect([yellow(0..19), yellow(44..63)]).to eq([left * 4, left * 4])
    end
  end

  it "shows no timeout dashes when the feed doesn't give them" do
    draw(state(timeouts: [nil, nil]))

    expect(yellow(0..63)).to eq(0)
  end

  describe "the bottom line" do
    it "names the half the ball is in" do
      expect(line(state(yards: 85))).to eq("3&8 KC15")
      expect(line(state(yards: 15))).to eq("3&8 DEN15")
      expect(line(state(possession: :away, yards: 85))).to eq("3&8 DEN15")
      expect(line(state(yards: 50))).to eq("3&8 50")
    end

    it "says G with goal to go" do
      expect(line(state(distance: 7, yards: 7))).to eq("3&G DEN7")
    end

    it "says IN for less than a yard to go" do
      expect(line(state(distance: 0))).to eq("3&IN KC15")
    end

    it "leaves out what the feed doesn't say" do
      expect(line(state(possession: nil))).to eq("3&8")
      expect(line(state(yards: nil))).to eq("3&8")
      expect(line(state(yards: 0))).to eq("3&8")
      expect(line(state(down: nil))).to eq("")
      expect(line(state(distance: nil))).to eq("")
    end

    it "is blank before, at halftime and after" do
      expect(%i[pre halftime final].map { |phase| line(state(phase: phase)) }).to all(eq(""))
    end
  end

  describe "today's games" do
    let(:noon) { Time.local(2026, 12, 27, 12) }

    def score(id, phase, start)
      SportsIngest::NFL::GameScore.new(id: id, start_time: start, phase: phase,
        home_team: {id: "12", tri_code: "KC"}, away_team: {id: "7", tri_code: "DEN"})
    end

    it "keeps the games that start today and any still being played" do
      games = [score("1", :final, noon - 3 * 86_400), score("2", :pre, noon), score("3", :in_progress, noon - 86_400),
        score("4", :pre, noon + 86_400)]

      expect(described_class.todays(games, Date.new(2026, 12, 27)).map(&:phase)).to eq(%i[pre in_progress])
    end

    it "takes the quarter, clock and situation from the feed" do
      game = SportsIngest::NFL::GameScore.new(id: "1", start_time: noon, phase: :in_progress, quarter: 3, seconds_remaining: 65,
        home_team: {id: "12", tri_code: "KC", score: 10, timeouts: 2}, away_team: {id: "7", tri_code: "DEN", score: 7, timeouts: 1},
        possession: :away, down: 2, distance: 5, yards_to_endzone: 40)
      converted = described_class::GameState.from_score(game)

      expect([converted.period, converted.clock, converted.away_team.to_a, line(converted)]).to eq([3, "1:05", ["DEN", 7, 1], "2&5 KC40"])
    end
  end

  describe "in the main loop" do
    let(:favorite) { state }
    let(:others) do
      [%w[BUF MIA pre], %w[GB CHI in_progress]].map do |home, away, phase|
        state(phase: phase.to_sym).with(home_team: described_class::GameState::Team.new(home, 0, 3),
          away_team: described_class::GameState::Team.new(away, 0, 3))
      end
    end

    it "keeps the favorite, by a two-letter code, on the first board, then takes live games" do
      picker = Scoreboard::GamePicker.new(favorites: {nfl: "kc"}, board_count: 3)

      expect(picker.boards(others + [favorite], now: 0).map { |game| game.home_team.tri_code }).to eq(%w[KC GB BUF])
    end

    it "holds a read back by the delay" do
      reads = Scoreboard::DelayedGames.new(delay: 30)
      reads.record(0, [favorite])

      expect([reads.at(29), reads.at(30)]).to eq([nil, [favorite]])
    end
  end
end
