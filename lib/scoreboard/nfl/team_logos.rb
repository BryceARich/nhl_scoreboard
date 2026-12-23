# frozen_string_literal: true

module Scoreboard
  module NFL
    # Which logo in {LogoLibrary} belongs to each NFL team, by its tri-code (ESPN's abbreviation, as on
    # `SportsIngest::NFL`'s teams). The logos are in `assets/logos/nfl/`, made by `art/logos/nfl.py`,
    # so an NFL team never shares a name with an NHL one. Look a logo up with
    # `LogoLibrary.load.fetch(TeamLogos.name_for(code))`. The name is also the team's animation folder
    # under `assets/animations/`.
    #
    # @example
    #   Scoreboard::NFL::TeamLogos.name_for("NYJ") # => "nfl/jets"
    module TeamLogos
      # @return [Hash{String => String}] tri-code to logo name, one per team.
      FILES = {
        "ARI" => "nfl/cardinals", "ATL" => "nfl/falcons", "BAL" => "nfl/ravens", "BUF" => "nfl/bills",
        "CAR" => "nfl/panthers", "CHI" => "nfl/bears", "CIN" => "nfl/bengals", "CLE" => "nfl/browns",
        "DAL" => "nfl/cowboys", "DEN" => "nfl/broncos", "DET" => "nfl/lions", "GB" => "nfl/packers",
        "HOU" => "nfl/texans", "IND" => "nfl/colts", "JAX" => "nfl/jaguars", "KC" => "nfl/chiefs",
        "LAC" => "nfl/chargers", "LAR" => "nfl/rams", "LV" => "nfl/raiders", "MIA" => "nfl/dolphins",
        "MIN" => "nfl/vikings", "NE" => "nfl/patriots", "NO" => "nfl/saints", "NYG" => "nfl/giants",
        "NYJ" => "nfl/jets", "PHI" => "nfl/eagles", "PIT" => "nfl/steelers", "SEA" => "nfl/seahawks",
        "SF" => "nfl/49ers", "TB" => "nfl/buccaneers", "TEN" => "nfl/titans", "WSH" => "nfl/commanders"
      }.freeze

      # @return [Array<String>] every team's tri-code.
      # @example
      #   Scoreboard::NFL::TeamLogos.codes.first # => "ARI"
      def self.codes
        FILES.keys
      end

      # The logo name for a team.
      #
      # @param tri_code [String] the team's code, such as "KC".
      # @return [String, nil] the logo's name, or nil for a code that isn't a team.
      # @example
      #   Scoreboard::NFL::TeamLogos.name_for("XYZ") # => nil
      def self.name_for(tri_code)
        FILES[tri_code]
      end
    end
  end
end
