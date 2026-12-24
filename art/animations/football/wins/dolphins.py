"""The Dolphins' win: a dolphin leaps from the surf, flips across a sunset and splashes the panel, then the trophy lift (C1-96)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/dolphins"]
AQUA, ORANGE, WHITE = MAIN, ACCENT, (255, 255, 255)
BACK, BELLY, SHADE, FOAM = (80, 185, 215), (215, 240, 245), (30, 110, 150), (190, 245, 245)
SEA = 22

def sky(tick):
    """The sky behind the action."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(SEA):
        t = y / (SEA - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((24, 8, 52), (200, 60, 4))))
    d.ellipse([22, 12, 42, 32], fill=(255, 150, 0))
    for y in (16, 19):                                  # bands across the setting sun
        d.line([(22, y), (42, y)], fill=(225, 75, 0))
    return img

def sea(img, tick):
    """Draw the surf over the bottom of img, rolling as `tick` counts up."""
    d = ImageDraw.Draw(img)
    for x in range(W):
        top = SEA + round(math.sin(x * 0.35 + tick * 0.55) * 1.3)
        d.line([(x, top), (x, H - 1)], fill=(0, 92, 112))
        d.point((x, top), fill=FOAM)
    for row, speed, color in ((25, 2, AQUA), (29, 3, (0, 170, 175))):
        for x in range(-12, W + 12, 12):
            x += (tick * speed) % 12
            d.arc([x, row, x + 7, row + 4], 200, 340, fill=color)
    for y in (24, 27, 30):                              # the sun on the water
        half = 9 - (y - 24)
        d.line([(32 - half + tick % 3, y), (32 + half - (tick + y) % 4, y)], fill=ORANGE)

def dolphin(d, cx, cy, angle, s=1.0):
    """Our own dolphin, nose along `angle` (radians, 0 is to the right), about 28 px long at s=1."""
    c, sn = math.cos(angle), math.sin(angle)
    flip = 1 if c >= 0 else -1                          # the belly stays on the lower side mid-jump
    at = lambda pts: [(cx + s * (x * c - y * sn), cy + s * (x * sn + y * c)) for x, y in pts]
    d.polygon(at([(14, 1), (10, -1), (8, -4), (3, -5), (-3, -4), (-9, -2), (-12, -1), (-12, 1), (-7, 3), (0, 5), (7, 4), (11, 2)]), fill=BACK)
    d.polygon(at([(13, 2), (8, 2), (2, 2), (-5, 2), (-9, 1), (-6, 3), (0, 5), (7, 4)]), fill=BELLY)
    d.polygon(at([(1, -5), (-5, -10), (-4, -4)]), fill=BACK)                 # dorsal fin
    d.polygon(at([(-11, -1), (-16, -6), (-14, 0), (-16, 6), (-11, 1)]), fill=BACK)  # flukes
    d.polygon(at([(3, 3), (-2, 9), (7, 4)]), fill=SHADE)                     # flipper
    d.line(at([(9, 1), (14, 1)]), fill=SHADE)                                # smile
    ex, ey = at([(7, -1)])[0]
    d.point((ex, ey), fill=(0, 0, 0))

def drops(d, x, y, t, n, seed, spread=22, up=30):
    """n drops of spray thrown from (x, y), at time t of their fall."""
    rng = random.Random(seed)
    for k in range(n):
        vx, vy = rng.uniform(-spread, spread), rng.uniform(-up, -6)
        px, py = x + vx * t, y + vy * t + 30 * t * t
        r = k % 3
        d.ellipse([px, py, px + (r == 0), py + (r < 2)], fill=(FOAM, WHITE, AQUA)[r])


def scene(team, lift):
    """The whole Dolphins win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(5):                                      # a fin cuts the surf
        img = sky(i); d = ImageDraw.Draw(img)
        x = -2 + i * 3
        d.polygon([(x, SEA), (x + 4, SEA - 6 + (i == 4) * -2), (x + 7, SEA)], fill=BACK)
        sea(img, i); frames.append(img)
    N = 22
    for i in range(N):                                      # the leap, with one full flip
        t = i / (N - 1)
        img = sky(5 + i); d = ImageDraw.Draw(img)
        cx = 9 + 38 * t
        cy = 26 - 66 * t * (1 - t)
        angle = math.radians(-65 + t * 490)                 # one turn, ending nose down
        dolphin(d, cx, cy, angle)
        sea(img, 5 + i); d = ImageDraw.Draw(img)
        drops(d, 11, SEA, t * 1.6, 22, 1, 12, 34)
        frames.append(img)
    last = 5 + N
    for i in range(12):                                     # the splash swallows the panel
        t = (i + 1) / 12
        img = sky(last + i); sea(img, last + i); d = ImageDraw.Draw(img)
        for k, x in enumerate(range(30, 66, 5)):
            h = 34 * math.sin(min(1, t * 1.3) * math.pi / 2) * (1 - abs(x - 47) / 30)
            d.ellipse([x - 4, SEA - h, x + 4, SEA + 6], fill=(FOAM, AQUA)[k % 2])
        drops(d, 47, SEA, t, 90, 2, 55, 62)
        r = max(0, t - 0.35) / 0.65 * 56                    # water hits the glass
        if r:
            d.ellipse([47 - r, 18 - r, 47 + r, 18 + r], fill=AQUA)
            rng = random.Random(9)
            for _ in range(40):
                a, q = rng.uniform(0, math.tau), r * rng.uniform(0.5, 1.15)
                x, y = 47 + math.cos(a) * q, 18 + math.sin(a) * q
                d.ellipse([x - 2, y - 2, x + 1, y + 1], fill=FOAM)
        frames.append(img)
    wet = frames[-1]

    lift = shared
    for i in range(8):                                      # it runs down the glass onto the trophy lift
        img = lift[i].copy(); px, src = img.load(), wet.load()
        d = ImageDraw.Draw(img)
        for x in range(W):
            edge = (i + 1) * 5 - 4 + round(math.sin(x * 0.45) * 3 + math.sin(x * 1.3) * 2)
            for y in range(max(0, edge), H):
                px[x, y] = src[x, max(0, y - (i + 1) * 3)]
            if 0 <= edge < H:
                d.point((x, edge), fill=FOAM)
        frames.append(img)
    frames += lift[8:]
    return frames
