# frozen_string_literal: true

module Scoreboard
  module NHL
    # Which logo in {LogoLibrary} belongs to each current NHL team, by its tri-code (the NHL's
    # `tri_code`, as on `SportsIngest::NHL::GameTeam`). Look a logo up with
    # `LogoLibrary.load.fetch(TeamLogos.name_for(code))`.
    #
    # Thirty-two teams, one primary logo each. Anaheim uses `mightyducks`; `ducks` and `coyotes` are
    # kept as secondary logos for later and aren't mapped here.
    #
    # @example
    #   Scoreboard::NHL::TeamLogos.name_for("COL") # => "avalanche"
    module TeamLogos
      # @return [Hash{String => String}] tri-code to logo name, one per current team.
      FILES = {
        "ANA" => "mightyducks", "BOS" => "bruins", "BUF" => "sabres", "CAR" => "hurricanes",
        "CBJ" => "bluejackets", "CGY" => "flames", "CHI" => "blackhawks", "COL" => "avalanche",
        "DAL" => "stars", "DET" => "redwings", "EDM" => "oilers", "FLA" => "panthers",
        "LAK" => "kings", "MIN" => "wild", "MTL" => "canadiens", "NJD" => "devils",
        "NSH" => "predators", "NYI" => "islanders", "NYR" => "rangers", "OTT" => "senators",
        "PHI" => "flyers", "PIT" => "penguins", "SEA" => "kraken", "SJS" => "sharks",
        "STL" => "blues", "TBL" => "lightning", "TOR" => "mapleleafs", "UTA" => "mammoth",
        "VAN" => "canucks", "VGK" => "goldenknights", "WPG" => "jets", "WSH" => "capitals"
      }.freeze

      # @return [Array<String>] every current team's tri-code.
      # @example
      #   Scoreboard::NHL::TeamLogos.codes.first # => "ANA"
      def self.codes
        FILES.keys
      end

      # The logo name for a team.
      #
      # @param tri_code [String] the NHL's three-letter team code, such as "COL".
      # @return [String, nil] the logo's name, or nil for a code that isn't a current team.
      # @example
      #   Scoreboard::NHL::TeamLogos.name_for("XYZ") # => nil
      def self.name_for(tri_code)
        FILES[tri_code]
      end
    end
  end
end
