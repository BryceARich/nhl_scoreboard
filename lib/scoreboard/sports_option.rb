# frozen_string_literal: true

require_relative "error"
require_relative "favorites"

module Scoreboard
  # Reads the `--sports` and `--favorite` flags the commands share (C1-83). With one sport, the favorite
  # is a bare code; with more, each says its sport. A sport with no favorite in the flag takes it from
  # its own variable, its name followed by `_FAVORITE_TEAM`. The commands say which sports there are.
  #
  # @example
  #   sports = Scoreboard::SportsOption.sports("nhl,nfl", known: %i[nhl nfl]) # => [:nhl, :nfl]
  #   Scoreboard::SportsOption.favorites("nfl:DEN", sports: sports, env: ENV)
  module SportsOption
    # @param value [String] one sport, or several separated by commas, in the order their games go.
    # @param known [Array<Symbol>] the sports there are.
    # @return [Array<Symbol>]
    # @raise [Error] for a sport there isn't, one named twice, or none.
    # @example
    #   Scoreboard::SportsOption.sports("nfl", known: %i[nhl nfl]) # => [:nfl]
    def self.sports(value, known:)
      sports = value.to_s.split(",", -1).map { |name| name.strip.to_sym }
      return sports if !sports.empty? && (sports - known).empty? && sports.uniq == sports

      raise Error, "--sports takes #{known.join(", ")}, or several such as #{known.join(",")}; got #{value.inspect}"
    end

    # @param value [String, nil] the `--favorite` flag.
    # @param sports [Array<Symbol>] the sports shown.
    # @param env [#[]] the environment.
    # @return [Favorites]
    # @raise [Error] for a bare code with several sports, or a sport that isn't shown.
    # @example
    #   Scoreboard::SportsOption.favorites("COL", sports: [:nhl], env: {})
    def self.favorites(value, sports:, env:)
      codes = sports.to_h do |sport|
        code = env["#{sport.upcase}_FAVORITE_TEAM"]
        [sport, (code unless code.to_s.empty?)]
      end
      Favorites.new(**codes, **named(value, sports))
    end

    def self.named(value, sports)
      value.to_s.split(",").to_h do |entry|
        first, second = entry.split(":", 2).map(&:strip)
        next [sports.first, first] if second.nil? && sports.size == 1

        sport = first.to_s.downcase.to_sym
        unless second && sports.include?(sport)
          raise Error, "--favorite says whose each code is, as in #{sports.map { |s| "#{s}:CODE" }.join(",")}; got #{entry.inspect}"
        end

        [sport, second]
      end
    end

    private_class_method :named
  end
end
