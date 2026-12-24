# frozen_string_literal: true

require "stringio"
require "tmpdir"

# What the shared classes ask of a sport's parts and of its games' states (ADR 0159, and the list on
# Scoreboard::Sport). Every sport's spec includes it, and gives:
#
# - +sport+: the Scoreboard::Sport.
# - +live+: a game being played, with a clock and at least one ticker item.
# - +final+: a finished game.
# - +corrected+: +live+ with a detail of each ticker item changed, as its feed corrects one.
# - +payload+: a finished game's plays, as its feed gives them.
# Every sport passes these. One that has no ticker, events or replays yet uses this alone.
RSpec.shared_examples "a sport's board" do
  let(:font) { Scoreboard::BdfFont.load(File.expand_path("../fixtures/blocks.bdf", __dir__)) }
  let(:states) { [live, final] }
  let(:teams) { states.flat_map { |state| [state.home_team, state.away_team] } }

  # Draws on the second of two boards and returns the lit pixels, so drawing outside its own board shows.
  def lit(height)
    canvas = Scoreboard::FakeMatrix.new(Scoreboard::MatrixSettings.new(rows: 64, cols: 64, chain_length: 3)).offscreen_canvas
    yield canvas
    (0...192).to_a.product((0...64).to_a).reject { |x, y| canvas.pixel(x, y) == [0, 0, 0] }
      .partition { |x, y| (64...128).cover?(x) && (32...32 + height).cover?(y) }
  end

  it "has a logo name, a color, a name and events for its teams" do
    expect(sport.team_codes).to include(*teams.map(&:tri_code))
    sport.team_codes.each do |code|
      expect(sport.logo_name(code)).to be_a(String)
      expect(sport.color(code)).to match([Integer, Integer, Integer])
      expect(sport.team_name(code)).to be_a(String)
    end
    expect(sport.events).to all(be_a(String))
  end

  it "has states that say whose they are, the score, and whether they're live or over" do
    expect(states.map(&:sport)).to all(equal(sport))
    expect(teams.map(&:score)).to all(be_an(Integer))
    expect(states.map(&:live?)).to eq([true, false])
    expect(states.map(&:final?)).to eq([false, true])
  end

  it "can be recorded and read back" do
    Dir.mktmpdir do |directory|
      path = File.join(directory, "game.jsonl")
      states.each_with_index { |state, index| Scoreboard::GameRecording.append(path, state, at: index) }

      expect(Scoreboard::GameRecording.read(path, sport: sport).map(&:state)).to eq(states)
    end
  end

  it "raises the app's own error for a recorded state with nothing in it" do
    expect { sport.state_from({}) }.to raise_error(Scoreboard::Error)
  end

  it "can be shown by the demos" do
    code = live.home_team.tri_code
    logos = Scoreboard::GameSequence.cycle_home_logos(live).first(2)

    expect(logos.map { |state| state.home_team.tri_code }).to eq(sport.team_codes.first(2))
    expect(Scoreboard::GameSequence.countdown(live).first(2).map(&:clock)).to match([live.clock, /\A\d+:\d\d\z/])
    expect(live.home_team.tri_code).to eq(code)
  end

  it "draws its board inside the board, at any time" do
    [0.0, 0.5, 1234.5].product(states).each do |now, state|
      layout = Scoreboard::BoardLayout.new(font)
      inside, outside = lit(Scoreboard::BoardShape::HEIGHT) { |canvas| layout.draw(canvas, state, home_logo: nil, away_logo: nil, x: 64, y: 32, now: now) }

      expect(inside).not_to be_empty
      expect(outside).to be_empty
    end
  end

  it "draws its bottom line inside the band under the board" do
    line = sport.new_bottom_line(font)
    states.each do |state|
      _, outside = lit(32) { |canvas| line.draw(canvas, state, tick: 1, x: 64, top: 32 + Scoreboard::BoardShape::HEIGHT) }

      expect(line.rotates?(state)).to be(true).or be(false)
      expect(outside).to be_empty
    end
  end
end

RSpec.shared_examples "a sport" do
  include_examples "a sport's board"

  it "has ticker items with a team and a text, equal from read to read" do
    reread = sport.state_from(JSON.parse(JSON.generate(live.as_hash)))

    expect(live.ticker_items).not_to be_empty
    expect(live.ticker_items.to_set).to eq(reread.ticker_items.to_set)
    live.ticker_items.each do |item|
      expect(item.sport).to equal(sport)
      expect(sport.team_codes).to include(item.tri_code)
      expect([true, false].map { |favorite| sport.ticker_text(item, favorite: favorite) }).to all(be_a(String).and(satisfy { |text| !text.empty? }))
    end
  end

  it "gives each ticker item an id that a correction leaves alone" do
    ids = live.ticker_items.map(&:id)

    expect(ids).to all(satisfy { |id| !id.nil? })
    expect(ids.uniq).to eq(ids)
    expect(sport.state_from(JSON.parse(JSON.generate(live.as_hash))).ticker_items.map(&:id)).to eq(ids)
    expect(corrected.ticker_items.map(&:id)).to eq(ids)
    expect(corrected.ticker_items.zip(live.ticker_items)).to all(satisfy { |now, before| now != before })
  end

  it "turns a finished game's plays into a recording that can be replayed from a period" do
    snapshots = sport.snapshots(payload)
    night = Scoreboard::NightReplay.new([snapshots])

    expect(snapshots.map(&:state).map(&:sport)).to all(equal(sport))
    expect(night.seconds_into_period(sport, snapshots.last.state.home_team.tri_code, 1)).to be >= 0
  end

  it "finds events that it has names for, for its own teams" do
    events = Scoreboard::GameEvents.new
    before = sport.state_from(live.as_hash)
    events.call([before])
    rules = sport.new_event_rules
    changes = states.flat_map { |state| rules.changes(state) }

    expect(changes).not_to be_empty
    expect(sport.events).to include(*changes.map(&:name))
    expect(sport.team_codes).to include(*changes.map(&:tri_code))
    expect(events.call([before])).to eq([])
  end
end
