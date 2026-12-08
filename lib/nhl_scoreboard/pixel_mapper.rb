# frozen_string_literal: true

require_relative "error"

module NhlScoreboard
  # Works out the canvas size librgbmatrix will have after `--led-pixel-mapper`, and rejects a bad
  # mapper string. The library itself only prints a warning and carries on unmapped, so the check
  # has to happen here (ADR 0066). The rules follow `lib/pixel-mapper.cc` at the commit pinned in
  # docs/HARDWARE.md; {Matrix.open} checks the result against the size the library reports.
  #
  # A config is mappers separated by `;`, each applied to the result of the one before, with an
  # optional parameter after `:`. Names are case-insensitive.
  #
  # @example
  #   NhlScoreboard::PixelMapper.size("U-mapper", width: 512, height: 64, chain: 8, parallel: 2)
  #   # => [256, 128]
  class PixelMapper
    # @return [Hash{String => Symbol}] each mapper's lower-case name and the method that sizes it.
    MAPPERS = {
      "mirror" => :mirror,
      "remap" => :remap,
      "rotate" => :rotate,
      "stacktorow" => :stack_to_row,
      "u-mapper" => :u_mapper,
      "v-mapper" => :v_mapper
    }.freeze

    # @return [String] the mapper names, as the library spells them.
    NAMES = "Mirror, Remap, Rotate, StackToRow, U-mapper, V-mapper"

    # The canvas size after mapping.
    #
    # @param config [String] the `--led-pixel-mapper` string; empty for no mapping.
    # @param width [Integer] the unmapped width, `cols * chain`.
    # @param height [Integer] the unmapped height, `rows * parallel`.
    # @param chain [Integer] panels in each chain.
    # @param parallel [Integer] parallel chains.
    # @return [Array<Integer>] `[width, height]` of the mapped canvas.
    # @raise [Error] if a mapper is unknown, its parameter is bad, or it can't work with this chain.
    # @example
    #   NhlScoreboard::PixelMapper.size("Rotate:90", width: 128, height: 32, chain: 2, parallel: 1)
    #   # => [32, 128]
    def self.size(config, width:, height:, chain:, parallel:)
      mapper = new(chain: chain, parallel: parallel)
      config.split(";").reject(&:empty?).reduce([width, height]) do |size, one|
        mapper.apply(one, *size)
      end
    end

    # @param chain [Integer] panels in each chain.
    # @param parallel [Integer] parallel chains.
    # @return [PixelMapper] a sizer for one config string.
    # @example
    #   NhlScoreboard::PixelMapper.new(chain: 8, parallel: 2)
    def initialize(chain:, parallel:)
      @chain = chain
      @parallel = parallel
      @remapped = false
    end

    # Sizes one mapper of a config.
    #
    # @param one [String] a name with its optional parameter, such as `"Rotate:90"`.
    # @param width [Integer] the width going in.
    # @param height [Integer] the height going in.
    # @return [Array<Integer>] `[width, height]` coming out.
    # @raise [Error] if the mapper is unknown, its parameter is bad, or it can't work with this chain.
    # @example
    #   NhlScoreboard::PixelMapper.new(chain: 4, parallel: 1).apply("V-mapper", 256, 32) # => [64, 128]
    def apply(one, width, height)
      name, param = one.split(":", 2)
      method = MAPPERS[name.to_s.downcase]
      invalid!(one, "no such mapper (use #{NAMES})") unless method

      send(method, one, param.to_s, width, height)
    end

    private

    def mirror(one, param, width, height)
      invalid!(one, "Mirror takes H or V") unless ["", "h", "v"].include?(param.downcase)

      [width, height]
    end

    def rotate(one, param, width, height)
      angle = param.empty? ? 0 : Integer(param, 10, exception: false)
      invalid!(one, "Rotate takes a multiple of 90 degrees") unless angle && (angle % 90).zero?

      (angle % 180).zero? ? [width, height] : [height, width]
    end

    def u_mapper(one, param, width, height)
      invalid!(one, "U-mapper takes no parameter") unless param.empty?
      invalid!(one, "U-mapper needs an even chain of at least 2, got #{@chain}") unless @chain.even?
      invalid!(one, "U-mapper needs a height that divides by #{@parallel} parallel chains") unless (height % @parallel).zero?

      # The library folds on a 32-column boundary.
      mapped = [(width / 64) * 32, height * 2]
      invalid!(one, "U-mapper needs at least 64 columns to fold, got #{width}") if mapped.first.zero?
      mapped
    end

    def v_mapper(one, param, width, height)
      invalid!(one, "V-mapper takes only Z") unless ["", "z"].include?(param.downcase)

      [width * @parallel / @chain, height * @chain / @parallel]
    end

    def stack_to_row(one, param, width, height)
      invalid!(one, "StackToRow takes Z and F") unless param.match?(/\A[zf, ]*\z/i)

      [width * @parallel, height / @parallel]
    end

    # Remap:WIDTH,HEIGHT|X,Yo|... with one entry per panel, in chain order from the Pi: the panel's
    # top-left corner and which way up it is (n, s, e, w), or x to leave it dark.
    def remap(one, param, width, height)
      invalid!(one, "Remap can only be used once") if @remapped
      @remapped = true

      area, *entries = param.split("|")
      size = area.to_s.match(/\A(\d+),(\d+)\z/)
      invalid!(one, "Remap starts with WIDTH,HEIGHT") unless size
      mapped = size.captures.map(&:to_i)
      invalid!(one, "Remap's width and height must be above 0") unless mapped.all?(&:positive?)
      panels = @chain * @parallel
      invalid!(one, "Remap needs one entry per panel: expected #{panels}, got #{entries.size}") unless entries.size == panels

      check_tiles(one, entries, mapped, width / @chain, height / @parallel)
      mapped
    end

    def check_tiles(one, entries, area, panel_width, panel_height)
      placed = []
      entries.each_with_index do |entry, index|
        x, y, facing = entry.match(/\A(\d+),(\d+)([neswx])\z/i)&.captures
        invalid!(one, "Remap entry #{index + 1} (#{entry.inspect}) isn't X,Y then one of n, s, e, w, x") unless facing
        next if facing.casecmp?("x")

        sideways = "ew".include?(facing.downcase)
        across = sideways ? panel_height : panel_width
        down = sideways ? panel_width : panel_height
        left = x.to_i
        top = y.to_i
        invalid!(one, "Remap entry #{index + 1} (#{entry.inspect}) goes outside #{area.join("x")}") if left + across > area[0] || top + down > area[1]
        overlap = placed.any? { |l, t, a, d| left < l + a && l < left + across && top < t + d && t < top + down }
        invalid!(one, "Remap entry #{index + 1} (#{entry.inspect}) overlaps an earlier panel") if overlap
        placed << [left, top, across, down]
      end
    end

    def invalid!(one, reason)
      raise Error, "invalid pixel mapper #{one.inspect}: #{reason}"
    end
  end
end
