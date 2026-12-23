# frozen_string_literal: true

require "fileutils"
require "net/http"
require "open3"
require "rbconfig"
require "timeout"
require "tmpdir"

RSpec.describe "bin/replay_night" do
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

  # The night plays in a thread, whose errors only go to standard error, so nothing but its reads may be there.
  it "plays the night in a browser with --serve" do
    Dir.mktmpdir do |dir|
      FileUtils.cp(File.join(root, "spec/fixtures/replay_game.jsonl"), dir)
      command = [RbConfig.ruby, "-e", "$stdout.sync = true; load ARGV.shift", File.join(root, "bin/replay_night"),
        File.join(root, "spec/fixtures/tiny.bdf"), dir, "--panels", "1,2", "--serve", "0", "--hold", "0.2"]
      Open3.popen3(*command) do |_in, out, err, process|
        port = Timeout.timeout(20) { out.gets.to_s[/127\.0\.0\.1:(\d+)/, 1] }
        frame = Net::HTTP.get_response(URI("http://127.0.0.1:#{port}/frame.png")) if port
        log = Timeout.timeout(20) { Array.new(3) { err.gets } } # both layouts have played by the third read
        Process.kill(:KILL, process.pid) if process.alive?

        expect(log).to all(match(/read took .* \(replay\)$/))
        expect(frame.body).to start_with("\x89PNG".b)
      end
    end
  end
end
