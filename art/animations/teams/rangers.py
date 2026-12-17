"""New York Rangers: Liberty's torch and a ride to the Garden, in blue, red and white.

Long intro (goal, win): night on the harbor; the Statue of Liberty raises her torch, it catches and blazes, and the light
opens from the torch to show the card.
Quick intro (power play, penalty kill): a subway train tears past to reveal the Garden with "MSG" on it, then a yellow
taxi drives across and brings in the card behind it.
Card: blue letters with a red outline, tricolor confetti behind and a tricolor line along the bottom.
The statue, skyline, train, Garden, taxi and lettering are original drawings.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

BLUE, BLUE_HI, BLUE_LO = (20, 68, 220), (80, 140, 255), (8, 24, 96)
RED, RED_HI, RED_LO, WHITE = (214, 20, 40), (255, 66, 78), (100, 6, 18), (244, 244, 250)
RED_SHADOW = (146, 10, 28)
COPPER, COPPER_HI, COPPER_LO, STONE = (62, 168, 140), (130, 220, 190), (28, 92, 80), (110, 96, 84)
STONE_HI, STONE_LO = (140, 124, 108), (82, 70, 62)
GOLD, FLAME, YELLOW, SKY, SILVER = (255, 196, 40), (255, 120, 16), (255, 210, 0), (8, 10, 34), (128, 136, 152)


def stars(d, tick, n=18, floor=18):
    rng = random.Random(2)
    for k in range(n):
        x, y = rng.randrange(W), rng.randrange(floor)
        if (tick + k) % 7:
            d.point((x, y), fill=(120, 120, 150) if k % 3 else (190, 190, 210))


def flare(d, x, y, r, n=8, turn=0.0):
    for k in range(n):
        a = k * 2 * math.pi / n + turn
        rr = r if k % 2 == 0 else r * 0.6
        d.line([(x, y), (x + rr * math.cos(a), y + rr * math.sin(a))], fill=GOLD if k % 2 else WHITE)


def harbor(tick):
    img = kit.canvas(SKY); d = ImageDraw.Draw(img)
    stars(d, tick)
    for x, h in ((0, 7), (5, 11), (9, 6), (48, 8), (53, 13), (58, 9)):                        # the city across the water
        d.rectangle([x, 27 - h, x + 4, 27], fill=(32, 36, 86))
        for y in range(29 - h, 26, 3):
            d.point((x + 1 + (y % 2) * 2, y), fill=(214, 176, 70))
    d.rectangle([0, 27, W - 1, H - 1], fill=(10, 24, 66))
    for k in range(14):
        x, y = (k * 11 + tick) % W, 28 + (k * 3) % 4
        d.line([(x, y), (x + 2, y)], fill=(46, 76, 140))
    return img, d


def liberty(d, lit=1.0, lift=1.0):
    """The statue: pedestal, robe, crowned head, tablet, and the torch arm raised by `lift` 0..1. Returns the flame's spot."""
    d.rectangle([23, 29, 43, 31], fill=STONE_LO)
    d.rectangle([26, 27, 40, 28], fill=STONE_HI)
    d.rectangle([28, 25, 38, 26], fill=STONE)
    d.polygon([(30, 16), (36, 16), (39, 24), (28, 24)], fill=COPPER)  # robe
    for top, bottom in ((32, 31), (35, 36)):
        d.line([(top, 18), (bottom, 24)], fill=COPPER_LO)
    d.line([(30, 17), (36, 21)], fill=COPPER_HI)  # the sash of the robe
    d.rectangle([32, 15, 34, 16], fill=COPPER)  # neck
    d.ellipse([31, 10, 36, 15], fill=COPPER)  # head
    for end in ((28, 10), (29, 8), (32, 6), (35, 6), (38, 8), (39, 10)):  # crown rays
        d.line([((end[0] + 33.5) / 2, (end[1] + 12) / 2), end], fill=COPPER_HI)
    d.line([(31, 10), (36, 10)], fill=COPPER_HI)
    d.point((32, 12), fill=COPPER_LO)
    d.point((35, 12), fill=COPPER_LO)
    d.polygon([(37, 17), (42, 15), (43, 22), (38, 23)], fill=COPPER_HI, outline=COPPER_LO)  # tablet
    hx, hy = round(27 - 6 * lift), round(19 - 10 * lift)
    d.line([(30, 18), (round(27 - 4 * lift), round(20 - 5 * lift)), (hx, hy)], fill=COPPER, width=2)  # sleeve and arm
    d.rectangle([hx - 1, hy - 1, hx, hy], fill=COPPER_HI)  # hand
    d.line([(hx, hy - 2), (hx, hy - 1)], fill=COPPER_HI)
    d.line([(hx - 2, hy - 3), (hx + 2, hy - 3)], fill=GOLD)
    if lit > 0:
        d.polygon([(hx - 2, hy - 4), (hx, hy - 4 - 3.5 * lit), (hx + 2, hy - 4)], fill=FLAME)
        d.line([(hx, hy - 4), (hx, hy - 4 - round(1.5 * lit))], fill=YELLOW)
    return hx, hy - 5


