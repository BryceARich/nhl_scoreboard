"""The Cardinals' win: a cardinal flashes past desert cactus and pecks the screen until it cracks, then the trophy lift (C1-123)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import W, H

RED, BRIGHT, DEEP, BLACK, WHITE = (205, 25, 45), (245, 70, 70), (135, 10, 35), (0, 0, 0), (255, 255, 255)
BEAK, BEAKDARK, CACTUS, RIB, SAND = (255, 150, 25), (200, 95, 15), (40, 130, 60), (90, 185, 90), (170, 110, 55)


def desert(tick):
    """The desert at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(28):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 27) for a, b in zip((20, 18, 70), (200, 110, 50))))
    d.ellipse([4, 16, 18, 30], fill=(255, 195, 90))
    for x, half, top in ((20, 16, 21), (44, 10, 23)):
        d.polygon([(x - half, 28), (x - half + 4, top), (x + half - 4, top), (x + half, 28)], fill=(95, 40, 55))
    d.rectangle([0, 28, W - 1, H - 1], fill=SAND)
    def arm(pts, w):
        """A cactus arm through the points pts, w wide."""
        d.line(pts, fill=CACTUS, width=w, joint="curve")
        d.ellipse([pts[-1][0] - w / 2 + 0.5, pts[-1][1] - w / 2, pts[-1][0] + w / 2 - 0.5, pts[-1][1] + w / 2], fill=CACTUS)
        d.line(pts, fill=RIB, width=1)
    arm([(49, 31), (49, 7)], 7); arm([(49, 22), (41, 22), (41, 16)], 4); arm([(49, 18), (58, 18), (58, 11)], 4)
    arm([(8, 31), (8, 22)], 3)
    return img

def stamp(img, layer):
    """Paste a transparent layer onto img."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((30, 0, 8), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def side(img, x, y, flap=None, turn=0.0):
    """Our own cardinal, side on, facing right, body at (x, y). flap -1..1 when flying, None when perched."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    at = lambda pts: [(x + a, y + b) for a, b in pts]
    d.polygon(at([(-4, 0), (-14, 3), (-13, 6), (-3, 3)]), fill=DEEP)                    # long tail
    d.ellipse([x - 7, y - 3, x + 4, y + 5], fill=RED)                                  # body
    d.ellipse([x - 1, y - 8, x + 7, y], fill=RED)                                      # head
    d.polygon(at([(0, -6), (0, -12), (5, -8)]), fill=RED)                              # crest
    d.polygon(at([(4, -5), (7, -5), (7, -1), (3, -1)]), fill=BLACK)                    # mask
    d.point((x + 4, y - 4), fill=WHITE)
    d.polygon(at([(7, -5), (11, -2), (7, -1)]), fill=BEAK)
    if flap is None:
        d.polygon(at([(-5, -1), (2, 0), (-3, 4), (-9, 4)]), fill=DEEP)                  # folded wing
        for a in (-2, 1):
            d.line(at([(a, 5), (a, 7)]), fill=BEAKDARK)
    else:
        d.polygon(at([(-4, 0), (2, 0), (-7, -4 - 8 * flap), (-10, -1 - 5 * flap)]), fill=DEEP, outline=BRIGHT)
    stamp(img, layer)

