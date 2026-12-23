# frozen_string_literal: true

require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::Matrix do
  describe "#check_size!" do
    let(:settings) { Scoreboard::MatrixSettings.new(cols: 64, chain_length: 8, parallel: 2, pixel_mapper_config: "U-mapper") }
    let(:matrix) { described_class.new(:no_pointer, settings) }

    # No librgbmatrix here, so the canvas size and closing are stubbed.
    def library_canvas(width, height)
      allow(matrix).to receive(:canvas).and_return(instance_double(Scoreboard::Canvas, width: width, height: height))
      allow(matrix).to receive(:close)
    end

    it "accepts the canvas the settings expect" do
      library_canvas(256, 128)

      expect(matrix.check_size!).to be_nil
      expect(matrix).not_to have_received(:close)
    end

    it "closes the matrix and raises when the library made another size" do
      library_canvas(1024, 64)

      expect { matrix.check_size! }.to raise_error(Scoreboard::Error, /1024x64 canvas, expected 256x128/)
      expect(matrix).to have_received(:close)
    end
  end
end
