"""The Panthers' win: a black panther stalks forward out of the night and leaps at the screen, then the trophy lift (C1-120)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/panthers"][0]
CAROLINA, WHITE, BLACK = MAIN, (255, 255, 255), (0, 0, 0)
FUR, SHEEN, RIM, EYE, PINK = (24, 22, 36), (52, 52, 78), (45, 105, 170), (190, 240, 60), (170, 70, 90)


def night(light=1.0):
    """A misty blue night with a full moon behind him, so a black cat reads against it."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(light * (a + (b - a) * y / 31)) for a, b in zip((2, 8, 26), (20, 80, 130))))
    d.ellipse([18, -4, 46, 24], fill=tuple(round(light * v) for v in (95, 140, 180)))
    for x, h in ((0, 20), (6, 13), (52, 15), (59, 22)):                            # pines
        d.polygon([(x - 6, 28), (x + 2, 28 - h), (x + 10, 28)], fill=(2, 6, 14))
    d.rectangle([0, 27, W - 1, H - 1], fill=tuple(round(light * v) for v in (10, 30, 48)))
    return img

def stamp(img, layer, rim=RIM):
    """Paste a transparent layer onto img."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste(rim, (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def head(d, at, oval, wide, mouth=0.0):
    """A big cat's face, front on: small round ears set wide, small slanted eyes, a long broad muzzle, heavy jaw."""
    for side in (-1, 1):
        oval(side * 7, -6.5, 2.8, 2.8, fill=FUR)
        oval(side * 7, -6.3, 1.2, 1.3, fill=SHEEN)
    d.polygon(at([(-6, -6), (-2.5, -7.5), (2.5, -7.5), (6, -6), (9, -1), (10, 3), (6, 7), (-6, 7), (-10, 3), (-9, -1)]), fill=FUR)
    drop = 6 * mouth
    for side in (-1, 1):
        d.line(at([(side * 7, -4), (side * 1.8, -1.8)]), fill=SHEEN, width=wide(1.4))              # heavy brow
        d.polygon(at([(side * 2.2, -1), (side * 6.4, -3), (side * 5.4, 0), (side * 2.8, 0.4)]), fill=EYE)
        d.line(at([(side * 4, -1.6), (side * 4, -0.4)]), fill=BLACK)
    d.polygon(at([(-1.6, -3), (1.6, -3), (2.6, 2), (-2.6, 2)]), fill=SHEEN)                        # long nose bridge
    for side in (-1, 1):
        oval(side * 2.6, 3.8, 3, 2.3, fill=SHEEN)
    d.polygon(at([(-2.6, 1.2), (2.6, 1.2), (0, 3.6)]), fill=PINK)
    if mouth > 0:
        d.polygon(at([(-5, 5), (5, 5), (3.6, 6.5 + drop), (-3.6, 6.5 + drop)]), fill=(150, 10, 30))
        oval(0, 5.5 + drop, 2.2, 1.2, fill=PINK)
        for side in (-1, 1):
            d.polygon(at([(side * 4.4, 5), (side * 2.4, 5), (side * 3.3, 6 + 3 * mouth)]), fill=WHITE)
            d.polygon(at([(side * 3.4, 6.5 + drop), (side * 1.8, 6.5 + drop), (side * 2.5, 4.8 + drop)]), fill=WHITE)
        oval(0, 8 + drop, 4.4, 1.8, fill=FUR)
    else:
        oval(0, 6.6, 3.6, 1.6, fill=FUR)

def whiskers(img, at):
    """The panther's whiskers around `at`."""
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        for k in (0, 1.8):
            d.line(at([(side * 5.5, 3.5 + k * 0.6), (side * 12, 2.5 + k * 1.8)]), fill=(120, 140, 175))

