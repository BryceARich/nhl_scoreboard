# frozen_string_literal: true

require_relative "../../lib/scoreboard"
require_relative "../support/gif_builder"
require "stringio"
require "tmpdir"

RSpec.describe Scoreboard::AnimationLibrary do
  around do |example|
    Dir.mktmpdir do |dir|
      @dir = dir
      example.run
    end
  end

  let(:logger) { StringIO.new }
  let(:library) { described_class.new(@dir, logger: logger) }

  def write(path, bytes = GifBuilder.build(width: 64, height: 32, frames: [{pixels: [1] * 2048}]))
    full = File.join(@dir, path)
    Dir.mkdir(File.dirname(full)) unless File.directory?(File.dirname(full))
    File.binwrite(full, bytes)
  end

  it "finds <logo name>/<event>.gif for a team's code, and reads it once" do
    write("avalanche/goal.gif")
    found = library.find(Scoreboard::NHL::SPORT, "COL", :goal)

    expect(found.width).to eq(64)
    expect(library.find(Scoreboard::NHL::SPORT, "COL", "goal")).to equal(found)
    expect(logger.string).to be_empty
  end

  it "says whether a file is there without reading it" do
    write("avalanche/goal.gif", "not a gif")

    expect(library.exist?(Scoreboard::NHL::SPORT, "COL", :goal)).to be(true)
    expect(library.exist?(Scoreboard::NHL::SPORT, "COL", :win)).to be(false)
    expect(library.exist?(Scoreboard::NHL::SPORT, "XYZ", :goal)).to be(false)
    expect(logger.string).to be_empty
  end

  it "reads a file again each time with keep: false" do
    write("avalanche/goal.gif")
    library = described_class.new(@dir, logger: logger, keep: false)

    expect(library.find(Scoreboard::NHL::SPORT, "COL", :goal)).not_to equal(library.find(Scoreboard::NHL::SPORT, "COL", :goal))
  end

  it "has the committed Avalanche animations by default" do
    library = described_class.new(logger: logger)

    expect(Scoreboard::NHL::SPORT.events.map { |event| library.find(Scoreboard::NHL::SPORT, "COL", event) }).to all(be_a(Scoreboard::GifImage))
  end

  it "logs a missing file once and gives nil" do
    3.times { expect(library.find(Scoreboard::NHL::SPORT, "COL", "goal")).to be_nil }

    expect(logger.string.lines.size).to eq(1)
    expect(logger.string).to include("avalanche/goal.gif")
  end

  it "logs a broken file once and gives nil" do
    write("avalanche/win.gif", "GIF89a, cut short")
    2.times { expect(library.find(Scoreboard::NHL::SPORT, "COL", "win")).to be_nil }

    expect(logger.string.lines.size).to eq(1)
    expect(logger.string).to include("win.gif")
  end

  it "skips a GIF that isn't a board's 64×32 block" do
    write("avalanche/goal.gif", GifBuilder.build(width: 2, height: 2, frames: [{pixels: [1] * 4}]))

    expect(library.find(Scoreboard::NHL::SPORT, "COL", "goal")).to be_nil
    expect(logger.string).to include("2x2")
  end

  it "gives nil for a team or event it doesn't know, without looking outside its directory" do
    expect(library.find(Scoreboard::NHL::SPORT, "XYZ", "goal")).to be_nil
    expect(library.find(Scoreboard::NHL::SPORT, "COL", "../../secret")).to be_nil
    expect(logger.string.lines.size).to eq(2)
  end
end
