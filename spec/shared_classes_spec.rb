# frozen_string_literal: true

# The classes every sport shares can't know about one (C1-76, ADR 0159). Hockey's own are in
# lib/scoreboard/nhl/ and nhl.rb. An @example in a comment may name a team or a league.
RSpec.describe "the shared classes" do
  root = File.expand_path("../lib/scoreboard", __dir__)
  hockey = /hockey|nhl|puck|skater|goalie|\bgoals?\b|\bshots?\b|power.?play|penalt|shootout|faceoff/i

  # A file's lines, numbered, without its @example blocks.
  def lines_outside_examples(path)
    in_example = false
    File.readlines(path, chomp: true).each_with_index.filter_map do |line, index|
      in_example = false unless line.match?(/\A\s*#/)
      in_example = false if in_example && line.match?(/\A\s*# ?\S/)
      in_example = true if line.include?("@example")
      "#{File.basename(path)}:#{index + 1}: #{line.strip}" unless in_example
    end
  end

  it "don't mention hockey" do
    paths = Dir.glob("*.rb", base: root) - ["nhl.rb"]
    expect(paths).to include("main_loop.rb", "game_display.rb")

    expect(paths.flat_map { |path| lines_outside_examples(File.join(root, path)) }.grep(hockey)).to eq([])
  end
end
