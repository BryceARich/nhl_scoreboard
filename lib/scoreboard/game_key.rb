# frozen_string_literal: true

module Scoreboard
  # A game's identity across reads and frames (C1-75, ADR 0158): its sport and its two teams' codes.
  # A sport's day never has the same pair twice, and each read gives new objects, so the object itself
  # can't be the key. The sport is part of it because DAL at CHI can be two games on one night.
  #
  # @!attribute [r] sport
  #   @return [Symbol] the {Sport#key}.
  # @!attribute [r] home
  #   @return [String] the home team's code.
  # @!attribute [r] away
  #   @return [String] the away team's code.
  #
  # @example
  #   Scoreboard::GameKey.for(state) == Scoreboard::GameKey.for(next_read_of_it) # => true
  GameKey = Data.define(:sport, :home, :away) do
    # @param game [#sport, #home_team, #away_team] a game.
    # @return [GameKey] its identity.
    # @example
    #   Scoreboard::GameKey.for(state).home # => "COL"
    def self.for(game)
      new(sport: game.sport.key, home: game.home_team.tri_code, away: game.away_team.tri_code)
    end
  end
end
