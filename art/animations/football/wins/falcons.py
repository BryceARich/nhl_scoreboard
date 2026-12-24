"""The Falcons' win: a falcon folds its wings, dives at speed and leaves a streak behind, then the trophy lift (C1-119)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import W, H

RED, SILVER, WHITE, BLACK = (185, 25, 50), (175, 180, 190), (255, 255, 255), (0, 0, 0)
SLATE, DARK, CREAM, YELLOW = (95, 105, 135), (50, 55, 80), (240, 225, 195), (255, 200, 30)


def sky(tick, scroll=0):
    """Evening over the city; scroll slides the towers down out of view and back."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((4, 10, 34), (70, 90, 150))))
    for k, x in enumerate(range(-2, W, 8)):
        top = (24, 20, 26, 17, 22, 25, 19, 27, 23)[k % 9] + scroll
        d.rectangle([x, top, x + 6, H + 8], fill=(14, 10, 22))
        if k == 3:
            d.line([(x + 3, top - 5), (x + 3, top)], fill=(14, 10, 22))
        for y in range(top + 2, H, 3):
            if (k + y) % 4:
                d.point((x + 2 + (y % 2) * 2, y), fill=(170, 130, 60))
    return img

def falcon(img, x, y, flap=0.0, tuck=0.0, angle=0.0, s=1.0, cry=0.0):
    """Our own falcon, side on, centered at (x, y). flap -1..1 beats the wings, tuck 0..1 folds them,
    angle tips the nose down in degrees, cry opens the beak."""
    layer = Image.new("RGB", (64, 64)); d = ImageDraw.Draw(layer)
    at = lambda pts: [(32 + a, 32 + b) for a, b in pts]
    def wing(off, color, tipc, edge):
        """A long pointed wing from the shoulder; beating moves the tip from high above to below."""
        mix = lambda a, b: (a[0] + (b[0] - a[0]) * tuck, a[1] + (b[1] - a[1]) * tuck)
        f = flap
        spread = [(6, -1), (1 + off, -9 * f - 2), (-11 + off, -15 * f - 2), (-7 + off, -7 * f - 1), (-8, 1)]
        shut = [(5, -2), (0, -4), (-19, -2), (-9, 1), (-2, 2)]
        pts = [mix(a, b) for a, b in zip(spread, shut)]
        d.polygon(at(pts), fill=color, outline=edge)
        d.polygon(at([pts[1], pts[2], pts[3]]), fill=tipc)
    wing(6, (110, 20, 40), (110, 20, 40), (110, 20, 40))                                # far wing
    d.polygon(at([(-7, -2), (-17, -3), (-18, 3), (-7, 3)]), fill=SLATE)         # tail, barred
    d.line(at([(-15, -2), (-15, 2)]), fill=BLACK); d.line(at([(-12, -2), (-12, 3)]), fill=BLACK)
    d.ellipse([32 - 11, 32 - 4, 32 + 9, 32 + 4], fill=SLATE)                     # slim body
    d.chord([32 - 8, 32 - 4, 32 + 9, 32 + 4], 0, 180, fill=CREAM)
    for k in (-4, -1, 2):
        d.point((32 + k, 32 + 2), fill=DARK)
    d.ellipse([32 + 6, 32 - 5, 32 + 13, 32 + 2], fill=(125, 140, 185))          # round head, crown a light slate
    d.polygon(at([(5, 0), (12, -1), (13, 1), (10, 3), (5, 4)]), fill=CREAM)    # one clean throat into the chest
    d.line(at([(10, -1), (10, 1)]), fill=DARK)                                 # the falcon's cheek stripe
    d.rectangle([32 + 9, 32 - 3, 32 + 11, 32 - 1], fill=YELLOW)                 # eye ring and eye
    d.point((32 + 10, 32 - 2), fill=BLACK)
    d.polygon(at([(12, -3), (15, -2), (16, 0), (15, 2), (14, 0), (12, 0)]), fill=YELLOW)   # short hooked beak
    if cry:
        d.polygon(at([(12, 1), (15, 3), (11, 3)]), fill=YELLOW)
    if tuck < 0.5:
        d.line(at([(-4, 4), (-7, 6)]), fill=YELLOW, width=2)
    wing(0, (215, 35, 60), (130, 15, 35), (255, 120, 120))                                        # near wing
    layer = layer.rotate(-angle, resample=Image.NEAREST, center=(32, 32))
    size = round(64 * s)
    layer = layer.resize((size, size), Image.NEAREST)
    big = kit.canvas(); big.paste(layer, (round(x - size / 2), round(y - size / 2)))
    mask = big.convert("L").point(lambda v: 255 if v else 0)
    img.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(big, (0, 0), mask)

def streak(d, pts, w=1.0):
    """A hot trail along the path behind him."""
    for width, color in ((9, (110, 10, 30)), (5, RED), (1, WHITE)):
        d.line(pts, fill=color, width=max(1, round(width * w)), joint="curve")


def scene(team, lift):
    """The whole Falcons win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(14):                                            # soaring, two slow beats
        img = sky(i); beat = math.sin(i * 0.9)
        falcon(img, -14 + i * 2.5, 12 - round(beat), flap=beat * 0.75 + 0.25); frames.append(img)
    for i, (tuck, angle, x, y) in enumerate(((0.0, -12, 20, 11), (0.3, -4, 21, 10), (0.6, 12, 22, 10), (1.0, 26, 23, 11), (1.0, 29, 24, 11))):   # tips over and folds
        img = sky(14 + i); falcon(img, x, y, flap=1.0, tuck=tuck, angle=angle, cry=i == 1); frames.append(img)
    line = lambda x: -7 + (x + 8) * 0.553                          # the path of the stoop
    for i, (x, s) in enumerate(((27, 1.05), (31, 1.2), (36, 1.45), (43, 1.75), (52, 2.15), (64, 2.6), (82, 3.0))):   # straight down past us
        img = sky(19 + i, min(8, i * 2)); d = ImageDraw.Draw(img)
        tail = x - 9 * s
        streak(d, [(-8, line(-8)), (tail, line(tail))], 0.45 + i * 0.2)
        falcon(img, x, line(x), tuck=1, angle=29, s=s, cry=i > 3); frames.append(img)

    def cut(k, width=1.0):
        """The slash across the panel, up to column k."""
        img = sky(26 + k, 8); streak(ImageDraw.Draw(img), [(-8, line(-8)), (72, line(72))], width); return img
    for i, w in enumerate((1.8, 2.2, 1.8, 1.4)):                    # the slash blazes across the panel
        frames.append(cut(i, w))
    cracked = cut(3, 1.4)

    lift = shared
    upper = Image.new("L", (W, H), 0)
    for x in range(W):
        for y in range(H):
            if y < line(x):
                upper.putpixel((x, y), 255)
    lower = upper.point(lambda v: 255 - v)
    for i, off in enumerate((1, 3, 6, 11, 17, 25, 34, 46)):          # and the panel splits along it
        img = lift[i].copy()
        for mask, sign in ((upper, -1), (lower, 1)):
            o = (-sign * round(off * 0.5), sign * off)
            moved = Image.new("L", (W, H), 0); moved.paste(mask, o)
            picture = Image.new("RGB", (W, H)); picture.paste(cracked, o)
            img.paste(picture, (0, 0), moved)
        frames.append(img)
    frames += lift[8:]
    return frames
