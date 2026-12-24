"""The Ravens' win: a flock of ravens swirls into a storm, scatters, and leaves feathers drifting over the trophy, then the trophy lift (C1-99)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/ravens"]
PURPLE, GOLD, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
INK, SHEEN, POST = (12, 8, 22), (150, 115, 250), (255, 200, 30)
BAR = 21

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(28):
        t = y / 27
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((60, 30, 140), (180, 135, 240))))
    d.ellipse([3, 2, 17, 16], fill=(235, 225, 190))
    d.ellipse([6, 5, 9, 8], fill=(205, 195, 165)); d.ellipse([11, 10, 13, 12], fill=(205, 195, 165))
    d.rectangle([0, 28, W - 1, H - 1], fill=(0, 74, 26))
    d.line([(0, 28), (W - 1, 28)], fill=(120, 150, 120))
    d.line([(16, BAR), (48, BAR)], fill=POST, width=2)
    for x in (16, 48):
        d.line([(x, 6), (x, BAR)], fill=POST)
    d.line([(32, BAR), (32, 31)], fill=POST, width=2)
    return img

def bird(d, x, y, s, face, flap, edge=None):
    """Our own raven in flight: ragged wings, wedge tail, heavy beak, gold eye. s=1 is about 14 px across."""
    lift = math.sin(flap) * 5 * s
    for side, shade in ((-1, SHEEN), (1, SHEEN)):
        d.polygon([(x + side * 1 * s, y - 1 * s), (x + side * 4 * s, y - lift * 0.7 - 2 * s), (x + side * 8 * s, y - lift),
                   (x + side * 6.5 * s, y - lift * 0.6 + 2 * s), (x + side * 5 * s, y - lift * 0.5 + 0.5 * s),
                   (x + side * 3.5 * s, y - lift * 0.3 + 2.5 * s), (x + side * 1 * s, y + 2 * s)], fill=INK, outline=edge)
    d.polygon([(x - face * 2 * s, y), (x - face * 6 * s, y + 3 * s), (x - face * 3 * s, y + 3 * s)], fill=INK)
    d.ellipse([x - 2.5 * s, y - 1.5 * s, x + 2.5 * s, y + 2.5 * s], fill=INK)
    hx, hy = x + face * 2.5 * s, y - 1.5 * s
    d.ellipse([hx - 1.8 * s, hy - 1.8 * s, hx + 1.8 * s, hy + 1.8 * s], fill=INK)
    d.polygon([(hx + face * 1 * s, hy - 0.8 * s), (hx + face * 4 * s, hy + 0.5 * s), (hx + face * 1 * s, hy + 1 * s)], fill=(165, 165, 190))
    d.point((hx + face * 0.5 * s, hy - 0.5 * s), fill=GOLD)

def feather(d, x, y, a, color):
    """A feather at (x, y) tilted by a."""
    dx, dy = math.cos(a) * 2.5, math.sin(a) * 2.5
    d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=color, width=2)
    d.point((x + dx * 1.6, y + dy * 1.6), fill=(225, 215, 255))

rng = random.Random(8)
FLOCK = [(rng.uniform(0, math.tau), rng.uniform(9, 30), rng.uniform(0.8, 1.35), rng.randrange(8), rng.random()) for _ in range(20)]

def storm(img, i, count, pull, spin, grow=1.0):
    """The flock circling the middle; `pull` 0 is still off the panel, 1 is in the swirl."""
    d = ImageDraw.Draw(img)
    for a, r, s, phase, late in sorted(FLOCK[:count], key=lambda b: b[2]):
        q = max(0.0, min(1.0, pull * 1.5 - late * 0.5))
        rr = r + 55 * (1 - q) ** 1.5
        ang = a + spin * (1.6 - r / 34)
        x, y = 32 + rr * math.cos(ang) * 1.25, 15 + rr * math.sin(ang) * 0.6
        bird(d, x, y, s * grow, 1 if -math.sin(ang) > 0 else -1, i * 1.3 + phase)


def scene(team, lift):
    """The whole Ravens win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(6):                                        # one scout crosses the moon
        img = backdrop(i); bird(ImageDraw.Draw(img), -6 + i * 9, 12 - i, 1.1, 1, i * 1.3); frames.append(img)
    for i in range(24):                                       # they pour in, wheel around the moon-lit sky, then close over us
        t = (i + 1) / 24
        img = backdrop(6 + i)
        close = max(0, t - 0.7) / 0.3
        storm(img, i, int(5 + 15 * min(1, t * 1.6)), min(1, t * 1.3), i * 0.24, 1 + 1.3 * close ** 1.5)
        if close > 0.4:
            img = Image.blend(img, Image.new("RGB", (W, H), INK), (close - 0.4) / 0.6)
        frames.append(img)
    dark = frames[-1]

    lift = shared
    frng = random.Random(12)
    FEATHERS = [(frng.randrange(W), frng.randrange(-24, 26), frng.uniform(0.7, 1.7), frng.uniform(0, math.tau)) for _ in range(30)]

    def falling(img, i):
        """Draw the drifting feathers as they are at frame i."""
        d = ImageDraw.Draw(img)
        for n, (x, y, v, ph) in enumerate(FEATHERS):
            fy = y + v * i * 1.2
            if fy < H + 3:
                a = math.sin(i * 0.35 + ph) * 0.9
                feather(d, x + math.sin(i * 0.3 + ph) * 3, fy, a, (SHEEN, PURPLE)[n % 2])

    for i in range(12):                                       # they burst outward, opening onto the trophy
        t = (i + 1) / 12
        img = lift[i].copy()
        mask = Image.new("L", (W, H), 255)
        r = 46 * t ** 1.3
        ImageDraw.Draw(mask).ellipse([32 - r * 1.3, 15 - r * 0.8, 32 + r * 1.3, 15 + r * 0.8], fill=0)
        img.paste(dark, (0, 0), mask)
        d = ImageDraw.Draw(img)
        for a, rad, s, phase, late in FLOCK:
            rr = rad + (20 + 60 * late + rad) * t ** 1.2
            ang = a + 24 * 0.26 + t * 0.7
            x, y = 32 + rr * math.cos(ang) * 1.25, 15 + rr * math.sin(ang) * 0.6
            bird(d, x, y, s * 1.3, 1 if math.cos(ang) > 0 else -1, i * 1.6 + phase, edge=SHEEN)
        falling(img, i)
        frames.append(img)
    for n, f in enumerate(lift[12:38]):                       # feathers keep drifting over the lift
        img = f.copy(); falling(img, 12 + n); frames.append(img)
    frames += lift[38:]
    return frames
