# frozen_string_literal: true

require_relative "../../lib/scoreboard"
require_relative "../support/football"
require_relative "../support/synthetic_game"

RSpec.describe Scoreboard::Favorites do
  let(:nhl) { Scoreboard::NHL::SPORT }
  let(:game) { SyntheticGame.state(teams: %w[DAL CHI]) }

  it "matches a team in any case, in its own sport only" do
    favorites = described_class.new(nhl: "dal")

    expect(favorites.code_for(nhl)).to eq("DAL")
    expect(favorites.team?(nhl, "Dal")).to be(true)
    expect(favorites.team?(nhl, "CHI")).to be(false)
    expect(favorites.team?(Football::SPORT, "DAL")).to be(false)
  end

  it "is playing when either side is the favorite" do
    expect(%w[DAL CHI COL].map { |code| described_class.new(nhl: code).playing?(game) }).to eq([true, true, false])
    expect(described_class.new(nhl: "DAL").playing?(Football.state(teams: %w[DAL CHI]))).to be(false)
  end

  it "matches nothing with no favorite" do
    [described_class.new, described_class.new(nhl: nil), described_class.from({})].each do |none|
      expect(none.code_for(nhl)).to be_nil
      expect(none.playing?(game)).to be(false)
    end
  end

  it "takes favorites or codes by sport" do
    favorites = described_class.new(nhl: "COL")

    expect(described_class.from(favorites)).to equal(favorites)
    expect(described_class.from({nhl: "COL"}).code_for(nhl)).to eq("COL")
  end
end
