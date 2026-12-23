# frozen_string_literal: true

module Scoreboard
  module NFL
    # Which logo name belongs to each current NFL team, by its code (ESPN's, as `sports_ingest` uses).
    # The name is also the team's animation folder. The `nfl/` part keeps it apart from a hockey team
    # with the same nickname or code (ADR 0158).
    #
    # @example
    #   Scoreboard::NFL::TeamLogos.name_for("DEN") # => "nfl/broncos"
    module TeamLogos
      # @return [Hash{String => String}] code to logo name, one per current team.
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

      # @return [Array<String>] every current team's code.
      # @example
      #   Scoreboard::NFL::TeamLogos.codes.first # => "ARI"
      def self.codes
        FILES.keys
      end

      # The logo name for a team.
      #
      # @param tri_code [String] the team's code, such as "KC".
      # @return [String, nil] the logo's name, or nil for a code that isn't a current team.
      # @example
      #   Scoreboard::NFL::TeamLogos.name_for("XYZ") # => nil
      def self.name_for(tri_code)
        FILES[tri_code]
      end
    end
  end
end
