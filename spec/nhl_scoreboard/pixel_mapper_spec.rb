# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

# The expected sizes were checked against lib/pixel-mapper.cc at the pinned librgbmatrix commit.
RSpec.describe NhlScoreboard::PixelMapper do
  # Sixteen 64x32 panels on one chain, snaked from the top right with every other row upside down.
  snake = "Remap:256,128|192,0n|128,0n|64,0n|0,0n|0,32s|64,32s|128,32s|192,32s|" \
          "192,64n|128,64n|64,64n|0,64n|0,96s|64,96s|128,96s|192,96s"

  def size(config, chain:, parallel: 1, cols: 64, rows: 32)
    described_class.size(config, width: cols * chain, height: rows * parallel, chain: chain, parallel: parallel)
  end

  it "leaves the size alone with no mapper" do
    expect(size("", chain: 16)).to eq([1024, 32])
  end

  it "folds each chain once with U-mapper" do
    expect(size("U-mapper", chain: 16)).to eq([512, 64])
    expect(size("U-mapper", chain: 8, parallel: 2)).to eq([256, 128])
    expect(size("u-MAPPER", chain: 6, cols: 32)).to eq([96, 64])
  end

  it "sizes the 16-panel snake on one chain with Remap" do
    expect(size(snake, chain: 16)).to eq([256, 128])
  end

  it "sizes the other mappers, applying them in order" do
    expect(size("V-mapper", chain: 4)).to eq([64, 128])
    expect(size("V-mapper:Z", chain: 4, parallel: 2)).to eq([128, 128])
    expect(size("StackToRow:Z", chain: 4, parallel: 2)).to eq([512, 32])
    expect(size("Mirror:H", chain: 2)).to eq([128, 32])
    expect(size("Rotate:90", chain: 2)).to eq([32, 128])
    expect(size("U-mapper;Rotate:90", chain: 8, parallel: 2)).to eq([128, 256])
  end

  it "sizes the wall in docs/HARDWARE.md, as two chains of 8 or one of 16" do
    wall = "Remap:256,128|0,0s|64,0s|128,0s|192,0s|192,32n|128,32n|64,32n|0,32n" \
           "|0,64s|64,64s|128,64s|192,64s|192,96n|128,96n|64,96n|0,96n"

    expect(File.read(File.expand_path("../../docs/HARDWARE.md", __dir__))).to include(wall)
    expect(size(wall, chain: 8, parallel: 2)).to eq([256, 128])
    expect(size(wall, chain: 16)).to eq([256, 128])
  end

  it "rejects an unknown mapper, naming the ones there are" do
    expect { size("Umapper", chain: 8) }
      .to raise_error(NhlScoreboard::Error, /invalid pixel mapper "Umapper": no such mapper \(use .*U-mapper/)
  end

  it "rejects a parameter the mapper can't read" do
    expect { size("Rotate:45", chain: 2) }.to raise_error(NhlScoreboard::Error, /multiple of 90/)
    expect { size("Mirror:X", chain: 2) }.to raise_error(NhlScoreboard::Error, /H or V/)
    expect { size("V-mapper:Y", chain: 2) }.to raise_error(NhlScoreboard::Error, /only Z/)
    expect { size("StackToRow:Q", chain: 2) }.to raise_error(NhlScoreboard::Error, /Z and F/)
    expect { size("U-mapper:2", chain: 2) }.to raise_error(NhlScoreboard::Error, /no parameter/)
  end

  it "rejects U-mapper on an odd chain, or one too short to fold" do
    expect { size("U-mapper", chain: 3) }.to raise_error(NhlScoreboard::Error, /even chain/)
    expect { size("U-mapper", chain: 2, cols: 16) }.to raise_error(NhlScoreboard::Error, /at least 64 columns/)
  end

  it "rejects a Remap that doesn't place every panel once, inside the wall" do
    expect { size("Remap", chain: 2) }.to raise_error(NhlScoreboard::Error, /WIDTH,HEIGHT/)
    expect { size("Remap:128,32|0,0n", chain: 2) }.to raise_error(NhlScoreboard::Error, /expected 2, got 1/)
    expect { size("Remap:128,32|0,0n|64,0q", chain: 2) }.to raise_error(NhlScoreboard::Error, /entry 2/)
    expect { size("Remap:128,32|0,0n|96,0n", chain: 2) }.to raise_error(NhlScoreboard::Error, /outside 128x32/)
    expect { size("Remap:128,32|0,0n|32,0s", chain: 2) }.to raise_error(NhlScoreboard::Error, /overlaps/)
    expect { size("Remap:128,32|0,0n|64,0n;Remap:128,32|0,0n|64,0n", chain: 2) }
      .to raise_error(NhlScoreboard::Error, /only be used once/)
  end

  it "allows a Remap panel that's left dark or turned sideways" do
    expect(size("Remap:64,32|0,0n|0,0x", chain: 2)).to eq([64, 32])
    expect(size("Remap:64,64|0,0e|32,0w", chain: 2)).to eq([64, 64])
  end
end
