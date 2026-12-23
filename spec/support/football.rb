# frozen_string_literal: true

# A made-up second sport for specs, with teams whose codes are also NHL teams'. Its games are drawn
# as hockey's are; only what they are called and look like is its own.
module Football
  module Logos
    FILES = {"DAL" => "nfl/cowboys", "CHI" => "nfl/bears"}.freeze

    def self.codes = FILES.keys

    def self.name_for(tri_code) = FILES[tri_code]
  end

  module Colors
    RGB = {"DAL" => [1, 2, 250], "CHI" => [250, 120, 3]}.freeze

    def self.rgb_for(tri_code) = RGB.fetch(tri_code, [255, 255, 255])
  end

  module Names
    def self.name_for(tri_code) = {"DAL" => "Cowboys", "CHI" => "Bears"}.fetch(tri_code, tri_code)
  end

  SPORT = Scoreboard::Sport.new(key: :nfl, logos: Logos, colors: Colors, names: Names)

  class Goal < Scoreboard::GameState::Goal
    def sport = SPORT
  end

  class State < Scoreboard::GameState
    def sport = SPORT
  end

  # The same moment of play as a hockey state, as a football game.
  def self.from(state)
    State.new(**state.to_h, goals: state.goals.map { |goal| Goal.new(*goal.to_a) })
  end
end
