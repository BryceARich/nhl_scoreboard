# frozen_string_literal: true

require_relative "error"
require_relative "gif_image"
require_relative "scoreboard_layout"
require_relative "team_logos"

module NhlScoreboard
  # The team animations under `assets/animations/<logo name>/<event>.gif`, such as
  # `avalanche/goal.gif`. Each file is read the first time it's asked for and kept. A file that's
  # missing or broken is logged once and gives nil from then on, so the scoreboard carries on
  # without it.
  #
  # @example
  #   library = NhlScoreboard::AnimationLibrary.new
  #   display.play(library.find("COL", "goal"), board: 0)
  class AnimationLibrary
    # @return [String] the committed animation directory, absolute.
    DIRECTORY = File.expand_path("../../assets/animations", __dir__)

    # @return [Array<String>] the events a team can have an animation for.
    EVENTS = %w[goal win power_play penalty_kill].freeze

    # @return [Array(Integer, Integer)] the width and height of a board's block: its scoreboard and
    #   the band under it.
    SIZE = [ScoreboardLayout::BOARD_WIDTH, 32].freeze

    # @return [String] the directory read.
    attr_reader :directory

    # @param directory [String] where the animations are.
    # @param logger [IO, #puts] where a missing or broken file is reported.
    # @example
    #   NhlScoreboard::AnimationLibrary.new(logger: $stderr)
    def initialize(directory = DIRECTORY, logger: $stderr)
      @directory = directory
      @logger = logger
      @found = {}
    end

    # A team's animation for an event.
    #
    # @param tri_code [String] the team's code, such as "COL".
    # @param event [String, Symbol] one of {EVENTS}.
    # @return [GifImage, nil] the animation, or nil when there's none to play: an unknown team or
    #   event, no file, or a file that isn't a 64×32 GIF.
    # @example
    #   library.find("COL", :win)
    def find(tri_code, event)
      key = [tri_code.to_s, event.to_s]
      @found.fetch(key) { @found[key] = read(*key) }
    end

    private

    # @return [GifImage, nil] as {#find}, logging why when nil.
    def read(tri_code, event)
      name = TeamLogos.name_for(tri_code)
      return skip("no team #{tri_code.inspect}") unless name
      return skip("no event #{event.inspect}") unless EVENTS.include?(event)

      path = File.join(directory, name, "#{event}.gif")
      gif = GifImage.load(path)
      return gif if [gif.width, gif.height] == SIZE

      skip("#{path} is #{gif.width}x#{gif.height}, not #{SIZE.join("x")}")
    rescue Error => e
      skip(e.message)
    end

    # @param reason [String] why there's nothing to play.
    # @return [nil]
    def skip(reason)
      @logger.puts "scoreboard: skipping animation: #{reason}"
      nil
    end
  end
end
