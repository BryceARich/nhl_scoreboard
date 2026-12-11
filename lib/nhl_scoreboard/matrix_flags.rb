# frozen_string_literal: true

require "optparse"

module NhlScoreboard
  # The panel-layout flags `bin/scoreboard` and `bin/replay_night --hardware` share, named as
  # librgbmatrix names them.
  #
  # @example
  #   panels = {}
  #   OptionParser.new { |opts| NhlScoreboard::MatrixFlags.define(opts, panels) }.parse!
  #   NhlScoreboard::MatrixSettings.new(**panels)
  class MatrixFlags
    # Adds `--led-rows`, `--led-cols`, `--led-chain`, `--led-parallel` and `--led-pixel-mapper`.
    #
    # @param opts [OptionParser] the parser to add the flags to.
    # @param settings [Hash] filled with {MatrixSettings} keyword arguments for the flags given.
    # @return [OptionParser] the parser.
    # @example
    #   NhlScoreboard::MatrixFlags.define(OptionParser.new, {})
    def self.define(opts, settings)
      defaults = MatrixSettings.new
      opts.on("--led-rows N", Integer, "rows per panel (default #{defaults.rows})") { |n| settings[:rows] = n }
      opts.on("--led-cols N", Integer, "columns per panel (default #{defaults.cols})") { |n| settings[:cols] = n }
      opts.on("--led-chain N", Integer, "panels in each chain (default #{defaults.chain_length})") { |n| settings[:chain_length] = n }
      opts.on("--led-parallel N", Integer, "parallel chains on the Pi (default #{defaults.parallel})") { |n| settings[:parallel] = n }
      opts.on("--led-pixel-mapper MAPPERS", "how the chained panels are arranged, such as U-mapper (default: one row); docs/HARDWARE.md") { |s| settings[:pixel_mapper_config] = s }
      opts
    end
  end
end
