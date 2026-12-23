# frozen_string_literal: true

# Builds made-up game states for the team animation specs: AAA is home, BBB away unless given.
module SyntheticGame
  module_function

  # +goals+ are [tri_code, period, clock] and +code+ an NHL situationCode such as "1451"
  # (away goalie, away skaters, home skaters, home goalie).
  def state(home: 0, away: 0, goals: [], code: nil, phase: :regulation, teams: %w[AAA BBB])
    Scoreboard::NHL::GameState.new(
      phase: phase, period: 1, period_type: :regulation, clock: "10:00",
      home_team: Scoreboard::NHL::GameState::Team.new(tri_code: teams[0], score: home),
      away_team: Scoreboard::NHL::GameState::Team.new(tri_code: teams[1], score: away),
      goals: goals.map { |tri, period, clock| Scoreboard::NHL::GameState::Goal.new(tri_code: tri, period: period, clock: clock, scorer: "A Skater") },
      situation: code && Scoreboard::NHL::GameState::Situation.from_code(code)
    )
  end
end
