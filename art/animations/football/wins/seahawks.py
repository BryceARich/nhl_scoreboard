"""The Seahawks' win: a seahawk skims over dark water and snatches the next card away, then the trophy lift (C1-126)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

ACCENT = tables.football_teams()["nfl/seahawks"][1]
NAVY, GREEN, GREY, WHITE, BLACK = (20, 55, 120), ACCENT, (165, 172, 180), (255, 255, 255), (0, 0, 0)
BACK, DARK, YELLOW = (40, 80, 155), (16, 34, 80), (255, 200, 30)


def sound(tick):
    """Night over dark water, the city and its needle on the far shore."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(22):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 21) for a, b in zip((2, 6, 22), (30, 75, 110))))
    for k, x in enumerate(range(26, 62, 5)):
        top = (17, 14, 18, 12, 16, 19, 15, 18)[k]
        d.rectangle([x, top, x + 3, 21], fill=(8, 16, 34))
        d.point((x + 1, top + 2), fill=(190, 160, 80))
    d.line([(12, 21), (12, 6)], fill=(70, 90, 120))                              # the needle
    d.line([(9, 21), (12, 12), (15, 21)], fill=(70, 90, 120))
    d.ellipse([7, 6, 17, 9], fill=(70, 90, 120))
    d.line([(12, 2), (12, 6)], fill=(120, 140, 170))
    d.rectangle([0, 22, W - 1, H - 1], fill=(3, 18, 36))
    for k in range(22):
        x, y = (k * 13 - tick * (1 + k % 3)) % (W + 8) - 4, 23 + k % 9
        d.line([(x, y), (x + 3, y)], fill=(30, 80, 115))
    return img

def hawk(img, x, y, flap=0.0, angle=0.0, s=1.0, reach=0.0):
    """Our own seahawk, side on, facing right, centered at (x, y). flap -1..1 beats the wings,
    angle tips the nose down, reach 0..1 swings the talons down to grab."""
    layer = Image.new("RGB", (64, 64)); d = ImageDraw.Draw(layer)
    at = lambda pts: [(32 + a, 32 + b) for a, b in pts]
    def wing(off, color, tipc, edge):
        """One of the hawk's wings."""
        f = flap
        pts = [(6, -1), (1 + off, -9 * f - 2), (-11 + off, -15 * f - 2), (-7 + off, -7 * f - 1), (-8, 1)]
        d.polygon(at(pts), fill=color, outline=edge)
        d.polygon(at([pts[1], pts[2], pts[3]]), fill=tipc)
    wing(6, DARK, DARK, DARK)
    d.polygon(at([(-7, -2), (-17, -3), (-18, 3), (-7, 3)]), fill=GREY)            # barred tail
    for k in (-15, -12):
        d.line(at([(k, -2), (k, 2)]), fill=DARK)
    d.ellipse([32 - 11, 32 - 4, 32 + 9, 32 + 4], fill=BACK)
    d.chord([32 - 9, 32 - 4, 32 + 10, 32 + 4], 0, 180, fill=WHITE)                # white belly
    d.ellipse([32 + 5, 32 - 5, 32 + 13, 32 + 2], fill=WHITE)                      # white head
    d.polygon(at([(5, 0), (12, -1), (13, 1), (10, 3), (5, 4)]), fill=WHITE)
    d.polygon(at([(5, -3), (13, -3), (13, -1), (5, -1)]), fill=NAVY)              # the dark stripe through the eye
    d.line(at([(7, -5), (11, -5)]), fill=GREEN)
    d.point((32 + 10, 32 - 2), fill=YELLOW); d.point((32 + 11, 32 - 2), fill=YELLOW)
    d.polygon(at([(12, -3), (15, -2), (16, 0), (15, 2), (14, 0), (12, 0)]), fill=GREY)     # hooked beak
    for k in (-2, 3):                                                              # legs and talons
        hip, foot = (k, 3), (k - 4 + 8 * reach, 5 + 6 * reach)
        d.line(at([hip, foot]), fill=YELLOW, width=2)
        if reach > 0.3:
            for tx in (-3, 0, 3):
                d.line(at([foot, (foot[0] + tx, foot[1] + 3)]), fill=YELLOW)
    wing(0, BACK, GREEN, (150, 190, 235))
    layer = layer.rotate(-angle, resample=Image.NEAREST, center=(32, 32))
    size = round(64 * s)
    layer = layer.resize((size, size), Image.NEAREST)
    big = kit.canvas(); big.paste(layer, (round(x - size / 2), round(y - size / 2)))
    mask = big.convert("L").point(lambda v: 255 if v else 0)
    img.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(big, (0, 0), mask)

