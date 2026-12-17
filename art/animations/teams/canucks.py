"""Vancouver Canucks: an orca's breach and a lumberjack's chop, in blue and green.

Long intro (goal, win): mountains at dusk over the sea, an orca's fin circles in, the orca leaps and dives back, and its
splash floods the panel and drains away to the card.
Quick intro (power play, penalty kill): a logger takes two axe blows at a great cedar, it falls toward the screen, and
the boughs drop away to the card.
Card: blue letters with a green outline, rain behind and a blue and green wave along the bottom.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

BLUE, BLUE_HI, BLUE_LO = (20, 72, 216), (84, 150, 255), (6, 22, 84)
GREEN, GREEN_HI, GREEN_LO = (0, 184, 88), (80, 236, 140), (0, 82, 40)
WHITE, ICE = (240, 248, 250), (150, 196, 214)
SEA, ORCA, ORCA_RIM, SADDLE = (6, 34, 66), (4, 6, 12), (96, 170, 220), (120, 132, 150)
BARK, BARK_HI, WOOD, SKIN, BEARD = (112, 64, 34), (150, 92, 50), (232, 190, 120), (214, 158, 116), (100, 52, 24)


# The orca in side view, nose right, centred on (0, 0): (polygon, fill, has a rim).
ORCA_PARTS = (
    ([(21, 2), (19, -1), (13, -4), (4, -5), (-10, -2), (-15, -2), (-23, -9), (-20, 0), (-23, 9), (-15, 3), (-9, 5),
      (1, 7), (12, 7), (19, 5)], ORCA, True),
    ([(8, -4), (-2, -14), (-5, -13), (-5, -4)], ORCA, True),  # the tall dorsal fin
    ([(8, 5), (2, 12), (0, 11), (1, 6)], ORCA, True),  # flipper
    ([(19, 4), (12, 6), (1, 6), (-7, 3), (0, 2), (6, 3), (15, 2)], WHITE, False),  # white belly and flank
    ([(11, -2), (14, -3), (16, -1), (13, 0)], WHITE, False),  # eye patch
    ([(-6, -2), (-1, -3), (-2, -1)], SADDLE, False),
)


def draw_orca(d, cx, cy, angle, scale=0.85):
    """The orca centred at (cx, cy); a positive angle, in degrees, lifts its nose."""
    cos, sin = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for points, fill, rim in ORCA_PARTS:
        turned = [(cx + scale * (x * cos + y * sin), cy + scale * (y * cos - x * sin)) for x, y in points]
        d.polygon(turned, fill=fill, outline=ORCA_RIM if rim else None)


def fin(d, x, y, h, way=1):
    """An orca's tall, straight dorsal fin cutting the water at (x, y), heading `way` (1 right, -1 left)."""
    shape = [(0.45, 0), (0.15, -0.6), (-0.15, -1.15), (-0.3, -1.1), (-0.25, -0.5), (-0.4, 0)]
    d.polygon([(x + way * a * h, y + b * h) for a, b in shape], fill=ORCA, outline=ORCA_RIM)
    for k in range(1, 8):  # its wake
        back = x - way * (h * 0.4 + 1 + k)
        d.point((back, y + k // 3), fill=ICE)
        d.point((back, y - k // 4), fill=(40, 100, 140))


def waves(d, tick, y0):
    for r, y in enumerate(range(y0, H, 2)):
        for k in range(5):
            x = (k * 15 + r * 7 - tick * (1 + r % 2)) % (W + 8) - 4
            d.line([(x, y), (x + 2 + r % 3, y)], fill=(30, 84, 128))


def dusk(tick, horizon=20):
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(horizon):
        t = y / horizon
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((12, 16, 60), (176, 90, 110))))
    d.polygon([(-4, 20), (10, 5), (20, 14), (30, 7), (44, 20)], fill=(26, 46, 92))
    d.polygon([(24, 20), (44, 4), (55, 13), (60, 9), (70, 20)], fill=(20, 36, 74))
    for px, py in ((10, 5), (30, 7), (44, 4)):  # snow caps
        d.polygon([(px, py), (px - 3, py + 3), (px - 1, py + 2), (px + 1, py + 4), (px + 3, py + 3)], fill=(190, 196, 220))
    d.rectangle([0, horizon, W - 1, H - 1], fill=SEA)
    waves(d, tick, horizon + 2)
    return img, d


def spray(d, cx, cy, n, r, seed):
    rng = random.Random(seed)
    for _ in range(n):
        a = rng.uniform(math.pi, 2 * math.pi)
        rr = rng.random() * r
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8
        d.line([(x, y), (x, y + 1)], fill=WHITE if rng.random() > 0.4 else ICE)


def white_water(img, level, tick):
    d = ImageDraw.Draw(img)
    top = max(0, round(level + 5))
    if top >= H:
        return
    d.rectangle([0, top, W - 1, H - 1], fill=(26, 92, 150))  # churning blue water...
    for x in range(-4, W + 8, 6):  # ...with a crest of foam
        y = round(level + 3 * math.sin(x * 0.7 + tick * 1.1) + 4)
        d.ellipse([x - 6, y - 5, x + 5, y + 5], fill=(214, 234, 244))
        d.ellipse([x - 5, y - 1, x + 4, y + 6], fill=(26, 92, 150))
    rng = random.Random(5)
    for k in range(70):
        x, y = rng.randrange(W), rng.randrange(H + 8) + top + 2
        if y < H:
            d.line([(x, y), (x + 1 + k % 3, y - (k % 2))], fill=(214, 234, 244) if k % 3 == 0 else (96, 170, 214))


def cedar(d, x, base, lean=0.0, grow=1.0, notch=0, tall=None):
    """A great cedar; `lean` tips it over (radians, positive to the right) around the stump.

    `tall` scales its height apart from its width, to foreshorten it as it falls toward us.
    """
    tall = grow if tall is None else tall

    def P(px, py):
        px, py = px * grow, py * tall
        return (x + px * math.cos(lean) + py * math.sin(lean), base - py * math.cos(lean) + px * math.sin(lean))

    d.polygon([P(-5, 0), P(5, 0), P(3, 24), P(-3, 24)], fill=BARK)
    for off in (-2, 1):
            d.line([P(off, 2), P(off, 18)], fill=BARK_HI)
    for y, half in ((12, 13), (18, 11), (23, 8), (28, 5)):
        d.polygon([P(-half, y), P(0, y + 9), P(half, y), P(0, y + 3)], fill=GREEN_LO)
        d.line([P(-half, y), P(0, y + 9), P(half, y)], fill=GREEN, width=2 if grow > 2 else 1)
    if notch:
        d.polygon([P(-5.5, 3), P(-5.5 + notch, 5.5), P(-5.5, 8)], fill=WOOD)


def logger(d, x, swing):
    """A bearded logger in a blue and green plaid shirt; swing 0 axe back .. 1 axe in the tree."""
    for side in (-1, 1):  # legs
        d.line([(x + side * 2, 24), (x + side * 5, 30)], fill=(60, 66, 96), width=3)
    d.rectangle([x - 4, 15, x + 4, 24], fill=BLUE)
    for k in (-2, 2):
        d.line([(x + k, 15), (x + k, 24)], fill=GREEN)
    d.line([(x - 4, 19), (x + 4, 19)], fill=GREEN)
    d.ellipse([x - 3, 8, x + 3, 15], fill=SKIN)
    d.pieslice([x - 3, 8, x + 3, 17], 20, 160, fill=BEARD)
    d.rectangle([x - 3, 7, x + 3, 9], fill=(220, 60, 40))
    d.point((x + 1, 11), fill=BLACK)
    hand = (x - 7 + 17 * swing, 11 + 10 * swing)
    head = (x - 13 + 31 * swing, 5 + 20 * swing)
    d.point((x + 4, 12), fill=SKIN)  # nose
    d.line([(x - 3, 17), hand], fill=BLUE, width=2)
    d.line([(x + 2, 17), hand], fill=BLUE_HI, width=2)
    d.line([hand, head], fill=WOOD, width=1)
    d.rectangle([hand[0] - 1, hand[1] - 1, hand[0], hand[1]], fill=SKIN)
    d.polygon([(head[0] - 2, head[1] - 3), (head[0] + 3, head[1]), (head[0], head[1] + 3)], fill=(200, 208, 220))


def grove(tick):
    img = kit.canvas((10, 20, 44))
    d = ImageDraw.Draw(img)
    for x, h in ((3, 22), (11, 16), (53, 18), (61, 25)):
        d.polygon([(x - 5, 29), (x, 29 - h), (x + 5, 29)], fill=(6, 44, 40))
    rng = random.Random(3)
    for k in range(20):
        x, y = rng.randrange(W), (rng.randrange(H) + tick * 3) % H
        d.line([(x, y), (x, y + 1)], fill=(46, 66, 110))
    d.rectangle([0, 30, W - 1, H - 1], fill=(34, 24, 18))
    return img, d


class Canucks(Team):
    name = "canucks"
    colors = Colors(primary=BLUE, secondary=BLUE_HI, outline=GREEN, highlight=WHITE)
    mode = "breach"

    def two_line_colors(self, flash):
        """Light blue letters on a dark green shadow, green while they flash.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(False) gives light blue on dark green.
        """
        return (GREEN if flash else BLUE_HI), GREEN_LO

    def background(self, img, tick):
        """Thin blue and green rain behind the letters.

        Params: img - the card frame
        tick - frame number. Returns nothing. Raises nothing.
        Example: background(card, 3)
        """
        d = ImageDraw.Draw(img)
        rng = random.Random(17)
        for k in range(14):  # rain
            x, y = rng.randrange(W), (rng.randrange(H) + tick * 2) % H
            d.line([(x, y), (x, y + 1)], fill=BLUE_LO if k % 2 else GREEN_LO)

    def foreground(self, img, tick):
        """A rolling blue and green wave along the bottom.

        Params: img - the card frame
        tick - frame number. Returns nothing. Raises nothing.
        Example: foreground(card, 3)
        """
        d = ImageDraw.Draw(img)
        for x in range(W):
            y = H - 2 + round(math.sin((x - tick * 2) * 0.4))
            d.point((x, y), fill=GREEN if (x // 6) % 2 else BLUE)

  # --- long intro: the orca breach ----------------------------------------------------------------------------
    def intro(self):
        """The orca breach, for goal and win.

        Params: none. Returns the frames
        the last one covers the panel. Raises nothing.
        Example: frames = Canucks().intro()
        """
        self.mode = "breach"
        frames = [dusk(i)[0] for i in range(2)]
        for i, x in enumerate((-1, 9, 19, 29, 39, 47)):  # the fin circles in: away, far off...
            img, d = dusk(2 + i)
            fin(d, x, 23, 7)
            frames.append(img)
        for i, x in enumerate((52, 44, 35, 26, 18)):  # ...and back, closer
            img, d = dusk(8 + i)
            fin(d, x, 27 + i // 2, 9 + i, way=-1)
            frames.append(img)
        img, d = dusk(13)
        frames.append(img)  # gone...
        leap = ((19, 27, 62), (23, 19, 50), (27, 14, 32), (33, 12, 8), (39, 13, -16), (44, 18, -40), (47, 26, -60))
        for i, (x, y, a) in enumerate(leap):
            img, d = dusk(14 + i)
            draw_orca(d, x, y, a)
            d.rectangle([0, 26, W - 1, H - 1], fill=SEA)
            waves(d, 14 + i, 27)
            spray(d, 20, 27, 40 - i * 4, 8 + i * 3, i)
            if i > 4:
                spray(d, 48, 27, (i - 4) * 30, 10 + (i - 4) * 8, i + 9)
            frames.append(img)
        base = frames[-1]
        for i, level in enumerate((20, 9, -2, -12)):  # and the splash floods us
            img = base.copy()
            white_water(img, level, i)
            frames.append(img)
        self._src = frames[-1]
        return frames

    def _drain(self, card, progress):
        level = round(progress * (H + 14)) - 6  # the water drains away
        d = ImageDraw.Draw(card)
        if level < H:
            white_water(card, level, int(progress * 6))

  # --- quick intro: the lumberjack chop -----------------------------------------------------------------------
    def quick_intro(self):
        """The lumberjack chop, for power play and penalty kill.

        Params: none. Returns the frames
        the last one covers the panel. Raises nothing.
        Example: frames = Canucks().quick_intro()
        """
        self.mode = "chop"
        frames = []

        def add(swing, notch, lean=0.0, chips=0, shake=0):
            img, d = grove(len(frames))
            cedar(d, 40 + shake, 30, lean, 1.0, notch)
            logger(d, 17 + round(swing * 2), swing)
            rng = random.Random(len(frames))
            for _ in range(chips):
                d.point((35 - rng.randrange(14), 22 + rng.randrange(8) - 3), fill=WOOD)
            frames.append(img)

        add(0, 0)
        add(1.0, 5, chips=10, shake=1)  # CHOP
        add(0.0, 5)
        add(1.0, 9, chips=12, shake=-1)  # CHOP
        add(0.3, 9, -0.08)  # TIM-
        add(0.3, 9, 0.1)  # BER
        # Over it comes, straight at us: the top drops down the panel as the boughs spread past its edges.
        for grow, tall, base in ((1.6, 0.8, 34), (2.3, 0.8, 39), (3.3, 0.85, 45), (5.0, 1.0, 54)):
            img, d = grove(len(frames))
            logger(d, 9, 0.2)
            d.rectangle([36, 26, 44, 30], fill=BARK)  # the stump it left
            d.line([(36, 26), (44, 26)], fill=WOOD, width=2)
            cedar(d, 34, base, 0.0, grow, 0, tall)
            frames.append(img)
        img = frames[-1].copy()
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W - 1, H - 1], fill=(0, 56, 30))
        rng = random.Random(4)
        for _ in range(46):
            px, py = rng.randrange(W), rng.randrange(H)
            d.line([(px - 3, py + 2), (px, py), (px + 3, py + 2)], fill=GREEN if rng.random() > 0.3 else GREEN_HI)
        frames.append(img)
        self._src = img
        return frames

    def _boughs(self, card, progress):
        dy = round(progress ** 1.3 * (H + 8))  # the boughs crash down and away
        if dy < H:
            mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
            d.rectangle([0, dy + 4, W - 1, H], fill=255)
            for x in range(-3, W + 4, 7):
                d.polygon([(x - 4, dy + 5), (x, dy - 2), (x + 4, dy + 5)], fill=255)
            sheet = self._src
            card.paste(sheet, (0, 0), mask)

    def uncover(self, card, progress):
        """Drain the water or drop the boughs off `card`, whichever intro ran.

        Params: card - the frame to draw on
        progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 0.5)
        """
        if self.mode == "chop":
            self._boughs(card, progress)
        else:
            self._drain(card, progress)
