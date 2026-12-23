# frozen_string_literal: true

module Scoreboard
  module NFL
    # Each NFL team's two colors as the panels show them, by its code: the main color and the accent.
    # `sports_ingest` keeps the real ones. Here dark colors are brighter shades of themselves, and a
    # team whose primary is black leads with its other color (the Raiders in silver, the Steelers in
    # gold). The Texans' near-black blue is a bright blue, beside their red (ADR 0163). The art tool
    # reads this table, so draw the animations again after a change.
    #
    # @example
    #   Scoreboard::NFL::TeamColors.rgb_for("PIT") # => [255, 182, 18]
    module TeamColors
      # @return [Hash{String => Array<Array<Integer>>}] code to `[main, accent]`, each `[r, g, b]`.
      PAIRS = {
        "ARI" => [[200, 16, 56], [255, 255, 255]], "ATL" => [[210, 25, 50], [255, 255, 255]],
        "BAL" => [[105, 65, 215], [225, 170, 40]], "BUF" => [[0, 80, 200], [225, 30, 30]],
        "CAR" => [[0, 133, 202], [255, 255, 255]], "CHI" => [[30, 70, 160], [230, 75, 0]],
        "CIN" => [[251, 79, 20], [255, 255, 255]], "CLE" => [[255, 60, 0], [150, 90, 30]],
        "DAL" => [[25, 90, 180], [176, 183, 188]], "DEN" => [[252, 76, 2], [30, 75, 165]],
        "DET" => [[0, 118, 182], [187, 187, 187]], "GB" => [[40, 130, 70], [255, 182, 18]],
        "HOU" => [[30, 100, 230], [235, 0, 40]], "IND" => [[0, 90, 200], [255, 255, 255]],
        "JAX" => [[0, 140, 160], [215, 162, 42]], "KC" => [[227, 24, 55], [255, 184, 28]],
        "LAC" => [[0, 128, 198], [255, 194, 14]], "LAR" => [[0, 75, 200], [255, 209, 0]],
        "LV" => [[165, 172, 175], [255, 255, 255]], "MIA" => [[0, 142, 151], [252, 76, 2]],
        "MIN" => [[110, 55, 190], [255, 198, 47]], "NE" => [[25, 80, 170], [210, 20, 55]],
        "NO" => [[211, 188, 141], [255, 255, 255]], "NYG" => [[20, 80, 190], [210, 35, 65]],
        "NYJ" => [[25, 140, 90], [255, 255, 255]], "PHI" => [[0, 125, 135], [190, 195, 200]],
        "PIT" => [[255, 182, 18], [255, 255, 255]], "SEA" => [[30, 80, 160], [105, 190, 40]],
        "SF" => [[200, 20, 20], [179, 153, 93]], "TB" => [[200, 28, 54], [140, 128, 118]],
        "TEN" => [[68, 149, 210], [255, 255, 255]], "WSH" => [[150, 35, 45], [255, 182, 18]]
      }.freeze

      # @return [Array<Integer>] the color for a code that isn't a current team: white.
      DEFAULT_RGB = [255, 255, 255].freeze

      # A team's main color.
      #
      # @param tri_code [String] the team's code, such as "DEN".
      # @return [Array<Integer>] `[r, g, b]`; white for a code that isn't a current team.
      # @example
      #   Scoreboard::NFL::TeamColors.rgb_for("XYZ") # => [255, 255, 255]
      def self.rgb_for(tri_code)
        PAIRS.fetch(tri_code, [DEFAULT_RGB]).first
      end
    end
  end
end
