"""Los Angeles Kings: a scepter slam and a spinning crown, in silver and purple.

Long intro (goal, win): a king waits far off on a throne up a flight of steps, stands, raises a blazing scepter and slams
it down; rings and cracks race forward and the screen shatters into the card.
Quick intro (power play, penalty kill): a jeweled crown turns once as it comes down to the screen, stops facing front,
and a glint sweeps across it, opening the card.
Card: silver letters with a white outline, faint sparkles behind, a silver and purple line along the bottom.
The king is only a few pixels, so the crown (silver), face (skin) and scepter (red gem) each keep their own color.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

SILVER, SILVER_HI, SILVER_LO = (158, 168, 190), (214, 222, 238), (90, 96, 118)
LETTER = (128, 140, 170)
WHITE, PURPLE, PURPLE_LO, RED = (246, 246, 250), (120, 46, 190), (46, 14, 82), (214, 28, 58)
SKIN, FUR, NIGHT, EYE = (224, 164, 116), (188, 188, 204), (8, 6, 16), (24, 10, 14)

# The crown's eight points round its ring: how tall each one is, going round from the front.
POINTS = (18, 15, 12, 14, 16, 14, 12, 15)
IMPACT = (41, 19)  # where the scepter strikes


def sparkle(d, x, y, r, color=WHITE):
    d.line([(x - r, y), (x + r, y)], fill=color)
    d.line([(x, y - r), (x, y + r)], fill=color)


def crown(d, cx, cy, s, turn=0.0):
    """A jeweled crown with its base at cy, turned `turn` radians from the front; s 1.0 is 29 px wide."""

    def at(angle, height):
        """Where a spot on the ring lands: the near side of the band dips, the far side rises."""
        return cx + 14 * s * math.sin(angle), cy - height * s + 1.5 * s * math.cos(angle)

    ring = []  # (depth, angle, height) for each point and the valley after it
    for k, tall in enumerate(POINTS):
        angle = turn + k * math.tau / 8
        ring.append((math.cos(angle), angle, tall))
    walls = []
    for k in range(32):  # the wall of the crown, in thin slices, farthest first
        a0, a1 = turn + k * math.tau / 32, turn + (k + 1) * math.tau / 32

        def top(step):
            point, part = divmod(step / 4, 1)
            near = min(part, 1 - part) * 2  # 0 at a point, 1 in the valley between two
            tall = POINTS[int(point) % 8 if part < 0.5 else (int(point) + 1) % 8]
            return tall + (6 - tall) * near

        walls.append((math.cos((a0 + a1) / 2), a0, a1, top(k), top(k + 1)))
    for depth, a0, a1, t0, t1 in sorted(walls):
        front = depth >= -0.05
        d.polygon([at(a0, 0), at(a1, 0), at(a1, t1), at(a0, t0)], fill=SILVER if front else SILVER_LO)
        d.line([at(a0, t0), at(a1, t1)], fill=SILVER_HI if front else SILVER)
        d.polygon([at(a0, 0), at(a1, 0), at(a1, -4), at(a0, -4)], fill=SILVER_LO if front else PURPLE_LO)
        if front:
            d.line([at(a0, 0), at(a1, 0)], fill=SILVER_HI)
    for depth, angle, tall in sorted(ring):  # a pearl on every point
        x, y = at(angle, tall + 1)
        r = max(0.6, 1.7 * s * (0.75 + 0.25 * depth))
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE if depth >= -0.05 else SILVER_LO)
    for k in range(8):  # jewels on the band: one red one marks the front, so the turn can be followed
        angle = turn + k * math.tau / 8
        depth = math.cos(angle)
        if depth > 0.2:
            x, y = at(angle, -2)
            r = 2.1 * s
            half = r * depth
            d.polygon([(x - half, y), (x, y - r), (x + half, y), (x, y + r)], fill=RED if k == 0 else PURPLE)


def great_hall():
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    d.polygon([(25, 0), (39, 0), (47, 19), (17, 19)], fill=(28, 24, 46))  # one high shaft of light
    for x, h in ((3, 26), (12, 20), (51, 20), (60, 26)):  # banners, shorter further back
        half = 2 if h > 22 else 1
        d.rectangle([x - half, 0, x + half, h - 4], fill=PURPLE_LO)
        d.polygon([(x - half, h - 4), (x, h - 1), (x + half, h - 4)], fill=PURPLE_LO)
        d.line([(x, 0), (x, h - 6)], fill=SILVER_LO)
    for n, (y, half) in enumerate(((19, 11), (22, 15), (25, 19), (28, 23))):  # the steps up to the throne
        d.rectangle([32 - half, y, 32 + half, y + 2], fill=(70 - n * 6, 66 - n * 6, 92 - n * 7))
        d.line([(32 - half, y), (32 + half, y)], fill=SILVER_LO)
    d.rectangle([0, 31, W - 1, 31], fill=(30, 18, 40))
    d.polygon([(30, 19), (34, 19), (39, 31), (25, 31)], fill=(150, 20, 44))  # red carpet
    d.rectangle([24, 4, 40, 18], fill=PURPLE_LO, outline=SILVER_LO)  # tall throne back
    d.pieslice([24, 0, 40, 9], 180, 360, fill=PURPLE_LO, outline=SILVER_LO)
    d.rectangle([25, 5, 39, 6], fill=PURPLE_LO)
    for x in (22, 42):  # its arms
        d.rectangle([x - 1, 13, x + 1, 18], fill=SILVER_LO)
        d.point((x, 12), fill=SILVER)
    return img, d


def small_king(d, stand, scepter):
    """The king on his throne: `stand` lifts him, `scepter` is "rest", "high", "swing" or "down"."""
    y = -2 if stand else 0
    hem = 27 if stand else 26
    d.polygon([(29, 11 + y), (35, 11 + y), (64 - hem, 18), (hem, 18)], fill=PURPLE)  # robe
    d.line([(32, 14 + y), (32, 18)], fill=FUR)
    d.line([(29, 11 + y), (35, 11 + y)], fill=FUR)
    d.line([(hem, 18), (64 - hem, 18)], fill=FUR)
    d.rectangle([30, 7 + y, 34, 10 + y], fill=SKIN)
    d.polygon([(30, 10 + y), (34, 10 + y), (32, 13 + y)], fill=FUR)  # beard
    d.point((31, 8 + y), fill=EYE)
    d.point((33, 8 + y), fill=EYE)
    d.rectangle([29, 5 + y, 35, 6 + y], fill=SILVER_HI)  # crown: a band and three separate points
    for x, top in ((29, 3), (32, 2), (35, 3)):
        d.line([(x, top + y), (x, 4 + y)], fill=SILVER_HI)
        d.point((x, top - 1 + y), fill=WHITE)
    d.point((32, 5 + y), fill=RED)
    hand, tip, butt = {
        "rest": ((38, 14 + y), (39, 7 + y), (38, 18)),
        "high": ((39, 6 + y), (43, 2), (37, 10 + y)),
        "swing": ((40, 9), (46, 6), (36, 11)),
        "down": ((39, 13), IMPACT, (37, 7)),
    }[scepter]
    d.line([(35, 12 + y), hand], fill=PURPLE, width=2)
    d.line([butt, tip], fill=SILVER_HI)
    d.point(hand, fill=SKIN)
    d.ellipse([tip[0] - 1.5, tip[1] - 1.5, tip[0] + 1.5, tip[1] + 1.5], fill=RED, outline=WHITE)


class Kings(Team):
    name = "kings"
    colors = Colors(primary=LETTER, secondary=SILVER_HI, outline=WHITE, highlight=WHITE)
    two_lines = False

    def intro_frames(self, event):
        """The scepter slam for goal and win, the spinning crown for the quick events.

        Params: event - the events.Event being drawn. Returns a list of frames. Raises nothing.
        Example: intro_frames(events.EVENTS["goal"]) is the slam.
        """
        self.two_lines = len(event.lines) > 1
        return super().intro_frames(event)

    def two_line_colors(self, flash):
        """Light silver and white letters in turn, over gray.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(True) gives white on gray.
        """
        return (WHITE if flash else SILVER_HI), (70, 74, 92)

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(3)
        for k in range(14):
            x, y = rng.randrange(W), rng.randrange(H)
            phase = (tick + k * 3) % 12
            if phase < 4:
                sparkle(d, x, y, 1 + (phase in (1, 2)), (70, 74, 96) if k % 2 else (74, 32, 112))
        if self.two_lines:  # the kit draws no foreground on these, so the line goes behind the words
            self._bottom_line(d, tick)

    def foreground(self, img, tick):
        self._bottom_line(ImageDraw.Draw(img), tick)

    def _bottom_line(self, d, tick):
        for x in range(W):
            d.point((x, H - 1), fill=SILVER if (x - tick) % 8 < 5 else PURPLE)

    # --- long intro: the scepter slam ----------------------------------------------------------------------------

    def intro(self):
        self.mode = "scepter"
        frames = []

        def scene(stand, pose):
            img, d = great_hall()
            small_king(d, stand, pose)
            return img, d

        for i in range(7):  # far off, waiting on the throne; the gem winks
            img, d = scene(False, "rest")
            if i in (2, 3, 4):
                sparkle(d, 39, 7, (1, 3, 1)[i - 2])
            frames.append(img)
        frames += [scene(True, "rest")[0] for _ in range(4)]  # he stands
        for i in range(7):  # raises the scepter; the gem blazes
            img, d = scene(True, "high")
            sparkle(d, 43, 2, min(6, 1 + i))
            if i > 1:
                for a in range(0, 360, 45):
                    r = math.radians(a + (i % 2) * 15)
                    near, far = 4, 4 + min(i, 5) * 2
                    d.line(
                        [(43 + near * math.cos(r), 2 + near * math.sin(r)), (43 + far * math.cos(r), 2 + far * math.sin(r))],
                        fill=WHITE if i % 2 else SILVER_HI,
                    )
            frames.append(img)
        frames.append(scene(True, "swing")[0])
        for i, ring in enumerate((5, 11, 20, 31, 42, 52)):  # SLAM: rings and cracks race forward
            img, d = scene(False, "down")
            x0, y0 = IMPACT
            for q, color in ((ring, SILVER_HI), (ring * 0.6, PURPLE)):  # the near half only, rolling our way
                d.arc([x0 - q, y0 - q * 0.45, x0 + q, y0 + q * 0.45], 0, 180, fill=color, width=2)
            rng = random.Random(8)
            for a in (15, 70, 125, 170, 335):
                px, py = IMPACT
                for _ in range(min(5, i + 1)):
                    angle = math.radians(a + rng.randrange(-28, 28))
                    nx, ny = px + 8 * math.cos(angle), py + 6 * math.sin(angle)
                    d.line([(px, py), (nx, ny)], fill=WHITE)
                    px, py = nx, ny
            sparkle(d, x0, y0, max(1, 6 - i))
            if i == 0:
                img = Image.blend(img, kit.canvas(WHITE), 0.6)
            shaken = kit.canvas(NIGHT)
            shaken.paste(img, ((-2, 2, -2, 1, -1, 0)[i], (1, -1, 0, 0, 0, 0)[i]))
            frames.append(shaken)
        self._src = frames[-1]
        return frames

    def _shatter(self, card, progress):
        """The last frame breaks into tiles that tip over and fall away, the ones by the strike first."""
        rng = random.Random(5)
        size = 8
        for i in range(W // size):
            for j in range(H // size):
                delay = math.hypot(i * size + 4 - IMPACT[0], j * size + 4 - IMPACT[1]) / 100 + rng.random() * 0.1
                u = max(0.0, (progress - delay) / max(0.05, 1 - delay))
                tile = self._src.crop((i * size, j * size, i * size + size, j * size + size)).convert("RGBA")
                if u <= 0:
                    card.paste(tile, (i * size, j * size), tile)
                    continue
                tile = tile.rotate(rng.uniform(-60, 60) * u, resample=Image.NEAREST, expand=True)
                if u < 0.95:
                    card.paste(tile, (round(i * size + (i * size - 28) * u * 0.7), round(j * size + 30 * u * u)), tile)

    # --- quick intro: the spinning crown -------------------------------------------------------------------------

    def _spin(self, y, size, turn=0.0, glint=None):
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        for x in (3, 10, 53, 60):
            d.rectangle([x - 2, 0, x + 2, H], fill=PURPLE_LO)
        crown(d, 32, y, size, turn)
        if glint is not None:
            px = img.load()
            for x in range(W):
                for yy in range(H):
                    if 0 <= x + yy * 0.6 - glint < 6 and sum(px[x, yy]) > 180:
                        px[x, yy] = WHITE
            d.line([(glint + 3, 0), (glint + 3 - 19, 31)], fill=SILVER_HI)
            sparkle(d, max(2, min(61, glint - 4)), 7, 3)
        return img

    def quick_intro(self):
        self.mode = "gleam"
        frames = []
        path = ((12, 0.45), (13, 0.56), (15, 0.69), (17, 0.83), (19, 0.97), (22, 1.09), (24, 1.19))
        for i, (y, size) in enumerate(path):  # one slow turn as it comes down to us
            frames.append(self._spin(y, size, -math.tau * (len(path) - i) / len(path)))
        frames.append(self._spin(25, 1.24))  # it stops, facing front
        frames += [self._spin(25, 1.24, glint=g) for g in (4, 26, 48)]
        self._src = self._spin(25, 1.24)
        return frames

    def _sweep(self, card, progress):
        """The glint sweeps on across, and the card shows behind it."""
        edge = progress * (W + 26) - 4
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(edge, 0), (W + 30, 0), (W + 30, H), (edge - 19, H)], fill=255)
        card.paste(self._src, (0, 0), mask)
        if progress < 1:
            ImageDraw.Draw(card).line([(edge, 0), (edge - 19, 31)], fill=WHITE, width=2)

    def uncover(self, card, progress):
        if self.mode == "gleam":
            self._sweep(card, progress)
        else:
            self._shatter(card, progress)
