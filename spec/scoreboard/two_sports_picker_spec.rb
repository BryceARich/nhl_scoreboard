# frozen_string_literal: true

require_relative "../../lib/scoreboard"
require_relative "../support/football"

# Two sports on the boards at once (C1-83). Both have a DAL.
RSpec.describe Scoreboard::GamePicker do
  let(:team) { Struct.new(:tri_code, :score) }
  let(:hockey_game) do
    Struct.new(:state, :home_team, :away_team) do
      def live? = state == :live

      def sport = Scoreboard::NHL::SPORT
    end
  end

  def hockey(home, away, state = :live) = hockey_game.new(state, team.new(home, 0), team.new(away, 0))

  def football(teams, status = :live) = Football.state(teams: teams, status: status)

  def shown(games, boards:, now: 0, favorites: {nhl: "DAL", nfl: "DAL"}, picker: nil)
    picker ||= described_class.new(favorites: favorites, dwell: 10, board_count: boards)
    picker.boards(games, now: now).map { |game| "#{game.sport.key} #{game.away_team.tri_code}" }
  end

  let(:games) do
    [hockey("COL", "BOS"), hockey("DAL", "CHI"), football(%w[GB NYG]), football(%w[DAL PHI])]
  end

  [1, 2, 3].each do |boards|
    it "fills #{boards} boards with live games when no favorite plays" do
      expect(shown(games, boards: boards, favorites: {}).size).to eq(boards)
      expect(shown(games, boards: boards, favorites: {}).uniq.size).to eq(boards)
    end
  end

  it "keeps the one favorite playing on the first board" do
    expect(shown(games, boards: 1, favorites: {nfl: "DAL"})).to eq(["nfl PHI"])
    expect(shown(games, boards: 2, favorites: {nfl: "DAL"})).to eq(["nfl PHI", "nhl BOS"])
    expect(shown(games, boards: 3, favorites: {nhl: "DAL"}).first).to eq("nhl CHI")
  end

  it "holds a board for each favorite and rotates the rest of both sports through the others" do
    expect(shown(games, boards: 2)).to eq(["nhl CHI", "nfl PHI"])

    picker = described_class.new(favorites: {nhl: "DAL", nfl: "DAL"}, dwell: 10, board_count: 3)
    thirds = [0, 10].map { |now| shown(games, boards: 3, now: now, picker: picker).last }
    expect(thirds).to eq(["nhl BOS", "nfl NYG"])
  end

  it "gives one board to the live favorite" do
    later = [hockey("DAL", "CHI", :pre), football(%w[DAL PHI])]

    expect([0, 10].map { |now| shown(later, boards: 1, now: now) }).to all(eq(["nfl PHI"]))
  end

  it "takes turns on one board when both favorites are live, or neither is" do
    %i[live pre].each do |state|
      pair = [hockey("DAL", "CHI", state), football(%w[DAL PHI], state)]
      picker = described_class.new(favorites: {nhl: "DAL", nfl: "DAL"}, dwell: 10, board_count: 1)

      expect([0, 10, 20].map { |now| shown(pair, boards: 1, now: now, picker: picker) })
        .to eq([["nhl CHI"], ["nfl PHI"], ["nhl CHI"]]), state.to_s
    end
  end

  it "puts both favorites first when every game fits" do
    expect(shown(games, boards: 4)).to eq(["nhl CHI", "nfl PHI", "nhl BOS", "nfl NYG"])
  end
end

RSpec.describe Scoreboard::SportsOption do
  def favorites(value, sports, env = {})
    found = described_class.favorites(value, sports: sports, env: env)
    [found.code_for(Scoreboard::NHL::SPORT), found.code_for(Scoreboard::NFL::SPORT)]
  end

  it "reads one sport or both, in order" do
    expect(["nhl", "nfl,nhl"].map { |value| described_class.sports(value, known: %i[nhl nfl]) }).to eq([[:nhl], %i[nfl nhl]])
  end

  it "refuses no sport, one there isn't, and one twice" do
    ["", "mlb", "nhl,nhl", "nhl,"].each do |value|
      expect { described_class.sports(value, known: %i[nhl nfl]) }.to raise_error(Scoreboard::Error), value
    end
  end

  it "takes a bare code with one sport and named codes with two" do
    expect(favorites("kc", [:nfl])).to eq([nil, "KC"])
    expect(favorites("nhl:COL,nfl:DEN", %i[nhl nfl])).to eq(%w[COL DEN])
  end

  it "takes what the flag leaves out from each sport's variable" do
    env = {"NHL_FAVORITE_TEAM" => "COL", "NFL_FAVORITE_TEAM" => ""}

    expect(favorites(nil, %i[nhl nfl], env)).to eq(["COL", nil])
    expect(favorites("nfl:DEN", %i[nhl nfl], env)).to eq(%w[COL DEN])
  end

  it "refuses two codes for one sport" do
    expect { favorites("COL,DEN", [:nhl]) }.to raise_error(Scoreboard::Error)
    expect { favorites("nhl:COL,nhl:DEN", %i[nhl nfl]) }.to raise_error(Scoreboard::Error)
  end

  it "takes an empty flag with one sport as no favorite" do
    expect(favorites("", [:nhl], {"NHL_FAVORITE_TEAM" => "COL"})).to eq([nil, nil])
  end

  it "has a feed for every sport the commands offer" do
    expect(Scoreboard::SPORTS.map { |key, sport| [key, sport::SPORT.key, sport.respond_to?(:feed)] })
      .to eq([[:nhl, :nhl, true], [:nfl, :nfl, true]])
  end

  it "refuses a bare code with two sports, and a sport that isn't shown" do
    expect { favorites("DAL", %i[nhl nfl]) }.to raise_error(Scoreboard::Error)
    expect { favorites("nfl:DEN", [:nhl]) }.to raise_error(Scoreboard::Error)
  end
end
