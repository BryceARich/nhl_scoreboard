# frozen_string_literal: true

module Scoreboard
  module NFL
    # Each NFL team's name by its code.
    module TeamNames
      NAMES = {
        "ARI" => "Cardinals", "ATL" => "Falcons", "BAL" => "Ravens", "BUF" => "Bills", "CAR" => "Panthers",
        "CHI" => "Bears", "CIN" => "Bengals", "CLE" => "Browns", "DAL" => "Cowboys", "DEN" => "Broncos",
        "DET" => "Lions", "GB" => "Packers", "HOU" => "Texans", "IND" => "Colts", "JAX" => "Jaguars",
        "KC" => "Chiefs", "LAC" => "Chargers", "LAR" => "Rams", "LV" => "Raiders", "MIA" => "Dolphins",
        "MIN" => "Vikings", "NE" => "Patriots", "NO" => "Saints", "NYG" => "Giants", "NYJ" => "Jets",
        "PHI" => "Eagles", "PIT" => "Steelers", "SEA" => "Seahawks", "SF" => "49ers", "TB" => "Buccaneers",
        "TEN" => "Titans", "WSH" => "Commanders"
      }.freeze

      # @param tri_code [String] a team's code.
      # @return [String] the team's name, or the code for an unknown one.
      # @example
      #   Scoreboard::NFL::TeamNames.name_for("GB") # => "Packers"
      def self.name_for(tri_code)
        NAMES.fetch(tri_code, tri_code)
      end
    end
  end
end
