"""Calgary Flames: a prairie night whose tower flame runs down and burns the panel, and flames from the left."""

import math
import random

from PIL import ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

DEEP, RED, ORANGE, GOLD, HOT = (150, 20, 30), (200, 30, 40), (240, 110, 30), (250, 185, 40), (255, 235, 160)

NIGHT = (36, 30, 50)  # skyline fill
NIGHT_EDGE = (80, 70, 105)
GROUND = (26, 22, 30)
TOWER = (60, 52, 80)
ROOF_EDGE = (120, 108, 150)

TOWER_X = 52  # the tower is two columns wide, at TOWER_X and TOWER_X + 1
TOWER_TOP, GROUND_Y = 9, 26
STARS = [(4, 3), (13, 8), (30, 4), (40, 9), (60, 6), (22, 2)]
BLOCKS = [(1, 6, 21), (7, 12, 18), (13, 18, 20), (44, 49, 20), (56, 62, 19)]  # x0, x1, top
ROOF = [(19, 21), (23, 23), (28, 24), (34, 24), (39, 23), (44, 21)]  # a generic saddle-shaped roof


def ramp(depth):
    """Fire color by how far below the flame's tip a pixel is: dark red at the tip, white-hot at the base."""
    return DEEP if depth < 1 else RED if depth < 3 else ORANGE if depth < 6 else GOLD if depth < 10 else HOT


def top_at(x, level, t, amp=1.0):
    """The flame tip's height at column x: a few waves added up so it licks and flickers."""
    return level + amp * (3 * math.sin(x * 0.9 + t * 1.7) + 2 * math.sin(x * 0.37 - t * 2.3) + 2 * abs(math.sin(x * 1.9 + t * 0.9)))


def fire(d, level, t, x0=0, x1=W, amp=1.0, floor=H):
    """A band of fire from `level` down to `floor`, across columns x0 up to x1."""
    for x in range(x0, x1):
        top = round(top_at(x, level, t, amp))
        for y in range(max(0, top), floor):
            d.point((x, y), fill=ramp(y - top))


