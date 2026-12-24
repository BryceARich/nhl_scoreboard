"""The Jets' win: a jet roars straight at the screen and its contrails split the panel open, then the trophy lift (C1-98)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/jets"][0]
GREEN, WHITE, BLACK = MAIN, (255, 255, 255), (0, 0, 0)
HULL, SHADE, GLASS = (205, 215, 225), (110, 125, 140), (120, 220, 255)

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((0, 24, 30), (20, 110, 80))))
    rng = random.Random(4)
    for n in range(7):                                  # thin clouds sliding down, as we climb toward it
        x, y = rng.randrange(W), (rng.randrange(H) + tick) % H
        d.line([(x, y), (x + rng.randrange(5, 12), y)], fill=(90, 170, 140))
    return img

def jet(d, s, tick, cx=32, cy=15):
    """Our own fighter, head on; s=1 is a 60 px wingspan."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    for side in (-1, 1):
        d.polygon(at([(side * 4, 0), (side * 30, 4), (side * 30, 6), (side * 5, 6)]), fill=HULL)      # wing
        d.line(at([(side * 6, 6), (side * 28, 6)]), fill=GREEN, width=max(1, round(2 * s)))
        d.polygon(at([(side * 4, -3), (side * 11, -15), (side * 13, -15), (side * 8, -1)]), fill=GREEN)  # tail fin
        d.ellipse(at([(side * 8 - 4, 0), (side * 8 + 4, 9)]) if side > 0 else at([(-12, 0), (-4, 9)]), fill=SHADE)  # intake
        d.ellipse(at([(side * 8 - 2, 2), (side * 8 + 2, 7)]), fill=BLACK)
    d.ellipse(at([(-7, -7), (7, 9)]), fill=HULL)                                                     # nose
    d.ellipse(at([(-4, -8), (4, 0)]), fill=GLASS)                                                    # canopy
    d.line(at([(-2, -6), (-1, -7)]), fill=WHITE)
    d.polygon(at([(-4, 3), (4, 3), (0, 9)]), fill=GREEN)


def scene(team, lift):
    """The whole Jets win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    N = 24
    for i in range(N):                                       # from a dot to filling the panel
        t = i / (N - 1)
        s = 0.07 + 0.3 * t + 1.9 * max(0, t - 0.55) ** 1.6 * 2.2
        img = backdrop(i); d = ImageDraw.Draw(img)
        cy = 10 + 6 * t
        for side in (-1, 1):                                 # wingtip contrails streaming back to the horizon
            tip = (32 + side * 30 * s, cy + 5 * s)
            d.line([(32 + side * 2, 9), tip], fill=WHITE, width=1 + int(3 * t))
        jet(d, s, i, 32, cy)
        shake = (i % 2) * 2 - 1 if t > 0.7 else 0
        out = kit.canvas(); out.paste(img, (shake, 0)); frames.append(out)
    for i in range(8):                                       # it goes over us; its two trails meet into one line
        img = backdrop(N + i); d = ImageDraw.Draw(img)
        if i < 3:
            jet(d, 2.4 + i, i, 32, 24 + i * 16)
        reach = (i + 1) / 8
        thick = 2 + max(0, 4 - i)
        for side in (-1, 1):
            d.line([(32, 16), (32 + side * 34 * min(1, reach * 2), 16)], fill=WHITE, width=thick)
        for k in range(int(30 * reach)):
            rng = random.Random(k)
            d.point((rng.randrange(W), 16 + rng.randrange(-5, 6)), fill=(200, 255, 225))
        frames.append(img)
    whole = frames[-1]

    lift = shared
    for i in range(10):                                      # the panel splits open along the trail
        img = lift[i].copy(); d = ImageDraw.Draw(img)
        gap = round(17 * ((i + 1) / 10) ** 1.5)
        img.paste(whole.crop((0, 0, W, 16)), (0, -gap))
        img.paste(whole.crop((0, 16, W, H)), (0, 16 + gap))
        for y in (15 - gap, 16 + gap):
            d.line([(0, y), (W - 1, y)], fill=WHITE)
        frames.append(img)
    frames += lift[10:]
    return frames
