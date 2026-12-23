# frozen_string_literal: true

module Scoreboard
  # One sport the boards can show, and its teams: which logo, color and name go with a team code
  # (C1-75, ADR 0158). Ten codes, such as DAL, mean a team in both the NHL and the NFL, so a code
  # only names a team together with its sport. Every game and every goal answers +sport+ with one of these.
  #
  # @example
  #   Scoreboard::NHL::SPORT.logo_name("DAL") # => "stars"
  class Sport
    # @return [Symbol] the sport's short name, such as +:nhl+. It is what tells two sports apart.
    attr_reader :key

    # @param key [Symbol] the sport's short name.
    # @param logos [#name_for, #codes] the teams and their logo names, such as {TeamLogos}. A logo's name is
    #   its path under `assets/logos/` and its animations' folder under `assets/animations/`.
    # @param colors [#rgb_for] each team's color, such as {TeamColors}.
    # @param names [#name_for] each team's name, such as {TeamNames}.
    # @example
    #   Scoreboard::Sport.new(key: :nhl, logos: TeamLogos, colors: TeamColors, names: TeamNames)
    def initialize(key:, logos:, colors:, names:)
      @key = key
      @logos = logos
      @colors = colors
      @names = names
    end

    # @return [Array<String>] every current team's code.
    # @example
    #   sport.team_codes.first # => "ANA"
    def team_codes
      @logos.codes
    end

    # @param tri_code [String] a team's code.
    # @return [String, nil] the name of its logo in {LogoLibrary}, or nil for a code that isn't a current team.
    # @example
    #   sport.logo_name("COL") # => "avalanche"
    def logo_name(tri_code)
      @logos.name_for(tri_code)
    end

    # @param tri_code [String] a team's code.
    # @return [Array<Integer>] the `[r, g, b]` its text is drawn in; a default for an unknown code.
    # @example
    #   sport.color("COL") # => [140, 60, 90]
    def color(tri_code)
      @colors.rgb_for(tri_code)
    end

    # @param tri_code [String] a team's code.
    # @return [String] the team's name, or the code for an unknown one.
    # @example
    #   sport.team_name("COL") # => "Avalanche"
    def team_name(tri_code)
      @names.name_for(tri_code)
    end

    # @return [String] a short form for specs and errors.
    # @example
    #   sport.inspect # => "#<Scoreboard::Sport nhl>"
    def inspect
      "#<#{self.class} #{key}>"
    end
  end
end
