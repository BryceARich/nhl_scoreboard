# frozen_string_literal: true

require "stringio"

require_relative "../../lib/nhl_scoreboard"
require_relative "../support/synthetic_game"

RSpec.describe NhlScoreboard::TeamAnimations do
  # Records what was played, and plays each until +finish+.
  let(:display) do
    Class.new do
      attr_reader :played

      def initialize
        @played = []
        @busy = Set.new
      end

      def play(animation, board:)
        @played << [animation, board]
        @busy << board
      end

      def playing?(board) = @busy.include?(board)

      def finish(board) = @busy.delete(board)
    end.new
  end
  # An "animation" is just its team and event; CCC has none.
  let(:library) do
    Class.new do
      def find(tri_code, event) = ("#{tri_code} #{event}" unless tri_code == "CCC")
    end.new
  end
  let(:animations) { described_class.new(display: display, board_count: 2, library: library) }

  def aaa(**fields) = SyntheticGame.state(**fields)

  def ccc(**fields) = SyntheticGame.state(teams: %w[CCC DDD], **fields)

  def eee(**fields) = SyntheticGame.state(teams: %w[EEE FFF], **fields)

  def goal(tri_code) = {home: 1, goals: [[tri_code, 1, "05:00"]]}

  def teams(boards) = boards.map { |game| game&.home_team&.tri_code }

  it "plays an event on its game's board" do
    animations.boards([ccc, aaa], [ccc, aaa])
    animations.boards([ccc, aaa(**goal("AAA"))], [ccc, aaa(**goal("AAA"))])
    expect(display.played).to eq([["AAA goal", 1]])
  end

  it "plays a game's events one after another" do
    final = aaa(phase: :final, **goal("AAA"))
    animations.boards([aaa], [aaa])
    animations.boards([final], [final])
    animations.boards([final], [final])
    expect(display.played).to eq([["AAA goal", 0]])

    display.finish(0)
    animations.boards([final], [final])
    expect(display.played).to eq([["AAA goal", 0], ["AAA win", 0]])
  end

  it "drops an event whose game isn't on a board" do
    games = [aaa, ccc, eee]
    animations.boards(games, [aaa, ccc])
    animations.boards([aaa, ccc, eee(**goal("EEE"))], [aaa, ccc])
    shown = animations.boards([aaa, ccc, eee(**goal("EEE"))], [eee, ccc])
    expect(display.played).to eq([])
    expect(teams(shown)).to eq(%w[EEE CCC])
  end

  it "keeps an animating game on its board while the rotation moves on, then lets it go" do
    scored = aaa(**goal("AAA"))
    animations.boards([aaa, ccc, eee], [aaa, ccc])
    animations.boards([scored, ccc, eee], [scored, ccc])
    expect(teams(animations.boards([scored, ccc, eee], [eee, ccc]))).to eq(%w[AAA CCC])
    expect(teams(animations.boards([scored, ccc, eee], [ccc, scored]))).to eq(%w[AAA CCC])

    display.finish(0)
    expect(teams(animations.boards([scored, ccc, eee], [eee, ccc]))).to eq(%w[EEE CCC])
  end

  it "keeps a final game on its board for its win, though the picker has dropped it" do
    final = aaa(home: 1, phase: :final)
    animations.boards([ccc, aaa(home: 1)], [ccc, aaa(home: 1)])
    shown = animations.boards([ccc, final], [ccc])
    expect(display.played).to eq([["AAA win", 1]])
    expect(teams(shown)).to eq(%w[CCC AAA])
  end

  it "leaves a blank board rather than move an animating game" do
    scored = aaa(**goal("AAA"))
    animations.boards([ccc, aaa], [ccc, aaa])
    animations.boards([ccc, scored], [ccc, scored])
    expect(teams(animations.boards([scored], [scored]))).to eq([nil, "AAA"])
  end

  it "changes nothing for a team with no animation" do
    animations.boards([ccc, aaa], [ccc, aaa])
    shown = animations.boards([ccc(**goal("CCC")), aaa], [aaa])
    expect(display.played).to eq([])
    expect(teams(shown)).to eq(%w[AAA])
  end
end
