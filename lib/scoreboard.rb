# frozen_string_literal: true

# Entry point for the scoreboard's library code. Requiring it loads no native code: librgbmatrix is
# only loaded when a Matrix is opened (see Scoreboard::Native.load!).
module Scoreboard
end

require_relative "scoreboard/error"
require_relative "scoreboard/native"
require_relative "scoreboard/pixel_mapper"
require_relative "scoreboard/matrix_settings"
require_relative "scoreboard/matrix_flags"
require_relative "scoreboard/canvas"
require_relative "scoreboard/font"
require_relative "scoreboard/matrix"
require_relative "scoreboard/bdf_font"
require_relative "scoreboard/png_encoder"
require_relative "scoreboard/ppm_image"
require_relative "scoreboard/lzw_decoder"
require_relative "scoreboard/gif_image"
require_relative "scoreboard/logo_library"
require_relative "scoreboard/sport"
require_relative "scoreboard/game_key"
require_relative "scoreboard/favorites"
require_relative "scoreboard/sports_option"
require_relative "scoreboard/board_shape"
require_relative "scoreboard/logo_slot"
require_relative "scoreboard/animation_library"
require_relative "scoreboard/animation_overlay"
require_relative "scoreboard/animation_tour"
require_relative "scoreboard/game_events"
require_relative "scoreboard/team_animations"
require_relative "scoreboard/ticker"
require_relative "scoreboard/band_line"
require_relative "scoreboard/stat_rotation"
require_relative "scoreboard/game_recording"
require_relative "scoreboard/night_replay"
require_relative "scoreboard/game_sequence"
require_relative "scoreboard/board_grid"
require_relative "scoreboard/board_layout"
require_relative "scoreboard/bottom_line"
require_relative "scoreboard/game_display"
require_relative "scoreboard/game_picker"
require_relative "scoreboard/day_scores"
require_relative "scoreboard/delayed_games"
require_relative "scoreboard/background_reader"
require_relative "scoreboard/feed"
require_relative "scoreboard/feed_reader"
require_relative "scoreboard/main_loop"
require_relative "scoreboard/fake_canvas"
require_relative "scoreboard/fake_matrix"
require_relative "scoreboard/preview_server"
require_relative "scoreboard/served_display"
require_relative "scoreboard/mirrored_canvas"
require_relative "scoreboard/mirrored_matrix"
require_relative "scoreboard/live_preview"
require_relative "scoreboard/nhl"
require_relative "scoreboard/nfl"

module Scoreboard
  # The sports the commands can show, by the name `--sports` takes; each answers +feed+.
  SPORTS = {nhl: NHL, nfl: NFL}.freeze
end