def front(img, s=1.0, cx=32, cy=15, flap=None, peck=0.0, legs=True):
    """The same bird facing us; (cx, cy) is between the eyes. flap beats both wings, peck 0..1 drives the beak at us."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    at = lambda pts: [(cx + a * s, cy + b * s) for a, b in pts]
    oval = lambda a, b, rx, ry, **kw: d.ellipse([cx + (a - rx) * s, cy + (b - ry) * s, cx + (a + rx) * s, cy + (b + ry) * s], **kw)
    wide = lambda v: max(1, round(v * s))
    d.polygon(at([(-4, 12), (4, 12), (6, 20), (-6, 20)]), fill=DEEP)                    # tail below
    for k in (-1, 1):
        if flap is None:
            d.polygon(at([(k * 6, 3), (k * 12, 9), (k * 10, 15), (k * 5, 13)]), fill=DEEP)
        else:
            d.polygon(at([(k * 6, 4), (k * 13, 2 - 9 * flap), (k * 21, 4 - 14 * flap), (k * 17, 9 - 6 * flap), (k * 7, 11)]), fill=DEEP)
            d.line(at([(k * 7, 4), (k * 13, 2 - 9 * flap), (k * 21, 4 - 14 * flap)]), fill=BRIGHT, width=wide(1))
    oval(0, 8, 8, 8, fill=RED)                                                         # breast
    if legs and flap is None:
        for k in (-1, 1):
            d.line(at([(k * 3, 15), (k * 3.5, 18)]), fill=BEAKDARK, width=wide(1.5))
            d.line(at([(k * 1.5, 18.5), (k * 6, 18.5)]), fill=BEAKDARK, width=wide(1.2))
    stamp(img, layer)
    layer = kit.canvas(); d = ImageDraw.Draw(layer)                                     # the head, its own outline
    d.polygon(at([(-4, -5), (1, -14), (3, -9), (5, -5)]), fill=RED)                     # swept crest
    d.line(at([(1, -12), (0, -6)]), fill=BRIGHT, width=wide(1))
    oval(0, 0, 7.5, 7, fill=RED)
    d.polygon(at([(-6.5, -2), (-2, -2.5), (0, -1), (2, -2.5), (6.5, -2), (4.5, 4), (0, 7), (-4.5, 4)]), fill=BLACK)   # mask
    for k in (-1, 1):
        oval(k * 3.8, -0.6, 1.4, 1.3, fill=WHITE)
        oval(k * 3.5, -0.5, 0.7, 0.8, fill=BLACK)
        d.line(at([(k * 6.2, -3.6), (k * 2, -2)]), fill=DEEP, width=wide(1.4))
    g = 1 + peck * 0.8
    d.polygon(at([(0, -0.5), (3.2 * g, 2), (0, 2.6 + 2 * g), (-3.2 * g, 2)]), fill=BEAK)          # the thick beak
    d.line(at([(-3.2 * g, 2), (3.2 * g, 2)]), fill=BEAKDARK, width=wide(0.7))
    stamp(img, layer)


def scene(team, lift):
    """The whole Cardinals win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(8):                                             # a red flash goes by
        img = desert(i)
        if i >= 1:
            d = ImageDraw.Draw(img)
            x = -16 + i * 13
            for k, c in enumerate((DEEP, RED, BRIGHT)):
                d.line([(x - 40 + k * 8, 10 + k), (x - 8, 10 + k)], fill=c)
            side(img, x, 11, flap=(-1) ** i * 0.9)
        frames.append(img)
    for i, (x, y, f) in enumerate(((66, 6, 0.8), (56, 3, -0.6), (47, 2, 0.9), (42, 9, -0.4), (41, 9, None), (41, 9, None), (41, 9, None))):   # back, onto the cactus
        img = desert(8 + i); side(img, x, y, f); frames.append(img)
    for i in range(3):                                             # he turns to look at us
        img = desert(15 + i); front(img, 0.6, 41, 6); frames.append(img)
    for i, (s, cx, cy) in enumerate(((0.7, 39, 9), (0.85, 37, 10), (1.0, 35, 11), (1.2, 33, 12), (1.35, 32, 13))):   # and flies right up to us
        img = desert(18 + i); front(img, s, cx, cy, flap=(-1) ** i); frames.append(img)

    seeds = [(32, 18)] + [(32 + math.cos(k * math.tau / 7) * 12, 18 + math.sin(k * math.tau / 7) * 9) for k in range(7)]
    rng = random.Random(9)
    seeds += [(x + rng.uniform(-4, 4), y + rng.uniform(-3, 3)) for x in (5, 20, 44, 59) for y in (3, 16, 29)]
    cell = {(x, y): min(range(len(seeds)), key=lambda n: (x - seeds[n][0]) ** 2 + (y - seeds[n][1]) ** 2) for x in range(W) for y in range(H)}
    edges = [p for p, n in cell.items() if cell.get((p[0] + 1, p[1]), n) != n or cell.get((p[0], p[1] + 1), n) != n]

    PECKS = ((0, 0), (0.4, 0), (1, 9), (0.3, 9), (0, 9), (0.4, 9), (1, 20), (0.3, 20), (0, 20), (0.4, 20), (1, 34), (1, 50), (1, 80))
    for i, (p, reach) in enumerate(PECKS):                         # TAP. TAP. CRACK.
        img = desert(23 + i); front(img, 1.35 + 0.12 * p, 32, 13 + round(p * 2), peck=p, legs=True)
        d = ImageDraw.Draw(img)
        for x, y in edges:
            if math.hypot(x - 32, y - 18) < reach:
                d.point((x, y), fill=WHITE)
        if p == 1:
            for k in range(8):
                a = k * math.tau / 8 + 0.3
                d.line([(32 + math.cos(a) * 6, 19 + math.sin(a) * 5), (32 + math.cos(a) * 11, 19 + math.sin(a) * 9)], fill=(255, 235, 150))
        shift = 1 if p == 1 else 0
        out = kit.canvas(); out.paste(img, (shift * (-1) ** i, shift)); frames.append(out)
    cracked = frames[-1]

    lift = shared
    pieces = []
    for n, (sx, sy) in enumerate(seeds):
        mask = Image.new("L", (W, H), 0)
        for pt, m in cell.items():
            if m == n:
                mask.putpixel(pt, 255)
        pieces.append((mask, math.hypot(sx - 32, sy - 18) / 14, rng.uniform(-1.5, 1.5) + (sx - 32) * 0.09))
    for i in range(12):                                            # the panel falls apart
        img = lift[i].copy()
        for mask, delay, drift in pieces:
            u = max(0.0, i + 1 - delay)
            off = (round(drift * u), round(0.55 * u * u))
            moved = Image.new("L", (W, H), 0); moved.paste(mask, off)
            picture = Image.new("RGB", (W, H)); picture.paste(cracked, off)
            img.paste(picture, (0, 0), moved)
        frames.append(img)
    frames += lift[12:]
    return frames
