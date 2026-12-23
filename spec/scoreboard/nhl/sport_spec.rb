# frozen_string_literal: true

require "json"
require_relative "../../../lib/scoreboard"
require_relative "../../support/a_sport"
require_relative "../../support/synthetic_game"

RSpec.describe "Scoreboard::NHL::SPORT" do
  it_behaves_like "a sport" do
    let(:sport) { Scoreboard::NHL::SPORT }
    let(:live) { SyntheticGame.state(teams: %w[COL CHI], home: 1, goals: [["COL", 1, "12:00"]], code: "1451") }
    let(:final) { SyntheticGame.state(teams: %w[COL CHI], home: 1, goals: [["COL", 1, "12:00"]], phase: :final) }
    let(:corrected) do
      live.with(goals: live.goals.map { |goal| goal.dup.tap { |copy| copy.scorer = "Another Skater" } })
    end
    let(:payload) { JSON.parse(File.read(File.expand_path("../../fixtures/play_by_play_game.json", __dir__))) }
  end
end
