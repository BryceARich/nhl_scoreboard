"""The Bills' win: a buffalo charges head-on through a folding table, then the trophy lift (C1-95)."""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import W, H
from teams import sabres as sb

SNOW, WHITE = (170, 190, 225), (255, 255, 255)
TOP, EDGE, STEEL, CUP = (240, 240, 232), (150, 152, 160), (185, 190, 204), (235, 30, 30)
TURF, TURF2, CHALK = (0, 92, 30), (0, 68, 22), (170, 200, 170)
HORIZON = 17

def backdrop(team, tick):
    """The night sky in the team's color over a football field, with snow falling as `tick` counts up."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(HORIZON):
        t = y / (HORIZON - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((2, 8, 34), team.main)))
    for y in range(HORIZON, H):                        # mown stripes, wider as they come closer
        d.line([(0, y), (W - 1, y)], fill=TURF if y in (17, 20, 21, 26, 27, 28, 29) else TURF2)
    for y in (20, 26):                                 # yard lines
        d.line([(0, y), (W - 1, y)], fill=CHALK)
    for x0, x1 in ((13, -6), (51, 70)):                # sidelines running toward us
        d.line([(x0, HORIZON), (x1, H - 1)], fill=CHALK)
    d.line([(0, HORIZON - 1), (W - 1, HORIZON - 1)], fill=team.accent)
    rng = random.Random(6)
    for _ in range(22):
        d.point(((rng.randrange(W) - tick) % W, (rng.randrange(H) + tick) % H), fill=WHITE)
    return img

def buffalo(d, r, tick):
    """The charging buffalo, head half-width r, bobbing and stepping with `tick`."""
    cx, cy = 32, round(8 + r * 0.55) + (tick % 4 in (1, 2))
    # hump and legs behind the head
    d.ellipse([cx - r * 1.35, cy - r * 1.25, cx + r * 1.35, cy + r * 0.7], fill=(70, 38, 20), outline=(150, 92, 50))
    for side in (-1, 1):
        step = r * 0.25 if (tick // 2) % 2 == (side > 0) else 0
        x = cx + side * r * 0.95
        d.line([(x, cy + r * 0.3), (x, cy + r * 1.3 - step)], fill=(60, 32, 18), width=max(1, round(r * 0.3)))
    sb.buffalo_head(d, cx, cy, r, snort=(tick // 3) % 3 if r > 6 else 0)

def cup(d, x, y):
    """A red party cup with a white rim, its base at y."""
    d.polygon([(x - 2, y - 4), (x + 2, y - 4), (x + 1, y), (x - 1, y)], fill=CUP)
    d.line([(x - 2, y - 4), (x + 2, y - 4)], fill=WHITE)

def table(d, dy=0):
    """A white folding table: a thin top with a fold seam, and two bent steel leg frames with braces."""
    for x in (15, 48):                                 # leg frames
        d.line([(x - 2, 24 + dy), (x - 2, 31)], fill=STEEL)
        d.line([(x + 2, 24 + dy), (x + 2, 31)], fill=STEEL)
        d.line([(x - 2, 29), (x + 2, 29)], fill=STEEL)
    d.line([(17, 28), (23, 24 + dy)], fill=EDGE)       # folding braces
    d.line([(46, 28), (40, 24 + dy)], fill=EDGE)
    d.line([(10, 22 + dy), (53, 22 + dy)], fill=TOP)
    d.line([(10, 23 + dy), (53, 23 + dy)], fill=EDGE)
    d.line([(31, 22 + dy), (31, 23 + dy)], fill=(60, 60, 70))
    for x in (14, 21, 43, 50):
        cup(d, x, 21 + dy)

def half_table(img, side, u):
    """One half of the broken table (side -1 or 1), flung outward as u goes from 0 to 1."""
    piece = Image.new("RGBA", (26, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(piece)
    d.line([(2, 5), (23, 5)], fill=TOP); d.line([(2, 6), (23, 6)], fill=EDGE)
    x = 7 if side < 0 else 18
    for dx in (-2, 2):
        d.line([(x + dx, 7), (x + dx, 13)], fill=STEEL)
    d.line([(x - 2, 11), (x + 2, 11)], fill=STEEL)
    piece = piece.rotate(-side * 75 * u, resample=Image.NEAREST, expand=True)
    cx = 32 + side * (11 + 30 * u) - piece.width / 2
    cy = 23 - 26 * u + 16 * u * u - piece.height / 2
    img.paste(piece, (round(cx), round(cy)), piece)

def spun_cup(d, cx, cy, angle):
    """A cup centred at (cx, cy), turned by `angle`: red body, white rim, so each turn can be followed."""
    c, sn = math.cos(angle), math.sin(angle)
    at = lambda x, y: (cx + x * c - y * sn, cy + x * sn + y * c)
    d.polygon([at(-2.6, -2.8), at(2.6, -2.8), at(1.5, 2.8), at(-1.5, 2.8)], fill=CUP)
    d.line([at(-2.6, -2.8), at(2.6, -2.8)], fill=WHITE)

def flying_cups(d, t):
    """The cups float up and turn slowly, about one turn over the whole smash."""
    for x, vx, vy, turn in ((14, -9, -30, -1.0), (21, -5, -38, 0.8), (43, 6, -36, -0.8), (50, 10, -29, 1.0)):
        spun_cup(d, x + vx * t, 19 + vy * t + 24 * t * t, turn * t * math.tau)

def splinters(d, u):
    """Table splinters flying out as u goes from 0 to 1."""
    rng = random.Random(4)
    for n in range(46):
        a, speed = rng.uniform(math.pi * 0.95, math.pi * 2.05), rng.uniform(16, 46)
        x, y = 32 + math.cos(a) * speed * u, 23 + math.sin(a) * speed * u * 0.8 + 14 * u * u
        dx, dy = math.cos(a + u * 9 + n) * 2, math.sin(a + u * 9 + n) * 2
        d.line([(x, y), (x + dx, y + dy)], fill=(TOP, TOP, STEEL, EDGE)[n % 4])

def scene(team, lift):
    """The whole Bills win: the charge, the smash, and a snow burst that clears to the lift.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    frames = []
    for i in range(22):                                   # the charge
        r = 3 + 9 * (i / 21) ** 1.7
        img = backdrop(team, i); d = ImageDraw.Draw(img)
        buffalo(d, r, i)
        rng = random.Random(i)                             # snow kicked up at the hooves
        for n in range(int(r * 2.5)):
            side = rng.choice((-1, 1))
            d.point((32 + side * (r * 0.9 + rng.uniform(0, r * 1.2)), 13 + r * 1.35 - rng.uniform(0, r * 0.6)), fill=(WHITE, SNOW)[n % 2])
        table(d)
        frames.append(img)
    for i in range(18):                                   # through the table
        u = min(1.0, (i + 1) / 11)
        img = backdrop(team, 22 + i); d = ImageDraw.Draw(img)
        buffalo(d, 13 + 15 * u ** 1.5, 22 + i)
        if u < 1:
            half_table(img, -1, u); half_table(img, 1, u)
        d = ImageDraw.Draw(img)
        if u < 1:
            splinters(d, u)
        flying_cups(d, (i + 1) / 18)
        if i == 0:
            d.ellipse([22, 17, 42, 29], fill=WHITE); splinters(d, 0.18)
        ox = (-2, 2, -1, 1)[i] if i < 4 else 0
        shaken = kit.canvas(); shaken.paste(img, (ox, 0)); frames.append(shaken)
    charge_end = frames[-1]

    for i in range(6):                                    # a snow burst clears to the trophy lift
        img = charge_end.copy() if i < 3 else lift[i].copy()
        d = ImageDraw.Draw(img); rng = random.Random(8)
        reach = (14, 30, 46, 34, 20, 8)[i]
        for n in range(70):
            x, y = rng.randrange(W), rng.randrange(H)
            if math.hypot(x - 32, (y - 20) * 1.6) < reach:
                sb.puff(d, x, y, 1 + n % 4)
        frames.append(img)
    return frames + lift[6:]
