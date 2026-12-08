# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::MatrixSettings do
  describe "defaults" do
    subject(:settings) { described_class.new }

    it "uses the two-panel layout from docs/RESUME.md" do
      expect(settings.rows).to eq(32)
      expect(settings.cols).to eq(32)
      expect(settings.chain_length).to eq(4)
      expect(settings.parallel).to eq(1)
      expect(settings.hardware_mapping).to eq("regular")
      expect(settings.gpio_slowdown).to eq(2)
    end

    it "is 128 columns wide" do
      expect(settings.width).to eq(128)
    end
  end

  describe "canvas size" do
    def size_of(**options)
      settings = described_class.new(**options)
      [settings.width, settings.height]
    end

    it "is one long strip for a single chain" do
      expect(size_of(cols: 64, chain_length: 16)).to eq([1024, 32])
    end

    it "stacks parallel chains" do
      expect(size_of(cols: 64, chain_length: 4, parallel: 3)).to eq([256, 96])
    end

    it "is folded by U-mapper, giving a 4x4 wall of 16 boards from two chains of 8" do
      width, height = size_of(cols: 64, chain_length: 8, parallel: 2, pixel_mapper_config: "U-mapper")
      grid = NhlScoreboard::BoardGrid.for_canvas(width: width, height: height)

      expect([width, height]).to eq([256, 128])
      expect([grid.boards, grid.columns, grid.rows]).to eq([16, 4, 4])
    end

    it "gives two rows of 8 from one chain of 16, since U-mapper folds only once" do
      expect(size_of(cols: 64, chain_length: 16, pixel_mapper_config: "U-mapper")).to eq([512, 64])
    end

    it "sizes the fake matrix's canvas the same way" do
      settings = described_class.new(cols: 64, chain_length: 8, parallel: 2, pixel_mapper_config: "U-mapper")
      canvas = NhlScoreboard::FakeMatrix.new(settings).canvas

      expect([canvas.width, canvas.height]).to eq([256, 128])
    end
  end

  describe "#native_options" do
    subject(:options) { described_class.new(rows: 16, chain_length: 2).native_options }

    it "fills the C options struct from the settings" do
      expect(options[:rows]).to eq(16)
      expect(options[:cols]).to eq(32)
      expect(options[:chain_length]).to eq(2)
      expect(options[:parallel]).to eq(1)
    end

    it "points hardware_mapping at the mapping name" do
      expect(options[:hardware_mapping].get_string(0)).to eq("regular")
    end

    it "passes the refresh-rate cap through, 0 meaning the library's default" do
      expect(options[:limit_refresh_rate_hz]).to eq(0)
      expect(described_class.new(limit_refresh_rate_hz: 120).native_options[:limit_refresh_rate_hz]).to eq(120)
    end

    it "passes the pixel mapper through, and leaves it unset without one" do
      mapped = described_class.new(pixel_mapper_config: "U-mapper").native_options

      expect(mapped[:pixel_mapper_config].get_string(0)).to eq("U-mapper")
      expect(options[:pixel_mapper_config].null?).to be(true)
    end

    it "leaves unset options at zero, so the library uses its defaults" do
      expect(options[:brightness]).to eq(0)
      expect(options[:led_rgb_sequence].null?).to be(true)
    end
  end

  describe "#native_runtime_options" do
    subject(:options) { described_class.new(gpio_slowdown: 3).native_runtime_options }

    it "sets the GPIO slowdown and turns GPIO setup on" do
      expect(options[:gpio_slowdown]).to eq(3)
      expect(options[:do_gpio_init]).to be(true)
    end

    it "keeps daemon mode and privilege dropping off" do
      expect(options[:daemon]).to eq(0)
      expect(options[:drop_privileges]).to eq(-1)
    end
  end

  describe "validation" do
    it "rejects a count below 1" do
      expect { described_class.new(rows: 0) }.to raise_error(NhlScoreboard::Error, /rows/)
      expect { described_class.new(chain_length: 0) }.to raise_error(NhlScoreboard::Error, /chain_length/)
    end

    it "rejects an invalid pixel mapper" do
      expect { described_class.new(pixel_mapper_config: "Snake") }
        .to raise_error(NhlScoreboard::Error, /invalid pixel mapper "Snake"/)
    end

    it "rejects a negative GPIO slowdown" do
      expect { described_class.new(gpio_slowdown: -1) }.to raise_error(NhlScoreboard::Error, /gpio_slowdown/)
    end

    it "rejects a negative refresh-rate cap" do
      expect { described_class.new(limit_refresh_rate_hz: -1) }.to raise_error(NhlScoreboard::Error, /limit_refresh_rate_hz/)
    end
  end
end
