# frozen_string_literal: true

require_relative "error"

module NhlScoreboard
  # Checks colour channels for {Canvas} and {FakeCanvas}, so both raise the same error for a bad
  # channel. A channel is an integer from 0 to 255.
  #
  # @example
  #   NhlScoreboard::ColorCheck.check!(255, 0, 0) # => nil
  #   NhlScoreboard::ColorCheck.check!(256, 0, 0) # raises Error
  module ColorCheck
    # @param channels [Array<Integer>] the red, green and blue channels to check.
    # @return [nil]
    # @raise [Error] if any channel is outside 0..255.
    # @example
    #   NhlScoreboard::ColorCheck.check!(0, 128, 255)
    def self.check!(*channels)
      channels.each do |channel|
        raise Error, "color channel must be 0..255, got #{channel}" unless (0..255).cover?(channel)
      end
      nil
    end
  end
end
