# frozen_string_literal: true

module Scoreboard
  module NHL
    # One team stat the idle band can show: its label, which {GameState::Team} field holds it, and how
    # the value reads on the boards. {ALL} is the rotation, in order (C1-25, ADR 0060).
    #
    # @!attribute [r] label
    #   @return [String] the text between the two values, such as "HITS".
    # @!attribute [r] field
    #   @return [Symbol] the {GameState::Team} field.
    # @!attribute [r] format
    #   @return [#call] turns the field's value into the text drawn.
    #
    # @example
    #   Scoreboard::NHL::TeamStat::ALL.first.label # => "SOG"
    TeamStat = Struct.new(:label, :field, :format) do
      # The text for one team's value.
      #
      # @param team [#shots, #hits] a team that answers {#field}.
      # @return [String, nil] the value as drawn, or nil when the game doesn't have it.
      # @example
      #   Scoreboard::NHL::TeamStat::ALL.first.text_for(state.home_team) # => "18"
      def text_for(team)
        value = team.public_send(field)
        value.nil? ? nil : format.call(value)
      end
    end

    # @return [Array<TeamStat>] every stat, in the order the band rotates through them. The faceoff
    #   share is drawn as a whole percentage.
    TeamStat::ALL = [
      ["SOG", :shots],
      ["HITS", :hits],
      ["BLK", :blocked_shots],
      ["FO%", :faceoff_pct, ->(share) { (share * 100).round.to_s }],
      ["GV", :giveaways],
      ["TK", :takeaways],
      ["PIM", :penalty_minutes],
      ["PP", :power_play]
    ].map { |label, field, format| TeamStat.new(label, field, format || :to_s.to_proc).freeze }.freeze
  end
end
