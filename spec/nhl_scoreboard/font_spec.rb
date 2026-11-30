# frozen_string_literal: true

require "tmpdir"
require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::Font do
  describe ".load" do
    it "raises a clear Error for a missing file, before touching librgbmatrix" do
      expect { described_class.load("/nonexistent/7x13.bdf") }
        .to raise_error(NhlScoreboard::Error, %r{font file not found: /nonexistent/7x13\.bdf})
    end
  end

  describe "#close" do
    it "frees the font once, then does nothing" do
      font = described_class.new(FFI::Pointer::NULL)
      allow(NhlScoreboard::Native).to receive(:delete_font)

      font.close
      font.close

      expect(NhlScoreboard::Native).to have_received(:delete_font).once
      expect(font.pointer).to be_nil
    end
  end

  describe "#character_width" do
    let(:font) { described_class.new(FFI::Pointer.new(1)) }

    it "asks librgbmatrix for the character's width" do
      allow(NhlScoreboard::Native).to receive(:character_width_font).with(font.pointer, 32).and_return(5)

      expect(font.character_width(" ".ord)).to eq(5)
    end

    it "is nil when librgbmatrix doesn't have the character" do
      allow(NhlScoreboard::Native).to receive(:character_width_font).and_return(-1)

      expect(font.character_width(" ".ord)).to be_nil
    end

    it "raises once the font is closed" do
      closed = described_class.new(nil)

      expect { closed.character_width(32) }.to raise_error(NhlScoreboard::Error, /font is closed/)
    end
  end
end
