# frozen_string_literal: true

module Scoreboard
  # Where one sport's games come from, and how often to ask. {MainLoop} gives each feed its own
  # {FeedReader}, so each is read on its own schedule and fails on its own.
  #
  # @!attribute [r] name
  #   @return [String] a short name for the log, such as the {Sport#key}.
  # @!attribute [r] source
  #   @return [#call] returns the day's games (an Array of game states); raises on failure. Called on a
  #     read thread.
  # @!attribute [r] poll_interval
  #   @return [#call] given a game, returns seconds until it should be read again, or nil when it needs
  #     no more reads. Called on a read thread.
  #
  # @example
  #   Scoreboard::Feed.new(name: "replay", source: -> { night.states_at(clock.call) }, poll_interval: ->(_game) { 1 })
  Feed = Data.define(:name, :source, :poll_interval)
end
