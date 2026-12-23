# frozen_string_literal: true

require "stringio"
require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::NFL do
  let(:sport) { described_class::ANIMATIONS }
  let(:library) { Scoreboard::AnimationLibrary.new(logger: StringIO.new) }

  it "knows 32 teams, each with two colors and its own folder" do
    codes = sport.team_codes

    expect(codes.size).to eq(32)
    expect(described_class::TeamColors::PAIRS.keys).to match_array(codes)
    expect(described_class::TeamColors::PAIRS.values.map(&:size).uniq).to eq([2])
    expect(codes.map { |code| sport.logo_name(code) }.uniq.size).to eq(32)
    expect(codes.map { |code| sport.logo_name(code) }).to all(start_with("nfl/"))
  end

  it "leads with a visible color for the teams whose primary is black or nearly so" do
    %w[HOU LV PIT].each do |code|
      expect(described_class::TeamColors.rgb_for(code).max).to be >= 150
    end
  end

  it "has a 64×32 animation for every team and event, and no other file" do
    root = Scoreboard::AnimationLibrary::DIRECTORY
    expected = sport.team_codes.product(sport.events).map { |code, event| "#{sport.logo_name(code)}/#{event}.gif" }

    expect(Dir.glob("nfl/*/*", base: root)).to match_array(expected)
    headers = expected.map { |path| File.binread(File.join(root, path), 10).unpack("a6vv") }
    expect(headers.uniq).to eq([["GIF89a", 64, 32]])
  end

  it "plays all seven for a team, in order, and keeps a shared code apart from hockey" do
    entries = Scoreboard::AnimationTour.plan(library, sport, team: "den")

    expect(entries.map(&:event)).to eq(%w[touchdown field_goal two_point safety interception fumble_recovery win])
    football = library.find(sport, "DAL", "win")
    expect(football).to be_a(Scoreboard::GifImage)
    expect(football).not_to equal(library.find(Scoreboard::NHL::SPORT, "DAL", "win"))
  end

  it "tours them with a blank board between, and no football scoreboard" do
    now = [0.0]
    matrix = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 32, cols: 64, chain_length: 1))
    font = Scoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__))
    display = Scoreboard::GameDisplay.for_font(matrix, font, {}, clock: -> { now.first })
    frames = []
    tour = Scoreboard::AnimationTour.new(display: display, library: library, sport: sport, pause: 0.2, out: StringIO.new,
      clock: -> { now.first }, sleeper: ->(seconds) { now[0] += seconds },
      publish: ->(canvas) { frames << (0...32).any? { |y| (0...64).any? { |x| canvas.pixel(x, y) != [0, 0, 0] } } })

    tour.run(Scoreboard::AnimationTour.plan(library, sport, team: "KC", event: "safety") * 2)

    expect(frames).to include(true, false)
    expect(frames.last).to be(false)
  end
end
