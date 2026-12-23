# frozen_string_literal: true

require "tmpdir"
require_relative "../../lib/scoreboard"

RSpec.describe Scoreboard::LogoLibrary do
  let(:logos) { described_class.load }

  it "loads the 34 NHL and 32 NFL logos, each pre-sized to 20×20" do
    expect(logos.keys.partition { |name| name.start_with?("nfl/") }.map(&:size)).to eq([32, 34])
    expect(logos.values.map { |logo| [logo.width, logo.height] }.uniq).to eq([[20, 20]])
  end

  it "names each logo after its file" do
    expect(logos).to include("avalanche", "redwings", "mapleleafs", "kraken", "mammoth", "mightyducks")
  end

  it "names a logo in a folder with the folder, so two sports can have one team name" do
    Dir.mktmpdir do |directory|
      ["jets.ppm", "nfl/jets.ppm"].each do |file|
        path = File.join(directory, file)
        FileUtils.mkdir_p(File.dirname(path))
        FileUtils.cp(File.join(described_class::DIRECTORY, "jets.ppm"), path)
      end

      expect(described_class.load(directory).keys).to contain_exactly("jets", "nfl/jets")
    end
  end

  it "draws every logo onto the 128×32 canvas" do
    logos.each_value do |logo|
      canvas = Scoreboard::FakeCanvas.new(width: 128, height: 32)
      expect { logo.draw(canvas, 54, 6) }.not_to raise_error
      drawn = (6...26).any? { |y| (54...74).any? { |x| canvas.pixel(x, y) != [0, 0, 0] } }
      expect(drawn).to be(true)
    end
  end

  it "raises when the directory is missing" do
    expect { described_class.load("/nope") }.to raise_error(Scoreboard::Error, /not found/)
  end
end
