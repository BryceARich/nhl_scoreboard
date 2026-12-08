# frozen_string_literal: true

require "open3"
require "rbconfig"

RSpec.describe "bin/scoreboard --check" do
  root = File.expand_path("../..", __dir__)

  # Runs the script with the panel flags; --check stops before it needs a font, panels or root.
  def check(root, *args)
    Open3.capture3(RbConfig.ruby, File.join(root, "bin/scoreboard"), "unused.bdf", "--check", *args)
  end

  it "lays out one row of two boards by default" do
    out, err, status = check(root)

    expect(status).to be_success, err
    expect(out).to eq("128x32 panels, 2 boards, 2 per row\n")
  end

  it "lays out 16 boards in 4 columns on a 4x4 wall" do
    out, err, status = check(root, "--led-cols=64", "--led-chain=8", "--led-parallel=2", "--led-pixel-mapper=U-mapper")

    expect(status).to be_success, err
    expect(out).to eq("256x128 panels, 16 boards, 4 per row\n")
  end

  it "rejects an invalid mapper with its message, not a backtrace" do
    _out, err, status = check(root, "--led-pixel-mapper", "Snake")

    expect(status).not_to be_success
    expect(err).to start_with('invalid pixel mapper "Snake": no such mapper')
    expect(err.lines.size).to eq(1)
  end
end
