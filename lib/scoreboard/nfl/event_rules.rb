# frozen_string_literal: true

require_relative "../game_events"

module Scoreboard
  module NFL
    # Football's animation events in one game (C1-81): each score and turnover {LiveGames} read from the
    # plays, in play order, then `win` when the game turns final. {GameEvents} keeps one of these for each
    # game, plays each id once and drops the first read.
    class EventRules
      # What {#ids} calls the end of the game.
      FINAL_ID = "final"

      # @param game [GameState] the game now.
      # @return [Array<GameEvents::Change>] everything in this read; {GameEvents} keeps what is new.
      # @example
      #   Scoreboard::NFL::EventRules.new.changes(state).map(&:name) # => ["touchdown"]
      def changes(game)
        game.events.map { |event| GameEvents::Change.new(event.tri_code, event.kind, event.id) } + win(game)
      end

      # @param game [GameState] the game now.
      # @return [Array<String>] the ids {#changes} gives the same things.
      # @example
      #   Scoreboard::NFL::EventRules.new.ids(state)
      def ids(game)
        game.events.map(&:id) + ((game.final? && game.settled) ? [FINAL_ID] : [])
      end

      private

      # @return [Array<GameEvents::Change>] the winner's, while the game reads as final and settled; none
      #   for a tie.
      def win(game)
        home, away = game.home_team, game.away_team
        return [] if !game.final? || !game.settled || home.score.to_i == away.score.to_i

        winner = (home.score.to_i > away.score.to_i) ? home : away
        [GameEvents::Change.new(winner.tri_code, "win", FINAL_ID)]
      end
    end
  end
end
