# frozen_string_literal: true

require "fileutils"
require "open3"
require "rbconfig"
require "tmpdir"

RSpec.describe "bin/replay_night --png" do
  root = File.expand_path("../..", __dir__)

  # Runs the script on a copy of the synthetic recording, in a folder outside the repo, and yields
  # the exit status, standard error and the PNG's path.
  def render(root, *args)
    Dir.mktmpdir do |dir|
      games = File.join(dir, "game")
      Dir.mkdir(games)
      FileUtils.cp(File.join(root, "spec/fixtures/replay_game.jsonl"), games)
      png = File.join(dir, "board.png")
      _out, err, status = Open3.capture3(RbConfig.ruby, File.join(root, "bin/replay_night"),
        File.join(root, "spec/fixtures/tiny.bdf"), games, "--panels", "1", "--png", png, *args)
      yield status, err, png
    end
  end

  # The width and height in a PNG's header.
  def png_size(path)
    File.binread(path, 8, 16).unpack("NN")
  end

  it "writes one pixel per LED by default" do
    render(root) do |status, err, png|
      expect(status).to be_success, err
      expect(png_size(png)).to eq([64, 32])
    end
  end

  it "makes each LED a square of --scale pixels" do
    render(root, "--scale", "8") do |status, err, png|
      expect(status).to be_success, err
      expect(png_size(png)).to eq([512, 256])
    end
  end

  it "refuses panel flags without --hardware" do
    render(root, "--led-chain", "8") do |status, err, _png|
      expect(status).not_to be_success
      expect(err).to include("the --led-* flags need --hardware")
    end
  end

  it "refuses a scale below 1" do
    render(root, "--scale", "0") do |status, err, png|
      expect(status).not_to be_success
      expect(err).to include("--scale must be at least 1")
      expect(File.exist?(png)).to be(false)
    end
  end
end
