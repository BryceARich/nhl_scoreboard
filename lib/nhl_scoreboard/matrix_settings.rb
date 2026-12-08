# frozen_string_literal: true

require_relative "error"
require_relative "pixel_mapper"
require_relative "native/matrix_options"
require_relative "native/runtime_options"

module NhlScoreboard
  # The panel layout the scoreboard runs with, as the C library's options. The defaults are the
  # two-panel setup in docs/RESUME.md: 128×32 as four 32-column units, `regular` wiring and GPIO
  # slowdown 2. A wall of panels is described with `parallel` and `pixel_mapper_config`
  # (docs/HARDWARE.md), and {#width} and {#height} give the canvas after mapping.
  #
  # @example
  #   settings = NhlScoreboard::MatrixSettings.new(gpio_slowdown: 3)
  #   settings.rows # => 32
  class MatrixSettings
    # @return [Integer] rows per panel (`--led-rows`).
    attr_reader :rows
    # @return [Integer] columns per panel, or per 32-column unit (`--led-cols`).
    attr_reader :cols
    # @return [Integer] number of units daisy-chained (`--led-chain`).
    attr_reader :chain_length
    # @return [Integer] parallel chains on the Pi (`--led-parallel`).
    attr_reader :parallel
    # @return [String] hardware mapping name (`--led-gpio-mapping`).
    attr_reader :hardware_mapping
    # @return [Integer] GPIO slowdown; higher is safer on a fast Pi (`--led-slowdown-gpio`).
    attr_reader :gpio_slowdown
    # @return [Integer] cap on the panels' refresh rate in Hz, 0 for the library's own default
    #   (`--led-limit-refresh-rate-hz`). Lower it if the panels flicker or the Pi is busy.
    attr_reader :limit_refresh_rate_hz
    # @return [String] how chained panels are arranged, empty for a plain row (`--led-pixel-mapper`).
    attr_reader :pixel_mapper_config
    # @return [Integer] the canvas width in pixels, after the pixel mapper.
    attr_reader :width
    # @return [Integer] the canvas height in pixels, after the pixel mapper.
    attr_reader :height

    # Builds settings. Every argument has the RESUME default, so `new` gives the real panels.
    #
    # @param rows [Integer] rows per panel.
    # @param cols [Integer] columns per 32-column unit.
    # @param chain_length [Integer] daisy-chained units; 4 × 32 columns is 128.
    # @param parallel [Integer] parallel chains on the Pi.
    # @param hardware_mapping [String] wiring name, `"regular"` for the RESUME wiring.
    # @param gpio_slowdown [Integer] GPIO slowdown, 0 for none.
    # @param limit_refresh_rate_hz [Integer] refresh-rate cap in Hz, 0 for the library's default.
    # @param pixel_mapper_config [String] the pixel mappers, such as `"U-mapper"`; see {PixelMapper}.
    # @return [MatrixSettings] the settings.
    # @raise [Error] if a count is below 1, the slowdown or refresh cap is negative, or the mapper is
    #   invalid.
    # @example
    #   NhlScoreboard::MatrixSettings.new.chain_length # => 4
    def initialize(rows: 32, cols: 32, chain_length: 4, parallel: 1,
      hardware_mapping: "regular", gpio_slowdown: 2, limit_refresh_rate_hz: 0, pixel_mapper_config: "")
      {rows: rows, cols: cols, chain_length: chain_length, parallel: parallel}.each do |name, value|
        raise Error, "#{name} must be at least 1, got #{value}" if value < 1
      end
      raise Error, "gpio_slowdown can't be negative, got #{gpio_slowdown}" if gpio_slowdown.negative?
      raise Error, "limit_refresh_rate_hz can't be negative, got #{limit_refresh_rate_hz}" if limit_refresh_rate_hz.negative?

      @rows = rows
      @cols = cols
      @chain_length = chain_length
      @parallel = parallel
      @hardware_mapping = hardware_mapping
      @gpio_slowdown = gpio_slowdown
      @limit_refresh_rate_hz = limit_refresh_rate_hz
      @pixel_mapper_config = pixel_mapper_config
      @width, @height = PixelMapper.size(pixel_mapper_config,
        width: cols * chain_length, height: rows * parallel, chain: chain_length, parallel: parallel)
    end

    # The matrix options struct for `led_matrix_create_from_options_and_rt_options`.
    #
    # @return [Native::MatrixOptions] the filled struct; keep a reference to it while in use.
    # @example
    #   NhlScoreboard::MatrixSettings.new.native_options[:rows] # => 32
    def native_options
      Native::MatrixOptions.new.tap do |options|
        options[:rows] = rows
        options[:cols] = cols
        options[:chain_length] = chain_length
        options[:parallel] = parallel
        options[:limit_refresh_rate_hz] = limit_refresh_rate_hz
        options.use_hardware_mapping(hardware_mapping)
        options.use_pixel_mapper_config(pixel_mapper_config) unless pixel_mapper_config.empty?
      end
    end

    # The runtime options struct for `led_matrix_create_from_options_and_rt_options`.
    #
    # @return [Native::RuntimeOptions] the filled struct.
    # @example
    #   NhlScoreboard::MatrixSettings.new.native_runtime_options[:gpio_slowdown] # => 2
    def native_runtime_options
      Native::RuntimeOptions.new.tap do |options|
        options[:gpio_slowdown] = gpio_slowdown
        options[:do_gpio_init] = true
        # -1 turns dropping privileges off. The C library copies only non-zero values, so 0 would keep
        # its default (drop to `daemon`), and the scoreboard would then lose access to the checkout.
        options[:drop_privileges] = -1
      end
    end
  end
end
