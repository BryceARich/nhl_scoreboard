# frozen_string_literal: true

require_relative "../../../lib/scoreboard"

RSpec.describe Scoreboard::NFL::FieldPositionBar do
  let(:canvas) { Scoreboard::FakeCanvas.new(width: 128, height: 32) }
  # The middle of each color's turn, when it is at full brightness.
  let(:turns) { [0, 1, 2, 3].map { |turn| (turn + 0.5) * described_class::PULSE_SECONDS } }
  let(:red) { [255, 0, 0] }
  let(:white) { [255, 255, 255] }

  def draw(tri_code: "DEN", side: :away, yards: 50, now: 0.0, **at)
    described_class.draw(canvas, tri_code: tri_code, side: side, yards: yards, now: now, **at)
  end

  def lit
    (0...128).to_a.product((0...32).to_a).reject { |x, y| canvas.pixel(x, y) == [0, 0, 0] }
  end

  {99 => 63, 50 => 32, 21 => 13, 20 => 13, 1 => 1}.each do |yards, length|
    it "is #{length} columns for #{yards} yards, against the right for the away team" do
      draw(side: :away, yards: yards)

      expect(lit).to eq(((64 - length)...64).map { |x| [x, 0] })
    end

    it "is #{length} columns for #{yards} yards, against the left for the home team" do
      draw(side: :home, yards: yards)

      expect(lit).to eq((0...length).map { |x| [x, 0] })
    end
  end

  it "draws on the board it is given" do
    draw(side: :home, yards: 50, x: 64)

    expect(lit).to eq((64...96).map { |x| [x, 0] })
  end

  it "holds the team's color outside the 20" do
    colors = turns.map { |now| described_class.color_for("DEN", 21, now) }

    expect(colors.uniq).to eq([[252, 76, 2]])
  end

  it "pulses through team color, red and white at the 20" do
    colors = turns.map { |now| described_class.color_for("DEN", 20, now) }

    expect(colors).to eq([[252, 76, 2], red, white, [252, 76, 2]])
  end

  it "pulses a red team between red and white" do
    colors = turns.map { |now| described_class.color_for("KC", 1, now) }

    expect(colors).to eq([red, white, red, white])
  end

  it "lists every team whose own color is red" do
    reds = Scoreboard::NFL::TeamColors::PAIRS.select do |_, ((r, g, b), _)|
      g < 60 && b < 60 && r > 140
    end

    expect(described_class::RED_TEAMS).to match_array(reds.keys - %w[CLE])
  end

  it "never turns a team that isn't orange orange on the way through the pulse" do
    colors = (0..48).map { |i| described_class.color_for("PIT", 5, i * 0.05) }

    colors.each do |r, g, b|
      hue_of_gold = r.positive? && (g.fdiv(r) - (182 / 255.0)).abs < 0.02
      expect(hue_of_gold || (g.zero? && b.zero?) || [r, g, b].uniq.size == 1).to be(true)
    end
  end

  it "uses a black team's other color, from the color table" do
    draw(tri_code: "LV")

    expect(canvas.pixel(63, 0)).to eq([165, 172, 175])
  end

  it "uses a bright blue for the Texans, in and out of the pulse" do
    colors = turns.first(3).map { |now| described_class.color_for("HOU", 10, now) }

    expect(colors).to eq([[30, 100, 230], red, white])
  end

  it "fades a color down where it hands over to the next" do
    expect(described_class.color_for("DEN", 10, described_class::PULSE_SECONDS)).to eq([77, 0, 0])
  end

  it "shows nothing with no possession" do
    draw(tri_code: nil)
    draw(side: nil)
    draw(yards: nil)

    expect(lit).to be_empty
  end

  it "refuses a side that is neither away nor home" do
    expect { draw(side: :left) }.to raise_error(ArgumentError, /left/)
  end
end
