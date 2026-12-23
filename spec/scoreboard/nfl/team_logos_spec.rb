# frozen_string_literal: true

require_relative "../../../lib/scoreboard"
require_relative "../../../lib/scoreboard/nfl/team_logos"

RSpec.describe Scoreboard::NFL::TeamLogos do
  let(:logos) { Scoreboard::LogoLibrary.load }
  let(:images) { described_class.codes.to_h { |code| [code, logos.fetch(described_class.name_for(code))] } }

  it "names a 20×20 logo for each of the 32 teams, one each" do
    expect(images.size).to eq(32)
    expect(described_class::FILES.values.uniq.size).to eq(32)
    expect(images.values.map { |logo| [logo.width, logo.height] }.uniq).to eq([[20, 20]])
  end

  it "keeps each logo's background transparent and draws something on it, except the Panthers'" do
    images.except("CAR").each do |code, logo|
      pixels = (0...20).to_a.product((0...20).to_a).map { |x, y| logo.pixel(x, y) }
      lit = pixels - [Scoreboard::PpmImage::TRANSPARENT]
      expect(lit.size).to be_between(40, 360), "#{code} has #{lit.size} drawn pixels"
    end
  end

  it "fills the cells behind the Panthers with their blue, so the black head shows" do
    pixels = (0...20).to_a.product((0...20).to_a).map { |x, y| images.fetch("CAR").pixel(x, y) }

    expect(pixels).not_to include(Scoreboard::PpmImage::TRANSPARENT)
    expect(images.fetch("CAR").pixel(0, 0)).to eq([0, 133, 202])
  end

  it "shares no logo name with an NHL team" do
    expect(described_class::FILES.values & Scoreboard::NHL::TeamLogos::FILES.values).to eq([])
    expect(logos.fetch("nfl/jets").to_ppm).not_to eq(logos.fetch("jets").to_ppm)
  end

  it "returns the logo name for a tri-code, and nil for an unknown one" do
    expect(described_class.name_for("NYJ")).to eq("nfl/jets")
    expect(described_class.name_for("XYZ")).to be_nil
  end
end
