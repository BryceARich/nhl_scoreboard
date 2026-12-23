# frozen_string_literal: true

# A small made-up second sport for specs, with teams whose codes are also NHL teams'. It shares nothing
# with hockey's classes: its state, board, bottom line, ticker text and event rules are its own.
module Football
  module Logos
    FILES = {"DAL" => "nfl/cowboys", "CHI" => "nfl/bears"}.freeze

    def self.codes = FILES.keys

    def self.name_for(tri_code) = FILES[tri_code]
  end

  module Colors
    RGB = {"DAL" => [1, 2, 250], "CHI" => [250, 120, 3]}.freeze

    def self.rgb_for(tri_code) = RGB.fetch(tri_code, [255, 255, 255])
  end

  module Names
    def self.name_for(tri_code) = {"DAL" => "Cowboys", "CHI" => "Bears"}.fetch(tri_code, tri_code)
  end

  Team = Struct.new(:tri_code, :score)

  # One play the ticker scrolls and an animation plays for. Its +id+ stays when the rest is corrected.
  Play = Struct.new(:id, :tri_code, :name) do
    def sport = SPORT
  end

  State = Struct.new(:status, :period, :clock, :home_team, :away_team, :plays) do
    def self.from_h(data)
      new(data.fetch("status").to_sym, data["period"], data["clock"], Team.new(*data.fetch("home")), Team.new(*data.fetch("away")),
        data.fetch("plays", []).map { |play| Play.new(*play) })
    rescue KeyError => e
      raise Scoreboard::Error, "football state is missing #{e.key.inspect}"
    end

    def as_hash
      {"status" => status.to_s, "period" => period, "clock" => clock, "home" => home_team.to_a, "away" => away_team.to_a, "plays" => plays.map(&:to_a)}
    end

    def with(**changes) = dup.tap { |copy| changes.each { |field, value| copy[field] = value } }

    def sport = SPORT

    def live? = status == :live

    def final? = status == :final

    def ticker_items = plays
  end

  # Marks a board as football's: the logos, and a full top row that changes color every second.
  class Layout
    TOP_ROW = [9, 99, 9].freeze
    PULSE = [99, 9, 9].freeze

    def initialize(_font)
    end

    def draw(canvas, _game, home_logo:, away_logo:, x:, y:, now:)
      color = now.floor.even? ? TOP_ROW : PULSE
      64.times { |dx| canvas.set_pixel(x + dx, y, *color) }
      away_logo&.draw(canvas, x, y + 2)
      home_logo&.draw(canvas, x + 44, y + 2)
    end
  end

  # One dot in the band, the same on every turn.
  class Line
    DOT = [7, 77, 7].freeze

    def initialize(_font)
    end

    def rotates?(_game) = false

    def draw(canvas, _game, tick:, x:, top:)
      canvas.set_pixel(x + 32, top + 4, *DOT)
    end
  end

  module Text
    def self.call(play, favorite:) = favorite ? "#{Names.name_for(play.tri_code).upcase} #{play.name}!" : "#{play.tri_code} #{play.name}"
  end

  # Says every play in the feed is news each time, so the shared rules have to tell what is.
  class Rules
    def changes(game) = game.plays.map { |play| Scoreboard::GameEvents::Change.new(play.tri_code, play.name, play.id) }

    def ids(game) = game.plays.map(&:id)
  end

  module Plays
    def self.snapshots(payload, **) = payload.map { |at, state| Scoreboard::GameRecording::Snapshot.new(at.to_f, state) }
  end

  SPORT = Scoreboard::Sport.new(key: :nfl, logos: Logos, colors: Colors, names: Names, events: %w[touchdown safety],
    state: State, layout: Layout, bottom_line: Line, ticker_text: Text, event_rules: Rules, play_by_play: Plays)

  # A game with the teams and score given; +plays+ are [id, tri_code, name].
  def self.state(teams: %w[CHI DAL], home: 0, away: 0, status: :live, period: 1, clock: "15:00", plays: [])
    State.new(status, period, clock, Team.new(teams[0], home), Team.new(teams[1], away), plays.map { |play| Play.new(*play) })
  end
end
