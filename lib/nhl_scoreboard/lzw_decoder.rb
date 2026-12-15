# frozen_string_literal: true

require_relative "error"

module NhlScoreboard
  # The LZW decompression GIF images use (ADR 0084): codes of a growing width, packed least
  # significant bit first, with a clear code that resets the table and an end code.
  #
  # @example
  #   NhlScoreboard::LzwDecoder.decode("\x44\x01".b, min_code_size: 2, size: 1) # => "\x00".b
  module LzwDecoder
    # @return [Integer] the most entries the table holds; GIF codes are at most 12 bits.
    TABLE_LIMIT = 4096

    # Decompresses one GIF image's data.
    #
    # @param data [String] the image's data, with its sub-block lengths taken out.
    # @param min_code_size [Integer] the image's LZW minimum code size, 2 to 8.
    # @param size [Integer] how many bytes the image needs: one palette index a pixel.
    # @return [String] exactly +size+ bytes.
    # @raise [Error] if the code size is out of range, a code isn't in the table, or the data ends
    #   before +size+ bytes.
    # @example
    #   NhlScoreboard::LzwDecoder.decode(data, min_code_size: 8, size: 64 * 32)
    def self.decode(data, min_code_size:, size:)
      raise Error, "bad GIF code size #{min_code_size}" unless min_code_size.between?(2, 8)

      clear = 1 << min_code_size
      roots = Array.new(clear) { |byte| byte.chr.b }.push(nil, nil) # the clear and end codes
      table = roots.dup
      width = min_code_size + 1
      previous = nil
      out = String.new(capacity: size, encoding: Encoding::BINARY)
      buffer = 0
      bits = 0
      position = 0
      while out.bytesize < size
        while bits < width
          byte = data.getbyte(position)
          raise Error, "GIF image data is truncated" unless byte

          buffer |= byte << bits
          bits += 8
          position += 1
        end
        code = buffer & ((1 << width) - 1)
        buffer >>= width
        bits -= width

        if code == clear
          table = roots.dup
          width = min_code_size + 1
          previous = nil
          next
        end
        break if code == clear + 1

        entry = table[code]
        # The one code that may be used before it's in the table: the entry being made right now.
        entry = previous + previous[0] if entry.nil? && previous && code == table.size
        raise Error, "bad GIF code #{code}" unless entry

        out << entry
        if previous && table.size < TABLE_LIMIT
          table << previous + entry[0]
          width += 1 if table.size == (1 << width) && width < 12
        end
        previous = entry
      end
      raise Error, "GIF image data is short" if out.bytesize < size

      out.byteslice(0, size)
    end
  end
end
