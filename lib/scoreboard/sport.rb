# frozen_string_literal: true

module Scoreboard
  # One sport the boards can show: its teams, and everything about it that differs from other sports
  # (C1-75, C1-76, ADRs 0158 and 0159). Every game answers +sport+ with one of these, and the shared
  # classes ask it instead of knowing any sport themselves.
  #
  # Two leagues can use one code for different teams, so a code only names a team together with its sport.
  #
  # A game's state is the sport's own class. The shared classes read +sport+, +home_team+ and +away_team+
  # (each with +tri_code+ and +score+), +live?+, +final?+ and +ticker_items+ from it; the rest is between
  # it and the parts below.
  #
  # @example
  #   game.sport.logo_name("DAL") # => "stars"
  class Sport
    # @return [Symbol] the sport's short name. It is what tells two sports apart.
    attr_reader :key

    # @return [Array<String>] the names of the events a team has an animation for, in the order the
    #   animation player goes through them.
    attr_reader :events

    # @param key [Symbol] the sport's short name.
    # @param logos [#name_for, #codes] the teams and their logo names. A logo's name is its path under
    #   `assets/logos/` and its animations' folder under `assets/animations/`.
    # @param colors [#rgb_for] each team's color.
    # @param names [#name_for] each team's name.
    # @param events [Array<String>] as {#events}.
    # @param state [#from_h] builds a game's state from the Hash a recording holds.
    # @param layout [#new] given a font, draws a board: +draw(canvas, game, home_logo:, away_logo:, x:, y:)+,
    #   inside {BoardShape}.
    # @param bottom_line [#new] given a font, draws the line under a board: +rotates?(game)+ and
    #   +draw(canvas, game, tick:, x:, top:)+ (see {BottomLine}).
    # @param ticker_text [#call] given one of a game's +ticker_items+ and +favorite:+, returns the text to scroll.
    # @param event_rules [#new] finds one game's events: +changes(game)+ and +ids(game)+ (see {GameEvents}).
    # @param play_by_play [#snapshots] turns a finished game's plays into a recording.
    # @example
    #   Scoreboard::Sport.new(key: :curling, logos: Logos, colors: Colors, names: Names, events: %w[win],
    #     state: State, layout: Layout, bottom_line: Line, ticker_text: Text, event_rules: Rules, play_by_play: Plays)
    def initialize(key:, logos:, colors:, names:, events:, state:, layout:, bottom_line:, ticker_text:, event_rules:, play_by_play:)
      @key = key
      @logos = logos
      @colors = colors
      @names = names
      @events = events
      @state = state
      @layout = layout
      @bottom_line = bottom_line
      @ticker_text = ticker_text
      @event_rules = event_rules
      @play_by_play = play_by_play
    end

    # @return [Array<String>] every current team's code.
    # @example
    #   sport.team_codes.first # => "ANA"
    def team_codes
      @logos.codes
    end

    # @param tri_code [String] a team's code.
    # @return [String, nil] the name of its logo in {LogoLibrary}, or nil for a code that isn't a current team.
    # @example
    #   sport.logo_name("COL") # => "avalanche"
    def logo_name(tri_code)
      @logos.name_for(tri_code)
    end

    # @param tri_code [String] a team's code.
    # @return [Array<Integer>] the `[r, g, b]` its text is drawn in; a default for an unknown code.
    # @example
    #   sport.color("COL") # => [140, 60, 90]
    def color(tri_code)
      @colors.rgb_for(tri_code)
    end

    # @param tri_code [String] a team's code.
    # @return [String] the team's name, or the code for an unknown one.
    # @example
    #   sport.team_name("COL") # => "Avalanche"
    def team_name(tri_code)
      @names.name_for(tri_code)
    end

    # @param data [Hash] a game's state with string keys, as a recording holds it.
    # @return [Object] the state.
    # @raise [Error] if the state in it is wrong.
    # @example
    #   sport.state_from(JSON.parse(line))
    def state_from(data)
      @state.from_h(data)
    end

    # @param font [BdfFont, Font] the font for the boards.
    # @return [#draw] draws this sport's boards; {BoardLayout} keeps one.
    # @example
    #   sport.new_layout(font).draw(canvas, game, x: 64)
    def new_layout(font)
      @layout.new(font)
    end

    # @param font [BdfFont, Font] the font for the line.
    # @return [#rotates?, #draw] draws this sport's line under a board; {BottomLine} keeps one.
    # @example
    #   sport.new_bottom_line(font).rotates?(game)
    def new_bottom_line(font)
      @bottom_line.new(font)
    end

    # @param item [Object] one of a game's +ticker_items+.
    # @param favorite [Boolean] true when it is the favorite team's.
    # @return [String] the text the ticker scrolls.
    # @example
    #   sport.ticker_text(item, favorite: true)
    def ticker_text(item, favorite:)
      @ticker_text.call(item, favorite: favorite)
    end

    # @return [#changes, #ids] finds one game's events; {GameEvents} keeps one for each game.
    # @example
    #   sport.new_event_rules.changes(game)
    def new_event_rules
      @event_rules.new
    end

    # @param payload [Hash] a finished game's plays, as its feed gives them.
    # @param options [Hash] +start:+, +pace:+ and +step:+, as `bin/replay_night` takes them.
    # @return [Array<GameRecording::Snapshot>] the game as a recording.
    # @raise [Error] if the payload isn't shaped as expected.
    # @example
    #   sport.snapshots(payload, pace: :events, step: 10)
    def snapshots(payload, **options)
      @play_by_play.snapshots(payload, **options)
    end

    # @return [String] a short form for specs and errors.
    # @example
    #   sport.inspect
    def inspect
      "#<#{self.class} #{key}>"
    end
  end
end
