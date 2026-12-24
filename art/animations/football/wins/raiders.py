"""The Raiders' win: a fan in an eye patch and spiked shoulders yells into the panel until we go down his throat, then the trophy lift (C1-109)."""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import W, H

SILVER, BRIGHT, WHITE, BLACK = (165, 172, 175), (215, 222, 228), (255, 255, 255), (0, 0, 0)
SKIN, SHADE, HAIR, PAD, PATCH, MAW = (205, 140, 100), (150, 95, 68), (32, 30, 40), (48, 48, 60), (8, 6, 12), (110, 8, 20)

def stage(tick, pulse=0.0):
    """The raider in the dark at frame `tick`, pulsing."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((34, 8, 52), (90, 18, 60))))
    for k, x in enumerate((6, 58)):                                  # two sweeping spotlights
        sway = math.sin(tick / 3 + k * 3) * 10
        d.polygon([(x - 2, 0), (x + 2, 0), (x + sway + 9, H), (x + sway - 9, H)], fill=(105, 70, 140))
        d.ellipse([x - 3, -2, x + 3, 3], fill=BRIGHT)
    if pulse:
        img = Image.blend(img, kit.canvas(SILVER), pulse)
    return img

def fan(img, s, mouth, cy=15.0, tilt=0.0):
    """Our own loud fan, front on, his face centered at (32, cy). s scales him; mouth 0..1 opens it."""
    d = ImageDraw.Draw(img)
    cx = 32 + tilt
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, **kw: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], **kw)
    wide = lambda v: max(1, round(v * s))
    d.polygon(at([(-23, 24), (-20, 11), (-8, 8), (8, 8), (20, 11), (23, 24)]), fill=PAD, outline=SILVER)     # jersey
    for side in (-1, 1):
        d.pieslice([cx + (side * 16 - 9) * s, cy + 6 * s, cx + (side * 16 + 9) * s, cy + 22 * s], 180, 360, fill=HAIR, outline=BRIGHT)
        for bx, by, tx, ty in ((13, 8, 10, -1), (18, 7, 20, -3), (22, 9, 29, 2)):               # spikes
            d.polygon(at([(side * (bx - 2.4), by + 1), (side * tx, ty), (side * (bx + 2.4), by + 1)]), fill=SILVER, outline=WHITE)
    d.polygon(at([(-5, 4), (5, 4), (6, 11), (-6, 11)]), fill=SHADE)                             # neck
    drop = mouth * 4
    d.polygon(at([(-8, -8), (8, -8), (9, 1), (6, 7 + drop), (-6, 7 + drop), (-9, 1)]), fill=SKIN, outline=SHADE)
    for side in (-1, 1):
        oval(side * 9.3, -1, 1.8, 2.6, fill=SKIN)
    d.polygon(at([(-8, -7), (-9, -9), (-5, -10), (5, -10), (9, -9), (8, -7)]), fill=HAIR)       # cropped sides
    d.polygon(at([(-3, -9), (-4, -13), (-1.5, -11.5), (0, -15), (1.5, -11.5), (4, -13), (3, -9)]), fill=HAIR, outline=SILVER)   # mohawk
    d.line(at([(-8.5, -7.5), (8.8, -1.5)]), fill=PATCH, width=wide(1))                          # patch strap
    d.polygon(at([(1.5, -4.5), (7, -4), (6.5, 0), (4, 1), (1.8, -1)]), fill=PATCH, outline=SILVER)
    d.line(at([(-7, -5.5), (-2, -3.5)]), fill=HAIR, width=wide(1.4))                            # scowling brow
    oval(-4.3, -1.8, 1.7, 1.2, fill=WHITE); oval(-3.8, -1.7, 0.8, 0.9, fill=BLACK)
    d.line(at([(-0.5, -2), (-1.5, 1.5), (0.8, 1.8)]), fill=SHADE, width=wide(0.7))              # nose
    if mouth > 0.05:
        top, bottom, half = 2.8, 3.8 + mouth * 6.5, 3.5 + mouth * 2
        oval(0, (top + bottom) / 2, half, (bottom - top) / 2, fill=MAW)
        d.polygon(at([(-half * 0.75, top + 0.6), (half * 0.75, top + 0.6), (half * 0.6, top + 2), (-half * 0.6, top + 2)]), fill=WHITE)
        d.polygon(at([(-half * 0.55, bottom - 1.6), (half * 0.55, bottom - 1.6), (half * 0.45, bottom - 0.4), (-half * 0.45, bottom - 0.4)]), fill=BRIGHT)
        oval(0, bottom - 2.3, half * 0.45, 0.9, fill=(200, 50, 70))
    else:
        d.line(at([(-3.5, 4), (3.5, 4)]), fill=MAW, width=wide(0.8))
    d.polygon(at([(-3, 7 + drop), (3, 7 + drop), (0, 10 + drop)]), fill=HAIR)                   # goatee
    return (cx, cy + (3.3 + mouth * 3.2) * s)

def rings(d, c, i, n=3):
    """Sound or shock rings spreading out."""
    for k in range(n):
        r = 8 + ((i * 6 + k * 13) % 39)
        for a in ((150, 210), (-30, 30)):
            d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], a[0], a[1], fill=WHITE if k % 2 else SILVER, width=1)


def scene(team, lift):
    """The whole Raiders win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(9):                                           # steps into the light
        img = stage(i)
        fan(img, 0.9, 0, cy=34 - 19 * min(1, (i + 1) / 7))
        frames.append(img)
    for i, (s, cy) in enumerate(((0.9, 15), (0.88, 14), (0.85, 13), (0.83, 12), (0.82, 12))):     # a great breath in
        img = stage(9 + i); fan(img, s, 0.1 if i > 2 else 0, cy=cy); frames.append(img)
    for i, (s, mouth, cy) in enumerate(((1.0, 0.6, 15), (1.15, 1, 15), (1.2, 0.9, 15), (1.22, 1, 15), (1.25, 0.9, 15), (1.3, 1, 15),
                                        (1.35, 0.85, 15), (1.4, 1, 14), (1.45, 0.9, 14), (1.5, 1, 14))):   # AAAAAH
        img = stage(14 + i, 0.25 if i in (1, 5) else 0)
        c = fan(img, s, mouth, cy=cy, tilt=(-1) ** i)
        rings(ImageDraw.Draw(img), c, i)
        frames.append(img)
    for i, s in enumerate((1.7, 2.0, 2.4, 2.9)):                  # right up against the glass
        img = stage(24 + i)
        c = fan(img, s, 1, cy=16 - 6.5 * s + 6.5 * 0.9 + 1, tilt=(-1) ** i)
        rings(ImageDraw.Draw(img), c, 10 + i, 2)
        frames.append(img)
    near, mouth_at = frames[-1], c

    lift = shared
    for i, (rx, ry) in enumerate(((5, 3), (9, 5), (13, 7), (17, 9), (21, 12), (26, 15), (31, 18), (37, 22), (44, 27), (52, 33))):
        img = near.copy(); d = ImageDraw.Draw(img)                # and we go down his throat to the trophy
        u = i / 9
        x, y = mouth_at[0] + (32 - mouth_at[0]) * u, mouth_at[1] + (16 - mouth_at[1]) * u
        box = [x - rx, y - ry, x + rx, y + ry]
        hole = Image.new("L", (W, H), 0); ImageDraw.Draw(hole).ellipse(box, fill=255)
        img.paste(lift[i], (0, 0), hole)
        for way in (-1, 1):                                       # teeth round the rim
            for k in range(-3, 4):
                tx = x + k * rx / 4
                ty = y + way * ry * math.sqrt(1 - (k / 4) ** 2)
                d.polygon([(tx - rx / 9, ty), (tx + rx / 9, ty), (tx, ty - way * ry / 3.5)], fill=WHITE)
        d.ellipse(box, outline=MAW, width=2)
        frames.append(img)
    frames += lift[10:]
    return frames