def panther(img, s=1.0, cx=32, cy=13, step=None, crouch=0.0, leap=0.0, mouth=0.0):
    """Our own panther, facing us; (cx, cy) is the middle of its face, its paws 16*s below when standing."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, **kw: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], **kw)
    wide = lambda v: max(1, round(v * s))
    up = lambda side: 0 if step is None else max(0.0, math.sin(step) * side) * 4
    d.line(at([(7, 6), (15, 9), (20, 5), (22, -2)]), fill=FUR, width=wide(3.5), joint="curve")      # tail
    oval(22, -2, 2, 2, fill=FUR)
    if leap < 0.5:
        for side in (-1, 1):                                                         # hind legs, haunches high
            d.line(at([(side * 7, 2), (side * (12 + 2 * crouch), 7), (side * 10.5, 15 - up(-side) * 0.5)]), fill=FUR, width=wide(4), joint="curve")
            oval(side * 10.5, 15 - up(-side) * 0.5, 2.6, 1.7, fill=FUR)
        oval(0, 4 - crouch, 8.5, 6.5, fill=FUR)                                        # shoulders
        for side in (-1, 1):                                                         # forelegs
            foot = 15 - up(side)
            d.polygon(at([(side * 3, 5), (side * 9, 4 + crouch * 3), (side * (7 + 2 * crouch), foot), (side * (3 + crouch), foot)]), fill=FUR, outline=SHEEN)
            oval(side * (5.2 + 2 * crouch), foot + 0.5, 3.4, 1.9, fill=SHEEN)
    else:
        oval(0, 3, 10, 9, fill=FUR)
        for side in (-1, 1):                                                         # hind legs trailing
            d.line(at([(side * 6, 6), (side * 11, 13), (side * 9, 18)]), fill=FUR, width=wide(3.5), joint="curve")
        for side in (-1, 1):                                                         # forepaws flung at us, claws out
            d.line(at([(side * 7, 0), (side * 13, 1), (side * 16, 7)]), fill=FUR, width=wide(5), joint="curve")
            oval(side * 16, 8, 4.6, 4, fill=SHEEN)
            for k in (-2.6, 0, 2.6):
                oval(side * 16 + k, 6.3 + abs(k) * 0.3, 1, 1, fill=FUR)
                d.polygon(at([(side * 16 + k - 0.8, 11), (side * 16 + k + 0.8, 11), (side * 16 + k * 1.2, 14.5)]), fill=WHITE)
    cx0, cy0 = cx, cy
    stamp(img, layer)
    cy += crouch * 4 * s - 1.5 * s
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    head(d, at, oval, wide, mouth)
    stamp(img, layer)
    if s > 0.9:
        whiskers(img, at)


def scene(team, lift):
    """The whole Panthers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(9):                                             # two eyes open in the dark
        img = night(0.25 + 0.75 * max(0, i - 3) / 5); d = ImageDraw.Draw(img)
        if i < 4 or i >= 5:                                        # one blink
            h = 0 if i == 0 else 1
            for side in (-1, 1):
                d.rectangle([32 + side * 3 - 1, 13 - h, 32 + side * 3 + 1, 13], fill=EYE)
        if i >= 6:
            panther(img, 0.55, cy=18)
        frames.append(img)
    for i in range(14):                                            # stalks out of the night, one paw at a time
        s = 0.55 + 0.45 * (i + 1) / 14
        img = night(); panther(img, s, cx=32 + math.sin(i * 0.8) * 1.5, cy=28 - 16 * s, step=i * 0.8, crouch=0.15); frames.append(img)
    for i, c in enumerate((0.4, 0.7, 1, 1, 1, 1, 1)):               # sinks, and the hindquarters wind up
        img = night(); panther(img, 1.04, cx=32 + (0 if i < 3 else (-1) ** i), cy=11, crouch=c, mouth=0.4 if i > 3 else 0); frames.append(img)
    for i, (s, cy) in enumerate(((1.15, 9), (1.4, 8), (1.75, 9), (2.3, 11))):   # LEAP
        img = night(); panther(img, s, cy=cy, leap=1, mouth=1); frames.append(img)

    def maw(k):
        """Right on top of us: nothing but black fur, eyes and fangs."""
        img = kit.canvas(FUR)
        layer = kit.canvas(); d = ImageDraw.Draw(layer)
        s = 3.4 + k * 0.25
        cx, cy = 32, 8 - k
        at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
        oval = lambda x, y, rx, ry, **kw: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], **kw)
        head(d, at, oval, lambda v: max(1, round(v * s)), mouth=0.7)
        stamp(img, layer)
        whiskers(img, at)
        return img
    for i in range(5):
        frames.append(maw(i))
    passing = maw(5)

    lift = shared
    for i, top in enumerate((2, 6, 11, 17, 23, 30, 38)):           # he sails over us, and his belly and tail clear the trophy
        img = lift[i].copy()
        img.paste(passing, (0, -top - 2))
        d = ImageDraw.Draw(img)
        edge = 30 - top
        d.line([(0, edge), (W - 1, edge)], fill=RIM)
        d.rectangle([0, edge + 1, W - 1, H - 1], fill=None)
        img.paste(lift[i].crop((0, max(0, edge + 1), W, H)), (0, max(0, edge + 1)))
        frames.append(img)
    frames += lift[7:]
    return frames
