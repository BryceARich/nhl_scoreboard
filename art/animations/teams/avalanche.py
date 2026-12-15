"""Colorado Avalanche: a mountain at night, a slide into a whiteout, snow and drifts."""

import math
import random

from PIL import ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

BLUE = (30, 100, 190)
ROCK = (38, 42, 66)
ROCK_EDGE = (80, 90, 130)
SNOW = (235, 240, 255)
SHADE = (130, 170, 220)

# The mountain ridge: the height of the rock's top edge at each x.
RIDGE = [(0, 27), (8, 20), (12, 22), (21, 5), (26, 11), (30, 9), (39, 19), (46, 15), (55, 24), (63, 22)]
STARS = [(3, 3), (11, 9), (34, 3), (45, 7), (52, 2), (60, 11), (40, 11)]
CRACK = [(17, 10), (19, 8), (21, 10), (23, 8), (25, 11), (27, 10), (29, 12)]


def ridge(x):
    for (x0, y0), (x1, y1) in zip(RIDGE, RIDGE[1:]):
        if x0 <= x <= x1:
            return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return H


def puff(d, x, y, r):
    d.ellipse([x - r, y - r + 1, x + r, y + r + 1], fill=SHADE)
    d.ellipse([x - r, y - r, x + r - 1, y + r - 1], fill=SNOW)


class Avalanche(Team):
    name = "avalanche"
    colors = Colors(primary=(150, 40, 78), secondary=BLUE, outline=(60, 150, 240), highlight=SNOW)

    def __init__(self):
        self.rng = random.Random(19)
        self.blobs = [(self.rng.random(), self.rng.uniform(-1, 1), self.rng.uniform(0.5, 1.0)) for _ in range(90)]
        self.flakes = [(self.rng.randrange(W), self.rng.randrange(H), self.rng.choice([1, 1, 2])) for _ in range(22)]

    # --- Intros ----------------------------------------------------------------------------------

    def intro(self):
        frames = [self._mountain(i) for i in range(6)]
        for i in range(7):
            f = self._mountain(i + 6, shake=(i % 2) if i > 2 else 0)
            self._crack(f, (i + 1) / 5)
            frames.append(f)
        for i in range(14):
            f = self._mountain(i + 13, shake=i % 2)
            self._slide(f, (i + 1) / 14)
            frames.append(f)
        base = frames[-1]
        for i in range(7):
            f = base.copy()
            self._billow(f, (i + 1) / 7)
            frames.append(f)
        return frames + [kit.canvas(SNOW)] * 2

    def quick_intro(self):
        """A gust of snow blowing across from the left."""
        frames = []
        for i in range(6):
            f = kit.canvas()
            d = ImageDraw.Draw(f)
            front = -8 + (W + 24) * ((i + 1) / 6)
            for y in range(-2, H + 6, 6):
                puff(d, round(front + 4 * math.sin(y * 0.6 + i)), y, 6)
            d.rectangle([-1, 0, round(front - 4), H - 1], fill=SNOW)
            frames.append(f)
        return frames

    def uncover(self, card, progress):
        d = ImageDraw.Draw(card)
        edge = -6 + (H + 12) * progress**1.5
        for x in range(-4, W + 8, 6):
            puff(d, x, round(edge + 3 * math.sin(x * 0.5) + 5), 6)
        d.rectangle([0, min(H - 1, round(edge + 6)), W - 1, H - 1], fill=SNOW)

    # --- Card styling ----------------------------------------------------------------------------

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for x, y, speed in self.flakes:
            d.point(((x + (tick // 3) % 2) % W, (y + tick * speed) % H), fill=(110, 130, 180))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 3 + round(1.3 * math.sin(x * 0.35) + 0.7 * math.sin(x * 0.9))
            d.line([(x, top), (x, H - 1)], fill=SNOW)
            d.point((x, H - 1), fill=SHADE)

    # --- Scene -----------------------------------------------------------------------------------

    def _mountain(self, tick, shake=0):
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        for i, (x, y) in enumerate(STARS):
            d.point((x, y), fill=(90, 90, 120) if (tick + i) % 7 else (220, 220, 255))
        for x in range(W):
            top = ridge(max(0, min(W - 1, x + shake)))
            d.line([(x, top), (x, H - 1)], fill=ROCK)
            d.point((x, top), fill=ROCK_EDGE)
        for x in range(16, 30):  # snow cap on the tall peak
            top = ridge(x + shake)
            d.line([(x, top), (x, min(top + 3 + (x % 3), 12))], fill=SNOW if top <= 12 else ROCK)
        return img

    def _crack(self, img, progress):
        d = ImageDraw.Draw(img)
        path = CRACK[: max(2, round(len(CRACK) * progress))]
        d.line(path, fill=BLUE, width=1)
        d.line([(x, y + 1) for x, y in path], fill=BLACK)

    def _slide(self, img, t):
        """t runs 0..1 as the slide grows from under the peak to past the panel."""
        d = ImageDraw.Draw(img)
        front_x = 22 + 46 * t**1.4
        front_y = 11 + 24 * t**1.2
        size = 1.5 + 17 * t**1.6
        for along, across, scale in self.blobs:
            x = 22 + (front_x - 22) * along + across * size * 1.6 * (0.3 + along)
            y = 11 + (front_y - 11) * along + across * size * 0.35
            puff(d, round(x), round(y), max(1, round(size * scale * (0.35 + 0.65 * along))))
        for _ in range(int(10 + 50 * t)):
            x = self.rng.uniform(front_x - size * 2.5, front_x + size * 2)
            d.point((x, self.rng.uniform(front_y - size * 2, front_y)), fill=SNOW)

    def _billow(self, img, t):
        """A wall of snow rising from the bottom until it covers everything."""
        d = ImageDraw.Draw(img)
        level = H + 6 - (H + 16) * t
        for x in range(-4, W + 8, 6):
            puff(d, x, round(level + 3 * math.sin(x * 0.7 + t * 9) + 4), 7)
        d.rectangle([0, min(H - 1, max(0, round(level + 6))), W - 1, H - 1], fill=SNOW)
