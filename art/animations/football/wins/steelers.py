"""The Steelers' win: a steelworker sledgehammers a glowing beam, and the third blow throws sparks over the whole panel, then the trophy lift (C1-102)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/steelers"][0]
GOLD, WHITE, BLACK = MAIN, (255, 255, 255), (0, 0, 0)
STEEL, LIGHT, DEEP = (105, 112, 126), (185, 192, 208), (55, 58, 70)
HOT, MOLTEN, EMBER = (255, 235, 150), (240, 100, 0), (170, 40, 0)

def mill(tick):
    """The steel mill at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((8, 6, 14), (62, 26, 10))))
    for x0, w, top in ((0, 12, 19), (44, 9, 22), (53, 11, 17)):          # sheds and chimneys
        d.rectangle([x0, top, x0 + w, H - 1], fill=(16, 12, 16))
        for wx in range(x0 + 2, x0 + w - 1, 4):
            d.point((wx, top + 3), fill=MOLTEN)
    for cx in (3, 57, 61):
        d.rectangle([cx, 9, cx + 2, 20], fill=(16, 12, 16))
        d.point((cx + 1 + (tick // 2 + cx) % 3 - 1, 7 - (tick + cx) % 4), fill=(90, 80, 90))
    d.rectangle([0, 0, W - 1, 1], fill=DEEP)                             # the crane beam
    for x in range(0, W, 6):
        d.line([(x, 1), (x + 3, 0)], fill=STEEL)
    return img

SHIRT, PANTS, SKIN, WOOD = (70, 105, 170), (80, 80, 96), (225, 165, 120), (170, 110, 55)
HIT = (43, 20)                                            # where the hammer meets the beam

def beam(d, glow):
    """The hot beam on the anvil, glowing by `glow`."""
    heat = tuple(round(a + (b - a) * glow) for a, b in zip((200, 60, 0), (255, 215, 90)))
    d.rectangle([33, 21, 61, 23], fill=heat)              # an I-beam, seen from the side
    d.line([(33, 21), (61, 21)], fill=HOT)
    d.rectangle([36, 24, 58, 25], fill=EMBER)
    d.rectangle([33, 26, 61, 27], fill=heat)
    for x in (37, 55):                                    # trestles
        d.polygon([(x, 28), (x + 3, 28), (x + 5, 31), (x - 2, 31)], fill=STEEL)

def smith(d, angle, bend):
    """Our own steelworker, whole and side on, swinging a sledge. angle: the handle, in degrees (0 points right,
    -90 straight up). bend 0..1 leans into the blow."""
    lean = round(bend * 4)
    for hip, foot, color in ((13, 7, DEEP), (16, 23, PANTS)):                    # braced legs and boots
        d.line([(hip + lean // 2, 21), ((hip + foot) // 2 + 1, 25), (foot, 29)], fill=color, width=4)
        d.rectangle([foot - 2, 30, foot + 3, 31], fill=(120, 80, 40))
    sx, sy = 16 + lean, 13 + round(bend * 2)                                      # shoulder
    d.polygon([(12 + lean // 2, 22), (19 + lean // 2, 22), (sx + 4, sy - 1), (sx - 4, sy - 1)], fill=SHIRT)
    d.line([(sx - 1, sy), (14 + lean // 2, 21)], fill=GOLD, width=2)              # safety vest stripe
    d.line([(12 + lean // 2, 21), (19 + lean // 2, 21)], fill=GOLD)
    hx, hy = sx + 2 + lean // 2, sy - 6
    d.ellipse([hx - 3, hy - 2, hx + 3, hy + 5], fill=SKIN)
    d.pieslice([hx - 4, hy - 5, hx + 4, hy + 3], 180, 360, fill=GOLD)             # hard hat
    d.line([(hx - 4, hy - 1), (hx + 6, hy - 1)], fill=GOLD)
    d.line([(hx + 1, hy + 1), (hx + 3, hy + 1)], fill=BLACK)                      # goggles
    a = math.radians(angle)
    grip = (sx + 7 * math.cos(a * 0.6), sy + 3 + 6 * math.sin(a * 0.6))
    reach = 19 - 7 * min(1.0, max(0.0, -angle / 110))
    end = (grip[0] + reach * math.cos(a), grip[1] + reach * math.sin(a))
    d.line([(grip[0] - 5 * math.cos(a), grip[1] - 5 * math.sin(a)), end], fill=WOOD, width=2)
    c, s = math.cos(a), math.sin(a)
    at = lambda u, v: (end[0] + u * c - v * s, end[1] + u * s + v * c)
    d.polygon([at(-2.5, -6), at(3, -6), at(3, 6), at(-2.5, 6)], fill=LIGHT, outline=STEEL)   # the sledge head
    d.line([(sx, sy + 1), grip], fill=SHIRT, width=3)                             # arms in front
    d.ellipse([grip[0] - 1.5, grip[1] - 1.5, grip[0] + 1.5, grip[1] + 1.5], fill=SKIN)

def burst(d, power, t, seed):
    """Sparks and a ring from a blow, `t` 0..1 after it lands."""
    rng = random.Random(seed)
    x, y = HIT
    for k in range(int(26 * power)):
        a, v = rng.uniform(math.pi * 0.85, math.pi * 2.15), rng.uniform(8, 17 * power)
        px, py = x + math.cos(a) * v * (0.3 + t), y + math.sin(a) * v * (0.3 + t) + 14 * t * t
        d.line([(px, py), (px - math.cos(a) * 2, py - math.sin(a) * 2)], fill=(HOT, GOLD, WHITE, MOLTEN)[k % 4])
    r = 4 + 22 * power * t
    if t < 0.7:
        d.arc([x - r, y - r, x + r, y + r], 180, 360, fill=(HOT, GOLD)[int(t * 9) % 2])
    if t < 0.2:
        d.polygon([(x - 8 * power, y), (x - 2, y - 2), (x, y - 9 * power), (x + 2, y - 2), (x + 8 * power, y), (x, y + 2)], fill=WHITE)

def stage(tick, angle, bend, glow, shake=0):
    """The steelworker mid-swing with the hammer at `angle`."""
    img = mill(tick); d = ImageDraw.Draw(img)
    beam(d, glow); smith(d, angle, bend)
    if shake:
        out = kit.canvas(); out.paste(img, (shake, 0)); return out
    return img


def scene(team, lift):
    """The whole Steelers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    tick = 0
    def add(angle, bend, glow, power=0, t=0, seed=0, shake=0):
        """Add one hammer frame, with sparks when it strikes."""
        nonlocal tick
        img = stage(tick, angle, bend, glow, shake)
        if power:
            burst(ImageDraw.Draw(img), power, t, seed)
        frames.append(img); tick += 1

    for i in range(4):
        add(8, 0.6, 0.3 + 0.2 * (i % 2))
    for hit, (power, rise) in enumerate(((0.7, 5), (1.0, 5), (1.6, 8))):
        for i in range(rise):                                 # wind up, higher and longer for the last one
            t = (i + 1) / rise
            add(8 - (8 + (112 if hit < 2 else 135)) * t, 0.6 - 0.6 * t, 0.3)
        add(-55, 0.4, 0.3)                                    # down it comes
        for i in range(5 if hit < 2 else 3):
            t = i / 6
            add(8, 1.0, 1.0 - t, power, t, hit, ((-1) ** i) * (hit + 1) if i < 3 else 0)
    struck = frames[-1]

    lift = shared

    # The third blow throws sparks until they cover the panel, then they burn down off the trophy.
    def shower(img, i, count, reach, fall=0.0):
        """`count` sparks thrown from the blow out to `reach`, falling by `fall`."""
        d = ImageDraw.Draw(img); rng = random.Random(9)
        for k in range(count):
            a, v, late = rng.uniform(0, math.tau), rng.uniform(0.25, 1.0), rng.random()
            r = reach * v
            x, y = HIT[0] + math.cos(a) * r * 1.3, HIT[1] + math.sin(a) * r + fall * (10 + 26 * late)
            length = 2 + k % 3
            d.line([(x, y), (x - math.cos(a) * length, y - math.sin(a) * length + fall * 3)],
                   fill=(MOLTEN, GOLD, MOLTEN, HOT, GOLD, WHITE)[(k + i) % 6], width=1 + (k % 4 == 0))

    N = 12
    for i in range(N):
        t = (i + 1) / N
        img = struck.copy()
        glare = Image.new("RGB", (W, H), EMBER)
        img = Image.blend(img, glare, max(0, t - 0.45) / 0.55)
        shower(img, i, int(40 + 520 * t ** 1.5), 8 + 52 * t)
        frames.append(img)
    covered = frames[-1]
    for i in range(3):                                        # the panel is all sparks, flickering
        img = Image.new("RGB", (W, H), EMBER); shower(img, i * 2 + 1, 560, 60); frames.append(img)
    for i in range(12):                                       # they rain down and thin out over the trophy
        t = (i + 1) / 12
        img = lift[i].copy()
        if t < 0.35:
            img = Image.blend(img, Image.new("RGB", (W, H), EMBER), 1 - t / 0.35)
        shower(img, i, int(520 * (1 - t) ** 1.6), 60, fall=t)
        frames.append(img)
    frames += lift[12:]
    return frames