FONT = {"M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
        "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
        "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110")}


def garden(tick):
    """The Garden at night: the round drum, lit ribs and its initials on the front."""
    img = kit.canvas(SKY); d = ImageDraw.Draw(img)
    stars(d, tick, 10, 7)
    for x, h in ((0, 24), (6, 18), (54, 20), (60, 27)):
        d.rectangle([x, 29 - h, x + 4, 29], fill=(18, 20, 48))
    d.rectangle([9, 8, 55, 28], fill=(70, 66, 80))
    d.ellipse([9, 3, 55, 13], fill=(96, 92, 108), outline=SILVER)
    for x in range(11, 55, 4):
        d.line([(x, 12), (x, 27)], fill=(150, 134, 100))
    d.rectangle([18, 13, 46, 23], fill=BLUE_LO, outline=WHITE)
    x = 22
    for ch in "MSG":
        for dy, row in enumerate(FONT[ch]):
            for dx, on in enumerate(row):
                if on == "1":
                    d.point((x + dx, 15 + dy), fill=WHITE)
        x += 8
    for k, x in enumerate(range(10, 56, 3)):                                                      # chasing bulbs
        d.point((x, 25), fill=GOLD if (k + tick) % 3 else (90, 70, 20))
    d.rectangle([0, 29, W - 1, H - 1], fill=(30, 30, 40))
    for x in range(2, W, 10):
        d.line([(x, 30), (x + 4, 30)], fill=(150, 130, 40))
    return img, d


def train(d, x, tick):
    """A steel subway train, its nose at x, running to the right and stretching back off the panel."""
    d.rectangle([x - 130, 5, x - 4, 27], fill=SILVER)
    d.polygon([(x - 4, 5), (x, 11), (x, 27), (x - 4, 27)], fill=SILVER)
    d.rectangle([x - 130, 19, x, 21], fill=BLUE)
    d.line([(x - 130, 23), (x, 23)], fill=RED)
    for wx in range(x - 14, x - 130, -12):
        d.rectangle([wx, 9, wx + 8, 16], fill=(255, 224, 120))
        d.rectangle([wx + 2, 12, wx + 3, 16], fill=(60, 40, 30)); d.ellipse([wx + 1, 10, wx + 4, 13], fill=(60, 40, 30))
        d.line([(wx + 10, 7), (wx + 10, 25)], fill=(72, 78, 92))
    d.rectangle([x - 3, 10, x - 1, 16], fill=(255, 224, 120))
    d.point((x, 24), fill=WHITE)
    for wx in range(x - 10, x - 130, -14):
        d.ellipse([wx - 2, 26, wx + 2, 30], fill=(40, 40, 48))


def taxi(d, x, tick):
    """A yellow cab heading right, rear bumper at x."""
    d.polygon([(x + 7, 13), (x + 12, 6), (x + 27, 6), (x + 33, 13)], fill=YELLOW)
    d.rectangle([x, 13, x + 41, 25], fill=YELLOW)
    d.polygon([(x + 10, 13), (x + 13, 8), (x + 18, 8), (x + 18, 13)], fill=(40, 60, 90))
    d.polygon([(x + 21, 13), (x + 21, 8), (x + 26, 8), (x + 30, 13)], fill=(40, 60, 90))
    d.rectangle([x + 16, 3, x + 23, 5], fill=WHITE)
    for k, cx in enumerate(range(x + 2, x + 40, 2)):
        d.rectangle([cx, 16 + 2 * (k % 2), cx + 1, 17 + 2 * (k % 2)], fill=BLACK)
    d.rectangle([x + 40, 15, x + 41, 17], fill=WHITE); d.rectangle([x, 15, x, 18], fill=RED_HI)
    for wx in (x + 8, x + 32):
        d.ellipse([wx - 5, 21, wx + 5, 31], fill=(30, 30, 38), outline=(96, 98, 112))
        d.ellipse([wx - 2, 24, wx + 2, 28], fill=SILVER)
        d.point((wx + round(1.5 * math.cos(tick * 2)), 26 + round(1.5 * math.sin(tick * 2))), fill=BLACK)