def spray(d, x, t, n=10):
    """Sea spray thrown up at x at time t."""
    r = random.Random(t)
    for k in range(n):
        px = x - r.uniform(0, 16)
        py = 27 - r.uniform(0, 7) * (1 - (x - px) / 20)
        d.point((px, py), fill=r.choice((WHITE, (130, 200, 230))))


def scene(team, lift):
    """The whole Seahawks win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(12):                                            # glides in, coming down
        img = sound(i); hawk(img, -14 + i * 3.2, 9 + i * 0.9, flap=math.sin(i * 0.8) * 0.7 + 0.3, angle=8, s=0.9); frames.append(img)
    for i in range(6):                                             # skims, talons through the water
        img = sound(12 + i); x = 24 + i * 4
        hawk(img, x, 19, flap=0.9 - 0.25 * (i % 3), angle=-3, s=0.9, reach=0.8)
        d = ImageDraw.Draw(img); spray(d, x + 4, i, 14)
        d.line([(x - 26, 28), (x + 2, 28)], fill=(150, 210, 235))
        frames.append(img)
    for i, (x, y, s) in enumerate(((50, 15, 0.9), (58, 9, 0.95), (66, 3, 1.0))):   # climbs out of sight
        img = sound(18 + i); hawk(img, x, y, flap=(-1) ** i * 0.8, angle=-22, s=s); frames.append(img)
    for i, (x, y) in enumerate(((-10, -4), (2, 2), (13, 7), (22, 10), (28, 12))):   # swoops back down on us
        img = sound(21 + i); hawk(img, x, y, flap=(1.0, 0.6, 0.2, 0.7, 1.0)[i], angle=14 - i * 6, s=1.15, reach=min(1, i / 3)); frames.append(img)
    card = sound(26)

    lift = shared

    GRIP = 32
    def haul(under, rise, pinch):
        """The card lifted by its middle: every column goes up by `rise`, more the nearer the talons."""
        img = under.copy()
        edge = []
        for x in range(W):
            up = round(rise + max(0.0, pinch - abs(x - GRIP) * 0.45))
            if up < H:
                img.paste(card.crop((x, up, x + 1, H)), (x, 0))
                edge.append((x, H - up))
        d = ImageDraw.Draw(img)
        if rise or pinch:
            d.point(edge, fill=(190, 230, 255))
            for dx in (-14, -7, 7, 14):                                            # creases running into the grip
                d.line([(GRIP + dx, max(0, 22 - rise)), (GRIP, max(0, 17 - rise - pinch * 0.3))], fill=(70, 110, 150))
        return img

    for i, (rise, pinch, y, flap) in enumerate(((0, 0, 13, 1.0), (0, 4, 12, 0.4), (0, 8, 10, -0.6), (1, 11, 8, 0.8),      # SNATCH
                                                (4, 13, 7, -0.7), (8, 14, 6, 0.9), (13, 14, 4, -0.7), (19, 14, 2, 0.9),
                                                (25, 14, -1, -0.7), (32, 14, -6, 0.9), (40, 14, -12, -0.5))):
        img = haul(lift[i], rise, pinch)
        hawk(img, 29 + max(0, i - 2) * 2.2, y, flap=flap, angle=-4 - max(0, i - 3) * 2.5, s=1.15, reach=1)
        frames.append(img)
    frames += lift[11:]
    return frames
