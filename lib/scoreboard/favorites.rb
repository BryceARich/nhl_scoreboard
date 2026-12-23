# frozen_string_literal: true

module Scoreboard
  # The favorite team in each sport (C1-75, ADR 0158), at most one a sport. A favorite is a sport and
  # a code, so following the NHL's DAL doesn't follow the NFL's.
  #
  # @example
  #   favorites = Scoreboard::Favorites.new(nhl: "COL")
  #   favorites.playing?(game) # => true when the Avalanche play in it
  class Favorites
    # Takes what a caller was given for its favorites.
    #
    # @param favorites [Favorites, Hash{Symbol => String, nil}] favorites, or codes by {Sport#key}.
    # @return [Favorites]
    # @example
    #   Scoreboard::Favorites.from({nhl: "COL"})
    def self.from(favorites)
      favorites.is_a?(self) ? favorites : new(**favorites)
    end

    # @param codes [Hash{Symbol => String, nil}] each sport's favorite team code, any case, by
    #   {Sport#key}; nil, or no entry, for none.
    # @example
    #   Scoreboard::Favorites.new(nhl: "col")
    def initialize(**codes)
      @codes = codes.compact.transform_values(&:upcase).freeze
    end

    # @param sport [Sport] a sport.
    # @return [String, nil] its favorite's code, upcased, or nil for none.
    # @example
    #   favorites.code_for(Scoreboard::NHL::SPORT) # => "COL"
    def code_for(sport)
      @codes[sport.key]
    end

    # @param sport [Sport] the team's sport.
    # @param tri_code [String] the team's code, any case.
    # @return [Boolean] true when it is that sport's favorite.
    # @example
    #   favorites.team?(goal.sport, goal.tri_code)
    def team?(sport, tri_code)
      code = code_for(sport)
      !code.nil? && tri_code.to_s.upcase == code
    end

    # @param game [#sport, #home_team, #away_team] a game.
    # @return [Boolean] true when its sport's favorite plays in it.
    # @example
    #   games.find { |game| favorites.playing?(game) }
    def playing?(game)
      [game.home_team, game.away_team].any? { |team| team?(game.sport, team.tri_code) }
    end
  end
end
