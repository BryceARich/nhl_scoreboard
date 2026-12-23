# frozen_string_literal: true

require_relative "error"
require_relative "gif_image"
require_relative "board_shape"

module Scoreboard
  # The team animations under `assets/animations/<logo name>/<event>.gif`, such as
  # `avalanche/win.gif` or `nfl/broncos/win.gif`. The sport gives the logo name, so two sports' teams
  # with one code have their own files. Each file is read the first time it's asked for and kept,
  # unless +keep+ is false. A file that's missing or broken is logged once and gives nil from then on,
  # so the scoreboard carries on without it.
  #
  # @example
  #   library = Scoreboard::AnimationLibrary.new
  #   display.play(library.find(sport, "COL", "win"), board: 0)
  class AnimationLibrary
    # @return [String] the committed animation directory, absolute.
    DIRECTORY = File.expand_path("../../assets/animations", __dir__)

    # @return [Array(Integer, Integer)] the width and height of a board's block: its scoreboard and
    #   the band under it.
    SIZE = [BoardShape::WIDTH, BoardShape::HEIGHT + BoardShape::BAND_HEIGHT].freeze

    # @return [String] the directory read.
    attr_reader :directory

    # @param directory [String] where the animations are.
    # @param logger [IO, #puts] where a missing or broken file is reported.
    # @param keep [Boolean] false to read a file again each time, for a tour of every team, which
    #   would otherwise hold them all in memory.
    # @example
    #   Scoreboard::AnimationLibrary.new(logger: $stderr)
    def initialize(directory = DIRECTORY, logger: $stderr, keep: true)
      @directory = directory
      @logger = logger
      @keep = keep
      @found = {}
    end

    # A team's animation for an event.
    #
    # @param sport [Sport] the team's sport.
    # @param tri_code [String] the team's code, such as "COL".
    # @param event [String, Symbol] one of {Sport#events}.
    # @return [GifImage, nil] the animation, or nil when there's none to play: an unknown team or
    #   event, no file, or a file that isn't a 64×32 GIF.
    # @example
    #   library.find(game.sport, "COL", :win)
    def find(sport, tri_code, event)
      key = [sport.key, tri_code.to_s, event.to_s]
      @found.fetch(key) do
        animation = read(sport, tri_code.to_s, event.to_s)
        @found[key] = animation if @keep || animation.nil?
        animation
      end
    end

    # Whether a team has a file for an event, without reading it.
    #
    # @param sport [Sport] the team's sport.
    # @param tri_code [String] the team's code.
    # @param event [String, Symbol] one of {Sport#events}.
    # @return [Boolean] true when there's a file; it may still turn out to be broken.
    # @example
    #   library.exist?(sport, "COL", "win") # => true
    def exist?(sport, tri_code, event)
      name = sport.logo_name(tri_code.to_s)
      !name.nil? && File.file?(File.join(directory, name, "#{event}.gif"))
    end

    private

    # @return [GifImage, nil] as {#find}, logging why when nil.
    def read(sport, tri_code, event)
      name = sport.logo_name(tri_code)
      return skip("no team #{tri_code.inspect}") unless name
      return skip("no event #{event.inspect}") unless sport.events.include?(event)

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
