"""The Patriots' win: a minuteman raises a musket and fires, and the smoke clears to the trophy, then the trophy lift (C1-97)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/patriots"]
BLUE, RED, WHITE, SILVER = MAIN, ACCENT, (255, 255, 255), (176, 183, 190)
SKIN, HAIR, WOOD, METAL, BLACK = (225, 165, 120), (190, 190, 200), (140, 85, 40), (200, 205, 220), (0, 0, 0)
HAT, HATEDGE = (60, 40, 30), (235, 200, 90)

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(27):
        t = y / 26
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((2, 6, 30), (30, 60, 130))))
    rng = random.Random(2)
    for n in range(16):
        if (tick + n) % 7:
            d.point((rng.randrange(W), rng.randrange(14)), fill=WHITE)
    for x in range(36, W + 6, 9):                        # a split-rail fence
        d.line([(x, 20), (x, 27)], fill=(90, 62, 40))
    for y in (21, 24):
        d.line([(34, y), (W - 1, y)], fill=(120, 84, 52))
    d.rectangle([0, 27, W - 1, H - 1], fill=(20, 70, 30))
    d.line([(0, 27), (W - 1, 27)], fill=(70, 120, 60))
    return img

def minuteman(d, lift):
    """Side on, facing right. lift 0 = musket held low across the body, 1 = at the shoulder, aimed."""
    x = 13
    for hip, foot in ((x - 1, x - 5), (x + 3, x + 7)):   # legs: breeches, white stockings, buckled shoes
        d.line([(hip, 22), ((hip + foot) // 2, 26)], fill=SILVER, width=3)
        d.line([((hip + foot) // 2, 26), (foot, 30)], fill=WHITE, width=2)
        d.line([(foot - 1, 31), (foot + 2, 31)], fill=(90, 60, 40))
    d.polygon([(x - 4, 12), (x + 4, 12), (x + 6, 23), (x + 1, 21), (x - 7, 25)], fill=BLUE)   # long coat with tails
    d.line([(x - 3, 13), (x + 3, 20)], fill=WHITE)       # cross belt
    d.line([(x + 4, 13), (x + 5, 21)], fill=RED)         # facing
    d.line([(x - 4, 20), (x + 4, 20)], fill=RED)
    d.rectangle([x - 1, 6, x + 4, 11], fill=SKIN)        # head
    d.rectangle([x - 3, 6, x - 1, 11], fill=HAIR)
    d.line([(x - 4, 11), (x - 3, 13)], fill=HAIR)
    d.point((x + 3, 8), fill=BLACK)
    d.point((x + 5, 9), fill=SKIN)
    d.polygon([(x - 6, 6), (x + 1, 1), (x + 9, 5), (x + 4, 5), (x + 1, 4), (x - 2, 6)], fill=HAT)  # tricorn
    d.line([(x - 6, 6), (x + 1, 1), (x + 9, 5)], fill=HATEDGE)
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * lift, a[1] + (b[1] - a[1]) * lift)
    butt, muzzle = mix((8, 24), (13, 13)), mix((24, 6), (44, 9))
    grip = (butt[0] + (muzzle[0] - butt[0]) * 0.3, butt[1] + (muzzle[1] - butt[1]) * 0.3)
    fore = (butt[0] + (muzzle[0] - butt[0]) * 0.6, butt[1] + (muzzle[1] - butt[1]) * 0.6)
    d.line([butt, fore], fill=WOOD, width=2)
    d.line([butt, (butt[0] + 2, butt[1] + 1)], fill=WOOD, width=3)
    d.line([fore, muzzle], fill=METAL)
    d.line([(x + 1, 14), (grip[0] - 2, grip[1] + 4), grip], fill=BLUE, width=2)
    d.line([(x + 3, 14), (fore[0] - 3, fore[1] + 4), fore], fill=BLUE, width=2)
    for hand in (grip, fore):
        d.rectangle([hand[0] - 0.5, hand[1] - 0.5, hand[0] + 1, hand[1] + 1], fill=SKIN)
    return muzzle

def smoke(d, puffs):
    """Musket smoke, one cloud for each of `puffs`."""
    for x, y, r, shade in puffs:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(shade, shade, min(255, shade + 8)))


def scene(team, lift):
    """The whole Patriots win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(8):                                       # standing ready
        img = backdrop(i); minuteman(ImageDraw.Draw(img), 0); frames.append(img)
    for i in range(9):                                       # raise and aim
        img = backdrop(8 + i); minuteman(ImageDraw.Draw(img), min(1, (i + 1) / 7)); frames.append(img)
    rng = random.Random(5)
    seeds = [(rng.random(), rng.uniform(-1, 1), rng.uniform(0.6, 1.4), rng.choice((150, 180, 210, 235))) for _ in range(60)]
    for i in range(20):                                      # fire: a flash, then smoke rolls over the panel
        img = backdrop(17 + i); d = ImageDraw.Draw(img)
        mx, my = minuteman(d, 1)
        t = (i + 1) / 20
        smoke(d, [(mx + 4 + a * 40 * t - (1 - a) * 58 * max(0, t - 0.3), my + b * 24 * t - 3 * t, 1 + s * 13 * t, c)
                  for a, b, s, c in seeds[:int(8 + 52 * t)]])
        if i < 3:
            r = (6, 9, 5)[i]
            d.polygon([(mx, my - 2), (mx + r * 2, my), (mx, my + 2)], fill=(255, 235, 120))
            for k in range(-60, 61, 30):
                d.line([(mx + 1, my), (mx + 1 + r * math.cos(math.radians(k)), my + r * math.sin(math.radians(k)))], fill=(255, 150, 0))
        frames.append(img)
    thick = frames[-1]

    lift = shared
    for i in range(10):                                      # the smoke thins and drifts off the trophy
        img = lift[i].copy(); px, src = img.load(), thick.load()
        rng = random.Random(11)
        keep = 1 - (i + 1) / 11
        for y in range(H):
            for x in range(W):
                cell = (math.sin(x * 0.31 - i * 0.5) + math.sin(y * 0.47 + x * 0.12) + 2) / 4
                if cell < keep:
                    px[x, y] = src[x, y]
        frames.append(img)
    frames += lift[10:]
    return frames
