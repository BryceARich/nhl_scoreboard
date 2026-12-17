"""Montreal Canadiens: banners in the rafters and ALLEZ stripes, in red, white and blue.

Long intro (goal, win), two waves of banners: red retired-number banners with blue stripes unroll (9 in the middle, then
4, 10, 33 and 29). After a beat to read them, a bigger silver set drops over them while they dim: 24 and a plain
champions' cup, flanked by '93 and '79 with stars. The banners then part like curtains to show the card.
Quick intro (power play, penalty kill): red, white and blue stripes slide in one at a time, each with ALLEZ! in its own
color, then fly off the card.
Card: red letters with a blue outline, tricolor confetti behind and a tricolor line along the bottom.
The banners, cup and lettering are original drawings.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO = (208, 16, 40), (255, 62, 74), (104, 4, 18)
BLUE, BLUE_HI, BLUE_LO = (30, 80, 204), (96, 148, 255), (14, 30, 92)
WHITE, GOLD, WOOD, NIGHT = (244, 244, 248), (236, 184, 66), (70, 50, 36), (8, 8, 18)
GRAY = (90, 90, 104)
SILVER, SILVER_HI, INK = (116, 122, 142), (236, 240, 252), (4, 10, 70)
BAND_RED, BAND_WHITE, BAND_BLUE = (150, 8, 28), (180, 180, 196), (10, 24, 84)  # dim enough for the power cap

# Banner digits: 4 wide for pairs, so two fit on a banner, and 5 wide for a lone digit, so it sits dead center.
DIGITS = {
    "0": "0110 1001 1001 1001 1001 1001 0110",
    "1": "0010 0110 0010 0010 0010 0010 0111",
    "2": "0110 1001 0001 0010 0100 1000 1111",
    "3": "1110 0001 0001 0110 0001 0001 1110",
    "4": "1001 1001 1001 1111 0001 0001 0001",
    "7": "1111 0001 0001 0010 0010 0100 0100",
    "9": "0110 1001 1001 0111 0001 0001 0110",
}
LONE = {
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "9": "01110 10001 10001 01111 00001 00001 01110",
}
LETTERS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "!": "1 1 1 1 1 0 1",
}

# Retired numbers: (x, number, unroll order). The middle one goes first.
GREATS = ((32, "9", 0), (19, "4", 1), (45, "10", 2), (6, "33", 3), (58, "29", 4))
# Championship set: (x, half width, length, label, drop order). The middle one lands first and is biggest.
CUPS = ((32, 12, 27, "24", 0), (13, 6, 23, "93", 1), (51, 6, 23, "79", 1), (3, 3, 17, "", 2), (61, 3, 17, "", 2))


def glyph(d, x, y, rows, color, bold=False):
    """Paint one bitmap character with its top left at (x, y); bold doubles each column. Returns its width."""
    rows = rows.split()
    for dy, row in enumerate(rows):
        for dx, on in enumerate(row):
            if on == "1":
                d.line([(x + dx, y + dy), (x + dx + bold, y + dy)], fill=color)
    return len(rows[0]) + bold


def number(d, cx, y, text, color):
    """A banner number centered on cx."""
    if len(text) == 1:
        glyph(d, cx - 2, y, LONE[text], color)
        return
    x = cx - 4
    for ch in text:
        x += glyph(d, x, y, DIGITS[ch], color) + 1


def star(d, cx, cy, r, color):
    points = []
    for k in range(10):
        angle = math.radians(-90 + k * 36)
        reach = r if k % 2 == 0 else r * 0.45
        points.append((cx + reach * math.cos(angle), cy + reach * math.sin(angle)))
    d.polygon(points, fill=color)


def rafters(tick):
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    for x in range(-8, W, 12):
        d.line([(x, 0), (x + 6, 3), (x + 12, 0)], fill=WOOD)
    d.line([(0, 0), (W - 1, 0)], fill=WOOD)
    rng = random.Random(6)
    for k in range(40):  # the crowd far below, bobbing
        x, y = rng.randrange(W), rng.randrange(28, H)
        d.point((x, y - ((k + tick) % 5 == 0)), fill=RED_LO if k % 3 else GRAY)
    return img, d


def cloth(d, x, half, length, fill, trim=None, sway=0):
    """A banner hung from a gold rod, its bottom edge coming to a shallow point."""
    bottom = 3 + length
    points = [(x - half, 3), (x + half, 3), (x + half + sway, bottom), (x + sway, bottom + 2), (x - half + sway, bottom)]
    d.polygon(points, fill=fill)
    if trim:
        d.line(points + [points[0]], fill=trim)
    d.line([(x - half, 3), (x + half, 3)], fill=GOLD)


def roll(d, x, half, length, fill, edge):
    """The still rolled-up part at the bottom of an unrolling banner."""
    y = 3 + length
    d.rectangle([x - half, y, x + half, y + 2], fill=fill)
    d.line([(x - half, y + 1), (x + half, y + 1)], fill=edge)
    d.point((x - half, y + 1), fill=GOLD)
    d.point((x + half, y + 1), fill=GOLD)


def trophy(d, cx, y):
    """A plain champions' cup: bowl, handles, stem and base, rimmed in navy so it shows on silver."""
    d.pieslice([cx - 6, y - 6, cx + 6, y + 6], 0, 180, fill=INK)
    d.rectangle([cx - 2, y + 4, cx + 2, y + 10], fill=INK)
    d.rectangle([cx - 4, y + 6, cx + 4, y + 10], fill=INK)
    for side in (-1, 1):
        d.line([(cx + side * 6, y), (cx + side * 8, y), (cx + side * 8, y + 2), (cx + side * 5, y + 3)], fill=SILVER_HI)
    d.pieslice([cx - 5, y - 5, cx + 5, y + 5], 0, 180, fill=SILVER_HI)
    d.rectangle([cx - 1, y + 5, cx + 1, y + 7], fill=SILVER_HI)
    d.rectangle([cx - 3, y + 8, cx + 3, y + 9], fill=SILVER_HI)


