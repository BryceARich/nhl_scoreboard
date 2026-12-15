# frozen_string_literal: true

require "nhl_scoreboard"

RSpec.describe "the committed team animations" do
  root = File.expand_path("../assets/animations", __dir__)
  events = %w[goal penalty_kill power_play win]

  it "has all four Avalanche events" do
    expect(Dir.children(File.join(root, "avalanche")).sort).to eq(events.map { |event| "#{event}.gif" })
  end

  it "keeps each file under a team's logo name, named after an event" do
    paths = Dir.glob("*/*", base: root)

    expect(paths.map { |path| File.dirname(path) } - NhlScoreboard::TeamLogos::FILES.values).to be_empty
    expect(paths.map { |path| File.basename(path) } - events.map { |event| "#{event}.gif" }).to be_empty
  end

  it "holds only 64×32 GIFs" do
    headers = Dir.glob("*/*.gif", base: root).map { |path| File.binread(File.join(root, path), 10).unpack("a6vv") }

    expect(headers.uniq).to eq([["GIF89a", 64, 32]])
  end
end