class Rangers(Team):
    name = "rangers"
    colors = Colors(primary=BLUE, secondary=BLUE_HI, outline=RED_HI, highlight=WHITE)
    mode = "torch"
    two_lines = False

    def intro_frames(self, event):
        """The torch for goal and win, the subway and taxi for the quick events.

        Params: event - the events.Event being drawn. Returns a list of frames. Raises nothing.
        Example: intro_frames(events.EVENTS["goal"]) is the torch.
        """
        self.two_lines = len(event.lines) > 1
        return super().intro_frames(event)

    def uncover_frames(self, event):
        """The taxi needs longer than the usual quick reveal to cross the panel.

        Params: event - the events.Event being drawn. Returns a frame count. Raises nothing.
        Example: uncover_frames(events.EVENTS["power_play"]) is 10.
        """
        return 10 if event.quick else event.uncover

    def two_line_colors(self, flash):
        """Light blue letters, red while they flash, over a red shadow.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(False) gives light blue on red.
        """
        return (RED_HI if flash else BLUE_HI), RED_SHADOW

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(13)
        for k in range(14):
            x, y = (rng.randrange(W) + round(2 * math.sin((tick + k) * 0.5))) % W, (rng.randrange(H) + tick // 2) % H
            d.point((x, y), fill=(BLUE_LO, RED_LO, (90, 90, 104))[k % 3])
        if self.two_lines:  # the kit draws no foreground on these, so the line goes behind the words
            self._bottom_line(d, tick)

    def foreground(self, img, tick):
        self._bottom_line(ImageDraw.Draw(img), tick)

    def _bottom_line(self, d, tick):
        for x in range(W):
            d.point((x, H - 1), fill=(BLUE, WHITE, RED)[((x - tick) // 4) % 3])

    # --- long intro: Liberty's torch ----------------------------------------------------------------------------
    def intro(self):
        """The statue raising and lighting her torch, ending on the flare.

        Params: none. Returns a list of frames. Raises nothing. Example: Rangers().intro().
        """
        self.mode = "torch"
        frames = []

        def scene(i, lit, lift):
            img, d = harbor(i); spot = liberty(d, lit, lift); return img, d, spot

        for i in range(3):                                                                   # night on the harbor
            frames.append(scene(i, 0, 0)[0])
        for i in range(6):                                                                   # up goes the torch
            frames.append(scene(3 + i, 0, (i + 1) / 6)[0])
        for i, lit in enumerate((0.4, 0.8, 1.0, 1.3, 1.6)):                                    # it catches
            img, d, (x, y) = scene(9 + i, lit, 1)
            if i > 1:
                flare(d, x, y, 3 + i * 2, turn=i * 0.4)
            frames.append(img)
        for i, r in enumerate((14, 18, 22)):                                                    # and blazes
            img, d, (x, y) = scene(14 + i, 1.6, 1); flare(d, x, y, r, 16, i * 0.25)
            d.ellipse([x - 3 - i, y - 3 - i, x + 3 + i, y + 3 + i], fill=GOLD); d.ellipse([x - 1 - i, y - 1 - i, x + 1 + i, y + 1 + i], fill=WHITE)
            frames.append(img)
        for i, r in enumerate((12, 24, 38)):
            img = frames[-1].copy(); d = ImageDraw.Draw(img)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 150, 30)); d.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=(255, 214, 110))
            frames.append(img)
        self._src, self._at = frames[-1], (x, y)
        return frames

    def _light(self, card, progress):
        r = progress * 74                                                                       # the light opens from the torch
        x, y = self._at
        mask = Image.new("L", (W, H), 255); d = ImageDraw.Draw(mask)
        d.ellipse([x - r, y - r, x + r, y + r], fill=0)
        card.paste(self._src, (0, 0), mask)
        if 0 < progress < 0.95:
            ImageDraw.Draw(card).ellipse([x - r, y - r, x + r, y + r], outline=GOLD)

    # --- quick intro: subway, the Garden, a cab -----------------------------------------------------------------
    def quick_intro(self):
        """The subway train, the Garden and the taxi pulling in.

        Params: none. Returns a list of frames. Raises nothing. Example: Rangers().quick_intro().
        """
        self.mode = "transit"
        frames = []
        for i, x in enumerate((10, 34, 60, 84, 112, 150)):                                        # the train tears past
            img, d = garden(i)
            if x < 64:
                d.rectangle([max(0, x), 0, W - 1, H - 1], fill=(10, 10, 18))                      # still in the tunnel ahead of it
                d.line([(0, 30), (W - 1, 30)], fill=(90, 90, 104))
            train(d, x, i)
            frames.append(img)
        frames += [garden(6 + i)[0] for i in range(9)]                                             # the Garden
        for i, x in enumerate((-36, -16)):                                                         # here comes a cab
            img, d = garden(15 + i); taxi(d, x, i); frames.append(img)
        self._src = frames[-3]  # the Garden with no cab on it
        return frames

    def _follow_cab(self, card, progress):
        x = round(-4 + progress * 72)                                                               # the card arrives behind the cab
        behind = self._src
        if x + 4 < W:
            left = max(0, x + 4)
            card.paste(behind.crop((left, 0, W, H)), (left, 0))
        if x < W:
            taxi(ImageDraw.Draw(card), x, int(progress * 8))

    def uncover(self, card, progress):
        """Draw what is left of the light or the taxi's cover over the card.

        Params: card - the card frame, changed in place; progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 0.5) leaves half the cover.
        """
        if self.mode == "transit":
            self._follow_cab(card, progress)
        else:
            self._light(card, progress)