class Canadiens(Team):
    name = "canadiens"
    colors = Colors(primary=RED, secondary=RED_HI, outline=BLUE_HI, highlight=WHITE)
    two_lines = False

    def intro_frames(self, event):
        """The banners for goal and win, the ALLEZ stripes for the quick events.

        Params: event - the events.Event being drawn. Returns a list of frames. Raises nothing.
        Example: intro_frames(events.EVENTS["goal"]) is the banners.
        """
        self.two_lines = len(event.lines) > 1
        return super().intro_frames(event)

    def two_line_colors(self, flash):
        """Red letters, light blue while they flash, over a dark red shadow.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(True) gives light blue on dark red.
        """
        return (BLUE_HI if flash else RED_HI), RED_LO

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(9)
        for k in range(16):  # tricolor confetti, drifting down
            x = (rng.randrange(W) + round(2 * math.sin((tick + k) * 0.5))) % W
            y = (rng.randrange(H) + tick // 2) % H
            d.line([(x, y), (x + k % 2, y)], fill=(RED_LO, GRAY, BLUE)[k % 3])
        if self.two_lines:  # the kit draws no foreground on these, so the line goes behind the words
            self._bottom_line(d, tick)

    def foreground(self, img, tick):
        self._bottom_line(ImageDraw.Draw(img), tick)

    def _bottom_line(self, d, tick):
        for x in range(W):
            d.point((x, H - 1), fill=(RED, WHITE, BLUE)[((x - tick) // 4) % 3])

    # --- long intro: two waves of banners ------------------------------------------------------------------------

    def _greats(self, d, i):
        for x, num, order in GREATS:
            if i < order * 2:
                continue
            t = min(1.0, (i - order * 2 + 1) / 4)
            length = round(21 * t)
            cloth(d, x, 5, length, RED)
            if t < 1:
                roll(d, x, 5, length, RED_LO, WHITE)
                continue
            number(d, x, 6, num, WHITE)
            for y in (16, 20):  # two blue stripes, edge to edge
                d.rectangle([x - 5, y, x + 5, y + 1], fill=BLUE)

    def _cups(self, d, i):
        for x, half, full, label, order in sorted(CUPS, key=lambda b: -b[4]):
            if i < order * 2:
                continue
            t = min(1.0, (i - order * 2 + 1) / 4)
            length = round(full * t)
            sway = round(1.4 * math.sin(i)) if t == 1 and i - order * 2 < 7 else 0
            cloth(d, x, half, length, SILVER, SILVER_HI, sway)
            if t < 1:
                roll(d, x, half, length, SILVER, SILVER_HI)
            elif label == "24":
                d.rectangle([x - 7, 5, x + 7, 13], fill=INK)  # a navy plate, so the year and count read on silver
                number(d, x, 6, label, WHITE)
                trophy(d, x, 19)
            elif label:
                d.rectangle([x - 5, 5, x + 5, 13], fill=INK)
                d.line([(x - 5, 6), (x - 5, 7)], fill=WHITE)  # the apostrophe of '93 and '79
                for left, ch in zip((x - 3, x + 2), label):
                    glyph(d, left, 6, DIGITS[ch], WHITE)
                star(d, x, 20, 4.5, RED)
            else:
                star(d, x, 10, 3, RED)

    def intro(self):
        """The two waves of banners, ending on the hung silver set that then parts.

        Params: none. Returns a list of frames. Raises nothing. Example: Canadiens().intro().
        """
        self.mode = "banners"

        def scene(i, greats, cups=None):
            img, d = rafters(i)
            self._greats(d, greats)
            if cups is not None:
                if cups > 1:  # the first set dims
                    img = Image.blend(img, kit.canvas(NIGHT), 0.6)
                    d = ImageDraw.Draw(img)
                self._cups(d, cups)
            return img

        frames = [rafters(0)[0]]
        frames += [scene(i, i) for i in range(12)]  # the greats unroll
        frames += [scene(i, 20) for i in range(12, 22)]  # a beat to read the numbers
        frames += [scene(22 + i, 20, i) for i in range(17)]  # the cups drop over them and hang
        for i, edge in enumerate((14, 34, 54)):  # a light runs across the silver
            img = scene(39 + i, 20, 20)
            px = img.load()
            for x in range(W):
                for y in range(H):
                    if 0 <= x + y * 0.5 - edge < 8 and sum(px[x, y]) > 200:
                        px[x, y] = tuple(min(255, c + a) for c, a in zip(px[x, y], (70, 74, 90)))
            frames.append(img)
        self._src = scene(42, 20, 20)
        return frames

    def _part(self, card, progress):
        shift = round(progress**1.3 * 40)  # the banners part like curtains
        if shift < W // 2:
            card.paste(self._src.crop((0, 0, W // 2, H)), (-shift, 0))
            card.paste(self._src.crop((W // 2, 0, W, H)), (W // 2 + shift, 0))

    # --- quick intro: ALLEZ stripes ------------------------------------------------------------------------------

    # (top, bottom, stripe, letters)
    BANDS = ((0, 10, BAND_RED, WHITE), (11, 20, BAND_WHITE, INK), (21, 31, BAND_BLUE, RED_HI))

    def _stripes(self, offsets, nudge=0):
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        for k, (y0, y1, stripe, ink) in enumerate(self.BANDS):
            off = offsets[k]
            if off is None:
                continue
            d.rectangle([off, y0, off + W - 1, y1], fill=stripe)
            x = off + 13 + (nudge if k == 1 else -nudge)
            for ch in "ALLEZ!":
                x += glyph(d, x, y0 + 2, LETTERS[ch], ink, bold=True) + 1
        return img

    def quick_intro(self):
        """The three ALLEZ stripes sliding in one at a time, then the chant.

        Params: none. Returns a list of frames. Raises nothing. Example: Canadiens().quick_intro().
        """
        self.mode = "allez"
        offsets = [
            (-40, None, None), (-12, None, None), (0, None, None), (0, None, None),  # one
            (0, 40, None), (0, 12, None), (0, 0, None), (0, 0, None),  # two
            (0, 0, -40), (0, 0, -12), (0, 0, 0),  # three
        ]
        frames = [self._stripes(o) for o in offsets]
        frames += [self._stripes((0, 0, 0), nudge) for nudge in (1, 1, -1, -1, 0, 0, 0, 0)]  # the chant holds
        self._src = frames[-1]
        return frames

    def _fly_off(self, card, progress):
        for k, (y0, y1, *_) in enumerate(self.BANDS):
            u = min(1.0, max(0.0, progress * 1.5 - k * 0.2))
            dx = round(u * (W + 2)) * (-1 if k == 1 else 1)
            if u < 1:
                card.paste(self._src.crop((0, y0, W, y1 + 1)), (dx, y0))

    def uncover(self, card, progress):
        """Draw what is left of the banners or stripes over the card.

        Params: card - the card frame, changed in place; progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 0.5) leaves half the cover.
        """
        if self.mode == "allez":
            self._fly_off(card, progress)
        else:
            self._part(card, progress)
