# frozen_string_literal: true

require_relative "blackout"
require_relative "board_shape"
require_relative "favorites"

module Scoreboard
  # Scrolls a line of text about something that happened in a game, such as a score, from right to left
  # across a band of rows, in the team's color (C1-05, ADR 0006, ADR 0007). What it says is the sport's
  # ({Sport#ticker_text}); an item is one of a game's +ticker_items+, and answers +sport+ and +tri_code+.
  # Each row of boards has its own band, under its boards, so the ticker takes the band's rectangle: its
  # left column, its top row and its width. The text enters at the band's right edge and leaves at its
  # left, and the cycle repeats.
  #
  # Pixels outside the band's columns are cleared after drawing, so text never leaves the band.
  #
  # @example
  #   ticker = Scoreboard::Ticker.new(font)
  #   ticker.draw(canvas, item, step: 12, x: 0, top: 24, width: 128)
  class Ticker
    # An item whose details changed after it was first shown (C1-93). The ticker scrolls it in the
    # item's color, with {CORRECTION_PREFIX} before the sport's words.
    #
    # @!attribute [r] item
    #   @return [#sport, #tri_code] the item as it is now.
    Correction = Struct.new(:item) do
      # @return [Sport] the item's sport.
      # @example
      #   Scoreboard::Ticker::Correction.new(item).sport
      def sport
        item.sport
      end

      # @return [String] the item's team code.
      # @example
      #   Scoreboard::Ticker::Correction.new(item).tri_code # => "COL"
      def tri_code
        item.tri_code
      end
    end

    # @return [String] what a corrected item's text starts with.
    CORRECTION_PREFIX = "CORRECTION: "

    # @return [Integer] the default band's first row, below a board's rows.
    DEFAULT_TOP = BoardShape::HEIGHT
    # @return [Integer] the default band's height, in rows.
    DEFAULT_HEIGHT = BoardShape::BAND_HEIGHT

    # @return [BdfFont, Font] the font for the text.
    attr_reader :font

    # @return [Integer] the default band's first row.
    attr_reader :top

    # @return [Integer] the default band's height, in rows.
    attr_reader :height

    # @return [Favorites] the favorite teams.
    attr_reader :favorites

    # @param font [BdfFont, Font] the font for the text.
    # @param top [Integer] the default band's first row.
    # @param height [Integer] the default band's height, in rows; the text is centred in it.
    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams, by sport. The sport words
    #   their items its own way, such as a shout.
    # @return [Ticker]
    # @example
    #   Scoreboard::Ticker.new(Scoreboard::BdfFont.load("fonts/5x7.bdf"), favorites: {nhl: "COL"})
    def initialize(font, top: DEFAULT_TOP, height: DEFAULT_HEIGHT, favorites: {})
      @font = font
      @top = top
      @height = height
      @favorites = Favorites.from(favorites)
    end

    # Draws an item's text in a band, scrolled by `step` columns, in its team's color. Draws
    # nothing for a nil item. The canvas isn't cleared, so the caller clears it first.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param item [#sport, #tri_code, nil] the item to show, or nil for none.
    # @param step [Integer] how many columns the text has scrolled; any integer, the cycle repeats.
    # @param x [Integer] the band's left column.
    # @param top [Integer] the band's first row.
    # @param width [Integer] the band's width in columns; defaults to the canvas's full width.
    # @return [nil]
    # @example
    #   ticker.draw(canvas, state.ticker_items.last, step: 0, x: 0, top: 24, width: canvas.width)
    def draw(canvas, item, step: 0, x: 0, top: @top, width: canvas.width)
      return nil unless item

      enter = x + width - (step % span(canvas, item, top: top, width: width))
      paint(canvas, item, enter, x: x, top: top, width: width)
    end

    # The number of steps an item takes to scroll once across its band and out at the left edge: the
    # text's width plus the band's. {#draw_once} takes its steps from zero to here.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to measure on.
    # @param item [#sport, #tri_code] the item.
    # @param top [Integer] the band's first row.
    # @param width [Integer] the band's width in columns.
    # @return [Integer] the steps from the right edge until the text has left the band.
    # @example
    #   ticker.span(canvas, item, top: 24, width: 64) # => 214
    def span(canvas, item, top: @top, width: canvas.width)
      advance(canvas, item, top: top) + width
    end

    # The width of an item's text in columns: how far it moves from the moment its first column enters
    # until its last column has passed the right edge.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to measure on.
    # @param item [#sport, #tri_code] the item.
    # @param top [Integer] the band's first row, for the baseline.
    # @return [Integer] the text's width in columns.
    # @example
    #   ticker.advance(canvas, item) # => 150
    def advance(canvas, item, top: @top)
      text_width(canvas, text_for(item), top)
    end

    # The blank columns between two items' text, the width of a space in the font.
    #
    # @return [Integer] the space's advance, or 3 when the font has no space.
    # @example
    #   ticker.gap_width # => 4
    def gap_width
      font.character_width(" ".ord) || 3
    end

    # Draws an item once, scrolling it from the band's right edge at step 0 to its left. Draws nothing
    # before step 0 or once the text has left the band, so the caller can drop the item then. Like
    # {#draw}, the canvas isn't cleared.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to draw on.
    # @param item [#sport, #tri_code, nil] the item, or nil for none.
    # @param step [Integer] how many columns the text has scrolled since it entered.
    # @param x [Integer] the band's left column.
    # @param top [Integer] the band's first row.
    # @param width [Integer] the band's width in columns.
    # @return [nil]
    # @example
    #   ticker.draw_once(canvas, item, step: 0, x: 0, top: 24, width: 64)
    def draw_once(canvas, item, step:, x: 0, top: @top, width: canvas.width)
      return nil unless item && step >= 0 && step < span(canvas, item, top: top, width: width)

      paint(canvas, item, x + width - step, x: x, top: top, width: width)
    end

    # The text the ticker scrolls for one item, in its sport's words. A {Correction} says it is one first.
    #
    # @param item [#sport, #tri_code] the item.
    # @return [String] the text.
    # @example
    #   ticker.text_for(item)
    def text_for(item)
      return "#{CORRECTION_PREFIX}#{text_for(item.item)}" if item.is_a?(Correction)

      item.sport.ticker_text(item, favorite: favorites.team?(item.sport, item.tri_code))
    end

    private

    # Draws an item's text with its left edge at +column+, in its team's color, then blacks out
    # the band's rows outside its columns.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param item [#sport, #tri_code] the item.
    # @param column [Integer] the column the text starts at; it may be past the band's edges.
    # @param x [Integer] the band's left column.
    # @param top [Integer] the band's top row.
    # @param width [Integer] the band's width in columns.
    # @return [nil]
    def paint(canvas, item, column, x:, top:, width:)
      canvas.draw_text(font, column, baseline(top), *item.sport.color(item.tri_code), text_for(item))
      clear_outside(canvas, x, width, top)
      nil
    end

    # The baseline that centres the font's glyphs vertically in a band.
    #
    # @param band_top [Integer] the band's first row.
    # @return [Integer] the row of the baseline.
    def baseline(band_top)
      band_top + ((height - font.height) / 2) + font.baseline
    end

    # The width of the text in columns. It is drawn just past the canvas's right edge, where every
    # pixel is clipped, so nothing shows; the text's advance is what matters.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas to measure on.
    # @param text [String] the text.
    # @param band_top [Integer] the band's first row, for the baseline.
    # @return [Integer] the width in columns.
    def text_width(canvas, text, band_top)
      canvas.draw_text(font, canvas.width, baseline(band_top), 0, 0, 0, text)
    end

    # Blacks out the band's rows to the left and right of its columns, so the text stays inside.
    # Only this band's rows are touched, and no other row's content lives in them.
    #
    # @param canvas [Canvas, FakeCanvas] the canvas.
    # @param x [Integer] the band's left column.
    # @param width [Integer] the band's width in columns.
    # @param band_top [Integer] the band's first row.
    # @return [void]
    def clear_outside(canvas, x, width, band_top)
      Blackout.rect(canvas, 0, band_top, x, height)
      Blackout.rect(canvas, x + width, band_top, canvas.width - (x + width), height)
    end
  end
end
