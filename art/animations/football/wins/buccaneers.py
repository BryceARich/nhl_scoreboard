"""The Buccaneers' win: a pirate ship rolls on the waves and fires its cannons in a volley, then the trophy lift (C1-122)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import W, H

RED, PEWTER, WHITE, BLACK = (213, 25, 20), (150, 140, 125), (255, 255, 255), (0, 0, 0)
HULL, WOOD, TRIM, FIRE, GOLD = (70, 40, 26), (140, 95, 55), (200, 150, 70), (255, 130, 20), (255, 215, 90)


def sea(tick):
    """The night sea at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(24):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 23) for a, b in zip((10, 14, 44), (190, 100, 50))))
    d.ellipse([48, 14, 60, 26], fill=(255, 190, 80))
    d.rectangle([0, 23, W - 1, H - 1], fill=(8, 45, 75))
    return img

def swell(d, tick, level, color, crest, speed):
    """A rolling wave front at about row `level`."""
    pts = [(x, level + math.sin((x + tick * speed) / 6.0) * 2) for x in range(0, W + 1)]
    d.polygon(pts + [(W, H), (0, H)], fill=color)
    d.line(pts, fill=crest)

def ship(img, tick, x=32, roll=None, s=1.0):
    """Our own ship, broadside, bow to the left, pitching and rolling."""
    layer = Image.new("RGB", (W, 40)); d = ImageDraw.Draw(layer)
    ox, oy = 32, 33                                                             # its waterline, on the layer
    at = lambda pts: [(ox + a, oy + b) for a, b in pts]
    for mx, top in ((-11, -26), (3, -31), (16, -24)):
        d.line(at([(mx, -7), (mx, top)]), fill=WOOD)
    for mx, ys, hs, ws in ((-11, -23, 13, 7), (3, -29, 8, 7), (3, -19, 10, 9), (16, -21, 11, 5)):   # red sails, bellied
        d.polygon(at([(mx - ws, ys), (mx + ws, ys), (mx + ws - 2, ys + hs * 0.6), (mx + ws, ys + hs), (mx, ys + hs - 2), (mx - ws, ys + hs), (mx - ws - 2, ys + hs * 0.6)]), fill=RED)
        d.line(at([(mx - ws, ys), (mx + ws, ys)]), fill=WOOD)
        d.line(at([(mx - ws + 1, ys + 2), (mx - ws, ys + hs - 2)]), fill=(255, 100, 70))
    d.ellipse([ox + 0, oy - 17, ox + 5, oy - 13], fill=WHITE)                    # a skull on the mainsail
    d.rectangle([ox + 1, oy - 13, ox + 4, oy - 12], fill=WHITE)
    d.point((ox + 1, oy - 15), fill=BLACK); d.point((ox + 4, oy - 15), fill=BLACK)
    flap = tick % 4 < 2
    d.polygon(at([(3, -31), (13, -30 + flap), (10, -28), (13, -27 + flap), (3, -27)]), fill=(20, 18, 22), outline=PEWTER)
    d.line(at([(-21, -9), (-30, -14)]), fill=WOOD)                               # bowsprit
    d.polygon(at([(-24, -9), (13, -8), (15, -13), (27, -13), (23, 3), (-16, 3)]), fill=HULL)
    d.line(at([(-23, -8), (13, -7), (15, -11), (26, -11)]), fill=TRIM)
    d.line(at([(-19, -1), (23, -1)]), fill=WOOD)
    for k in GUNS:
        d.rectangle([ox + k - 2, oy - 5, ox + k + 1, oy - 2], fill=BLACK, outline=TRIM)
    if roll is None:
        roll = math.sin(tick * 0.55) * 7
    bob = round(math.sin(tick * 0.55 + 1.2) * 1.5)
    layer = layer.rotate(roll, resample=Image.NEAREST, center=(ox, oy))
    full = kit.canvas(); full.paste(layer, (round(x) - ox, 28 + bob - oy))
    mask = full.convert("L").point(lambda v: 255 if v else 0)
    img.paste((10, 4, 6), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(full, (0, 0), mask)
    return bob

GUNS = (-13, -4, 5, 14)

def stage(tick, x=32, roll=None):
    """The ship on the sea, and how far it bobs."""
    img = sea(tick); d = ImageDraw.Draw(img)
    swell(d, tick, 24, (14, 62, 96), (60, 120, 150), -1.5)
    bob = ship(img, tick, x, roll)
    swell(ImageDraw.Draw(img), tick, 29, (10, 40, 70), (190, 220, 230), 2.5)
    return img, bob

def smoke(d, x, y, n, spread, seed):
    """Cannon smoke: n clouds spread around (x, y)."""
    rng = random.Random(seed)
    for _ in range(n):
        px, py = x + rng.uniform(-spread, spread), y + rng.uniform(-spread, spread) * 0.6
        r = rng.uniform(1, 1.5 + spread * 0.25)
        d.ellipse([px - r, py - r, px + r, py + r], fill=rng.choice(((150, 145, 150), (185, 180, 180), (105, 100, 112))))


def scene(team, lift):
    """The whole Buccaneers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(22):                                            # she rolls in over the swell
        frames.append(stage(i, round(92 - 60 * min(1, (i + 1) / 18)))[0])

    lift = shared

    ragged = random.Random(12)
    def hole(mask, x, y, r):
        """Add a ragged shot hole of radius r to the mask."""
        pts = [(x + math.cos(k * math.tau / 14) * r * q, y + math.sin(k * math.tau / 14) * r * q) for k, q in enumerate(JAG)]
        ImageDraw.Draw(mask).polygon(pts, fill=255)
    JAG = [1.0 if k % 2 == 0 else 0.68 + ragged.random() * 0.15 for k in range(14)]

    SHOTS = ((0, 0, (13, 10)), (1, 3, (50, 21)), (2, 6, (17, 24)), (3, 9, (46, 7)))     # gun, tick, where it lands
    FLIGHT = 4
    for t in range(22):                                            # the volley
        img, bob = stage(22 + t, 32)
        d = ImageDraw.Draw(img)
        for gun, start, _ in SHOTS:                               # flash and smoke at each gun in turn
            age = t - start
            gx, gy = 32 + GUNS[gun], 24 + bob
            if 0 <= age < 9:
                smoke(d, gx, gy + 1 - age * 0.5, 5 + age, 2 + age * 0.8, gun * 10 + age)
            if 0 <= age < 2:
                d.polygon([(gx + (7 - (k % 2) * 4) * math.cos(k * math.tau / 10), gy + (7 - (k % 2) * 4) * math.sin(k * math.tau / 10)) for k in range(10)], fill=FIRE)
                d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=GOLD)
        holes = Image.new("L", (W, H), 0); rims = Image.new("L", (W, H), 0)
        for gun, start, (tx, ty) in SHOTS:
            hit = t - start - FLIGHT
            if hit >= 0:
                r = 9 + min(hit, 3) + max(0, t - 15) * 6
                hole(holes, tx, ty, r); hole(rims, tx, ty, r + 2)
        img.paste((255, 170, 60), (0, 0), rims)
        img.paste(lift[min(max(0, t - 8), 13)], (0, 0), holes)
        d = ImageDraw.Draw(img)
        for gun, start, (tx, ty) in SHOTS:
            age = t - start
            if 0 <= age < FLIGHT:                                  # the ball, coming straight at us
                u = (age + 1) / FLIGHT
                gx, gy = 32 + GUNS[gun], 24 + bob
                cx, cy, r = gx + (tx - gx) * u, gy + (ty - gy) * u - math.sin(u * math.pi) * 3, 1.5 + u * u * 7
                d.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=BLACK)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(55, 55, 68))
                d.ellipse([cx - r * 0.6, cy - r * 0.6, cx - r * 0.1, cy - r * 0.1], fill=(215, 215, 230))
            elif age == FLIGHT:
                d.polygon([(tx + (14 - (k % 2) * 9) * math.cos(k * math.tau / 16), ty + (14 - (k % 2) * 9) * math.sin(k * math.tau / 16)) for k in range(16)], fill=FIRE)
                d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=GOLD)
        shake = 2 if any(t - start - FLIGHT in (0, 1) for _, start, _ in SHOTS) else 0
        out = kit.canvas(); out.paste(img, (shake * (-1) ** t, 0)); frames.append(out)
    frames += lift[14:]
    return frames
