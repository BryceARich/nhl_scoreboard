"""The Texans' win: a dark bull paws the ground, snorts, charges and tosses the screen on its horns, then the trophy lift (C1-103)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/texans"]
BLUE, RED, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
HIDE, DARK, SHINE, HORN, TIP, MUZZLE, DUST = (18, 30, 72), (6, 10, 30), (40, 80, 180), (245, 235, 205), (150, 120, 90), (130, 125, 145), (190, 140, 95)

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(22):
        t = y / 21
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((110, 10, 30), (245, 110, 50))))
    d.ellipse([46, 13, 60, 27], fill=(255, 185, 60))
    d.rectangle([0, 22, W - 1, H - 1], fill=(120, 66, 30))
    d.line([(0, 22), (W - 1, 22)], fill=(170, 105, 55))
    for x, h in ((5, 9), (60, 6)):                        # cactus
        d.line([(x, 22), (x, 22 - h)], fill=(20, 90, 50), width=2)
        d.line([(x - 3, 19 - h // 2), (x - 3, 21 - h // 2), (x, 21 - h // 2)], fill=(20, 90, 50))
    rng = random.Random(4)
    for _ in range(18):
        d.point((rng.randrange(W), rng.randrange(24, H)), fill=(160, 100, 55))
    return img

def steer(d, cx, cy, s, dip=0.0, paw=0.0, snort=0):
    """Our own dark bull, front on, the middle of its face at (cx, cy); s=1 has horns 30 px across.
    dip lowers the head, paw 0..1 scrapes the right forefoot, snort 0..3 blows from the nostrils."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, fill: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)
    oval(0, 2, 15, 10, DARK)                                                                # a great hump of shoulders
    d.arc([cx - 15 * s, cy - 8 * s, cx + 15 * s, cy + 12 * s], 185, 355, fill=SHINE)
    for side in (-1, 1):                                                                    # two straight front legs
        lift = paw * 4 if side > 0 else 0
        d.polygon(at([(side * 5, 7), (side * 11, 7), (side * 10, 16 - lift), (side * 6, 16 - lift)]), fill=HIDE, outline=SHINE)
        d.polygon(at([(side * 5.5, 15 - lift), (side * 10.5, 15 - lift), (side * 11, 17 - lift), (side * 5, 17 - lift)]), fill=(110, 90, 80))
    y = dip
    for side in (-1, 1):                                                                    # short thick horns, curving up
        d.polygon(at([(side * 6, -8 + y), (side * 11, -8.5 + y), (side * 13.5, -11 + y), (side * 13.5, -15 + y),
                      (side * 15.5, -10 + y), (side * 12.5, -5 + y), (side * 6, -4.5 + y)]), fill=HORN)
        d.line(at([(side * 13.5, -15 + y), (side * 14.5, -12 + y)]), fill=TIP)
        d.polygon(at([(side * 6, -4 + y), (side * 13, -1.5 + y), (side * 7, 1 + y)]), fill=HIDE, outline=SHINE)   # ears
    d.polygon(at([(-7.5, -9 + y), (7.5, -9 + y), (8, -2 + y), (5, 8 + y), (-5, 8 + y), (-8, -2 + y)]), fill=HIDE, outline=SHINE)
    for k in (-2, 0, 2):                                                                    # a tuft on the brow
        d.line(at([(k, -9 + y), (k * 1.3, -6.5 + y)]), fill=SHINE)
    for side in (-1, 1):
        d.line(at([(side * 6.5, -5 + y), (side * 2, -2.5 + y)]), fill=SHINE, width=max(1, round(1.4 * s)))        # heavy brow
        oval(side * 4.2, -1.8 + y, 1.2, 1, (255, 40, 40))
    oval(0, 7 + y, 6, 3.8, MUZZLE)
    for side in (-1, 1):
        oval(side * 2.6, 6.5 + y, 1.2, 1.2, BLACK)
        for k in range(snort):
            oval(side * (7 + k * 4), 8 + y + k * 1.5, 1.4 + k * 0.8, 1.2 + k * 0.6, (225, 225, 235))
    d.arc([cx - 2.5 * s, cy + (7 + y) * s, cx + 2.5 * s, cy + (12 + y) * s], 0, 180, fill=(255, 200, 40))         # nose ring

def dust(d, x, y, n, spread, seed):
    """n specks of dust spread around (x, y)."""
    rng = random.Random(seed)
    for _ in range(n):
        px, py, r = x + rng.uniform(-spread, spread), y - rng.uniform(0, spread * 0.6), rng.uniform(0.5, 2.2)
        d.ellipse([px - r, py - r, px + r, py + r], fill=DUST)


def scene(team, lift):
    """The whole Texans win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(14):                                      # paws the ground, twice
        img = backdrop(i); d = ImageDraw.Draw(img)
        paw = max(0, math.sin(i * math.pi / 3.5))
        steer(d, 32, 14, 0.85, dip=1 if i % 7 > 3 else 0, paw=paw)
        if i % 7 in (4, 5, 6):
            dust(d, 40, 30, 14, 6 + i % 7, i)
        frames.append(img)
    for i in range(7):                                       # head down, snort
        img = backdrop(14 + i); d = ImageDraw.Draw(img)
        steer(d, 32 + (i % 2 if i > 3 else 0), 14, 0.85, dip=min(3, i + 1), snort=(0, 1, 2, 3, 3, 2, 1)[i])
        frames.append(img)
    for i in range(11):                                      # the charge
        t = (i + 1) / 11
        img = backdrop(21 + i); d = ImageDraw.Draw(img)
        s = 0.85 + 1.35 * t ** 1.8
        dust(d, 32, 31, int(20 + 40 * t), 30, i)
        steer(d, 32, 14 - 1 * t + (i % 2), s, dip=3, paw=(i % 2) * 0.6)
        dust(d, 8, 32, int(14 * t), 9, i + 40); dust(d, 56, 32, int(14 * t), 9, i + 80)
        frames.append(img)
    close = frames[-1]

    lift = shared
    for i in range(11):                                      # a toss of the horns throws the panel up and away
        img = lift[i].copy()
        t = (i + 1) / 11
        rise = round(-3 if i == 0 else 40 * t ** 1.5)
        moved = close.rotate(-12 * t, resample=Image.NEAREST, center=(10, 32))
        img.paste(moved.crop((0, 0, W, H)), (0, -rise))
        d = ImageDraw.Draw(img)
        edge = H - rise
        if 0 < edge < H:
            d.line([(0, edge), (W - 1, edge)], fill=HORN)
            dust(d, 32, min(H, edge + 8), 24, 30, i + 7)
        frames.append(img)
    frames += lift[11:]
    return frames