class Flames(Team):
    name = "flames"
    colors = Colors(primary=RED, secondary=GOLD, outline=GOLD, highlight=(255, 232, 170))

    def __init__(self):
        rng = random.Random(7)
        self.embers = [(rng.randrange(W), rng.randrange(H), rng.choice([1, 1, 2])) for _ in range(18)]

    # --- Intros ----------------------------------------------------------------------------------

    def intro(self):
        """Prairie night: the tower's flame flares, runs down it, spreads along the ground, then climbs."""
        frames = [self._night(i)[0] for i in range(6)]  # calm, the beacon flickers
        frames += [self._night(i + 6, (i + 1) / 6)[0] for i in range(6)]  # the beacon flares
        for i in range(8):  # fire runs down the tower
            f, d = self._night(i + 12, 1.0)
            y = round(TOWER_TOP + (GROUND_Y - TOWER_TOP) * (i + 1) / 8)
            d.line([(TOWER_X, TOWER_TOP), (TOWER_X, y)], fill=GOLD)
            d.line([(TOWER_X + 1, TOWER_TOP), (TOWER_X + 1, y)], fill=ORANGE)
            d.ellipse([TOWER_X - 2, y - 1, TOWER_X + 3, y + 1], fill=HOT)
            frames.append(f)
        for i in range(7):  # spreads along the ground
            f, d = self._night(i + 20, 1.0)
            half = 4 + 30 * (i + 1) / 7
            fire(d, 22.5, i, x0=max(0, round(TOWER_X - half)), x1=min(W, round(TOWER_X + half)), amp=0.5, floor=GROUND_Y + 1)
            d.line([(TOWER_X, TOWER_TOP), (TOWER_X, GROUND_Y)], fill=GOLD)
            frames.append(f)
        for i in range(12):  # climbs, covering everything
            f, d = self._night(i + 27, 1.0)
            fire(d, 22.5 - (H + 4) * ((i + 1) / 12) ** 1.1, i, amp=1.1)
            frames.append(f)
        return frames + [kit.canvas(HOT)] * 2

    def quick_intro(self):
        """Flames ignite on the left and spread right, fast at first then slower. Every lit column
        grows taller each frame, so the left is tallest and the right lowest, until all is fire."""
        spread, grow, count = 4, 6, 8
        lit = [round(spread * math.log(1 + 6 * x / W) / math.log(7)) for x in range(W)]
        frames = []
        for i in range(count):
            f = kit.canvas()
            d = ImageDraw.Draw(f)
            for x in range(W):
                if i < lit[x]:
                    continue
                height = (i - lit[x] + 1) * grow + round(2 * math.sin(x * 1.3 + i * 1.9) + 1.5 * abs(math.sin(x * 2.3 + i)))
                top = H - min(H, height)
                for y in range(top, H):
                    d.point((x, y), fill=ramp(y - top))
            frames.append(f)
        return frames + [kit.canvas(HOT)]

    def uncover(self, card, progress):
        d = ImageDraw.Draw(card)
        fire(d, -2 + (H + 12) * progress**1.5, progress * 6)

    # --- Card styling ----------------------------------------------------------------------------

    def background(self, img, tick):
        """Embers drifting up behind the letters."""
        d = ImageDraw.Draw(img)
        for x, y, speed in self.embers:
            yy = (y - tick * speed) % H
            d.point(((x + (tick // 3) % 2) % W, yy), fill=(190, 70, 30) if yy > 6 else (110, 40, 30))

    def foreground(self, img, tick):
        """A flickering flame strip along the bottom edge."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 3 + round(1.2 * math.sin(x * 0.8 + tick * 0.9) + 0.8 * math.sin(x * 1.9 - tick * 1.3))
            for y in range(top, H):
                d.point((x, y), fill=ramp(y - top + 1))

    # --- Scene -----------------------------------------------------------------------------------

    def _night(self, tick, flare=0.0):
        """The skyline with the tower's beacon; flare runs 0..1. Returns the image and its drawer."""
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        for i, (x, y) in enumerate(STARS):
            d.point((x, y), fill=(95, 95, 125) if (tick + i) % 7 else (220, 220, 255))
        d.rectangle([0, GROUND_Y, W - 1, H - 1], fill=GROUND)
        d.line([(0, GROUND_Y), (W - 1, GROUND_Y)], fill=(70, 60, 90))
        for x0, x1, y in BLOCKS:
            d.rectangle([x0, y, x1, GROUND_Y], fill=NIGHT)
            d.line([(x0, y), (x1, y)], fill=NIGHT_EDGE)
        d.polygon(ROOF + [(ROOF[-1][0], GROUND_Y), (ROOF[0][0], GROUND_Y)], fill=(48, 42, 68))
        d.line(ROOF, fill=ROOF_EDGE)
        d.line([(TOWER_X, TOWER_TOP), (TOWER_X, GROUND_Y)], fill=TOWER)
        d.line([(TOWER_X + 1, TOWER_TOP), (TOWER_X + 1, GROUND_Y)], fill=NIGHT)
        d.rectangle([TOWER_X - 3, TOWER_TOP - 2, TOWER_X + 4, TOWER_TOP], fill=TOWER)  # the pod
        d.line([(TOWER_X - 3, TOWER_TOP - 2), (TOWER_X + 4, TOWER_TOP - 2)], fill=ROOF_EDGE)
        h = 2 + round(flare * 5 + tick % 2)  # the beacon flame on top
        for k in range(h):
            d.point((TOWER_X, TOWER_TOP - 3 - k), fill=ramp(k * 2))
            if k < h - 1:
                d.point((TOWER_X + 1, TOWER_TOP - 3 - k), fill=ramp(k * 2))
        return img, d
