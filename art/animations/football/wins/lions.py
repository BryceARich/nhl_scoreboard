"""The Lions' win: a lion shakes its mane and roars so hard the panel cracks, then the trophy lift (C1-116)."""

import math
import random

from PIL import Image, ImageChops, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/lions"][0]
BLUE, SILVER, WHITE, BLACK = MAIN, (176, 183, 188), (255, 255, 255), (0, 0, 0)
COAT, SHADE, MANE, DEEP, MUZZLE, NOSE = (215, 145, 50), (150, 95, 30), (150, 72, 18), (90, 40, 10), (240, 215, 165), (110, 50, 40)

def dusk(tick):
    """The dusk sky at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((2, 8, 30), (0, 70, 125))))
    d.ellipse([48, 3, 58, 13], fill=SILVER)
    rng = random.Random(3)
    for _ in range(16):
        d.point((rng.randrange(W), rng.randrange(18)), fill=(120, 150, 190))
    d.rectangle([0, 26, W - 1, H - 1], fill=(30, 45, 60))                       # the plain he stalks across
    d.line([(0, 26), (W - 1, 26)], fill=(90, 120, 150))
    for _ in range(30):
        x, y = rng.randrange(W), rng.randrange(27, H)
        d.line([(x, y), (x, y - 1)], fill=(90, 110, 90))
    return img

def lion(img, s=1.0, cy=12, shake=0.0, mouth=0.0, tail=0.0, sway=0.0, step=None):
    """Our own lion, standing and facing us; (32, cy) is the middle of its face and its paws are 18*s below.
    step: the walk's phase, lifting one forepaw and then the other."""
    d = ImageDraw.Draw(img)
    cx = 32 + sway
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, **kw: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], **kw)
    wide = lambda v: max(1, round(v * s))
    lift = lambda side: 0 if step is None else max(0.0, math.sin(step) * side) * 4
    d.ellipse([cx - 17 * s, cy + 16 * s, cx + 17 * s, cy + 19.5 * s], fill=(10, 18, 28))  # his shadow
    d.line(at([(5, -2), (14, -8), (19, -6 + tail * 3), (19, 0 + tail * 4)]), fill=COAT, width=wide(2), joint="curve")   # tail up behind
    oval(19, 1 + tail * 4, 2.2, 2.6, fill=MANE)
    for side in (-1, 1):                                                                  # hind legs, set back and apart
        foot = 14.5 - lift(-side) * 0.6
        d.line(at([(side * 8, 4), (side * 13, 9), (side * 11.5, foot)]), fill=SHADE, width=wide(4), joint="curve")
        oval(side * 11.5, foot, 2.8, 1.8, fill=SHADE)
    d.polygon(at([(-9, 3), (9, 3), (6, 12), (-6, 12)]), fill=COAT)                        # chest
    for side in (-1, 1):                                                                  # forelegs stride
        up = lift(side)
        d.polygon(at([(side * 2.5, 7), (side * 8, 7), (side * 7.5, 16 - up), (side * 3, 16 - up)]), fill=COAT, outline=SHADE)
        oval(side * 5.4, 16.5 - up, 3.6, 2, fill=MUZZLE, outline=SHADE)
    for layer, (r_out, r_in, color, turn) in enumerate(((15, 11, DEEP, 0.0), (13, 9.5, MANE, 0.22))):     # mane, two ruffs
        pts = []
        for k in range(28):
            a = k * math.tau / 28 + turn + shake * (0.13 if layer else -0.1)
            r = (r_out if k % 2 == 0 else r_in) * (1 + abs(shake) * (0.12 if k % 4 == 0 else 0))
            pts.append((math.cos(a) * r * 1.08 + shake * 1.6, math.sin(a) * r * 0.96 + 1))
        d.polygon(at(pts), fill=color)
    for side in (-1, 1):                                                                  # ears
        oval(side * 6.5 + shake, -7.5, 2.6, 2.6, fill=COAT)
        oval(side * 6.5 + shake, -7.3, 1, 1.1, fill=NOSE)
    face = [(-7, -6), (-3, -8), (3, -8), (7, -6), (7.5, 1), (5, 6), (-5, 6), (-7.5, 1)]
    d.polygon(at([(x + shake * 1.5, y) for x, y in face]), fill=COAT)
    cx += shake * 1.8 * s
    for side in (-1, 1):
        d.line(at([(side * 6, -4.5), (side * 1.8, -2.2)]), fill=DEEP, width=wide(1.2))     # brow
        oval(side * 3.6, -1.6, 1.5, 0.9, fill=(255, 205, 40))
        oval(side * 3.3, -1.6, 0.5, 0.9, fill=BLACK)
    d.line(at([(0, -5), (0, 0)]), fill=SHADE, width=wide(1.4))
    drop = mouth * 5
    if mouth > 0.1:
        oval(0, 5.5 + drop / 2, 4 + mouth, 1.5 + drop / 1.4, fill=(130, 10, 20))
        oval(0, 6.5 + drop, 2.4, 1.4, fill=(220, 80, 90))
    for side in (-1, 1):
        oval(side * 2.3, 3, 2.8, 2.3, fill=MUZZLE)
    d.polygon(at([(-2.4, 0), (2.4, 0), (0, 2.6)]), fill=NOSE)
    d.line(at([(0, 2), (0, 4)]), fill=NOSE)
    if mouth > 0.1:
        for side in (-1, 1):
            d.polygon(at([(side * 3.6, 4.6), (side * 1.8, 4.8), (side * 2.6, 6.8 + mouth)]), fill=WHITE)
            d.polygon(at([(side * 3, 6.6 + drop), (side * 1.6, 6.8 + drop), (side * 2.3, 4.8 + drop)]), fill=WHITE)
        oval(0, 7.8 + drop, 4.2, 1.3, fill=COAT)

def mane(d, cx, cy, r, turn=0.0):
    """The mane around a head at (cx, cy)."""
    for rad, color, off in ((1.0, DEEP, 0.0), (0.84, MANE, 0.22)):
        pts = [(cx + math.cos(a) * q, cy + math.sin(a) * q) for k in range(24)
               for a, q in ((k * math.tau / 24 + off + turn, r * rad * (1 if k % 2 == 0 else 0.76)),)]
        d.polygon(pts, fill=color)

def side_head(d, x, y, yaw=1.0):
    """His face in the mane, muzzle swung to the right by yaw (0 is straight at us)."""
    for k in (-1, 1):
        d.ellipse([x + k * 4 - 1.5, y - 7, x + k * 4 + 1.5, y - 4], fill=COAT)
    d.ellipse([x - 4.5 + yaw * 2, y - 5, x + 4.5 + yaw * 2, y + 4], fill=COAT)
    m = x + yaw * 6
    d.ellipse([m - 3, y - 0.5, m + 3, y + 4], fill=MUZZLE)
    d.polygon([(m - 1.5 + yaw, y - 0.5), (m + 1.5 + yaw, y - 0.5), (m + yaw, y + 1.5)], fill=NOSE)
    for k in ((0,) if yaw > 0.6 else (-1, 1)):
        ex = x + yaw * 3 + k * 2
        d.line([(ex, y - 2), (ex + 1, y - 2)], fill=(255, 205, 40)); d.point((ex + 1, y - 2), fill=BLACK)
        d.line([(ex - 1, y - 4), (ex + 2, y - 3)], fill=DEEP)

def stalking(d, x, phase, tail=0.0):
    """Side on, facing right, slung low: head down level with his shoulders, each paw lifted and placed in turn."""
    rump, chest = (x - 11, 19), (x + 6, 20)
    d.line([(rump[0] - 3, 18), (rump[0] - 9, 21), (rump[0] - 13, 20 + tail), (rump[0] - 15, 17 + tail * 2)], fill=COAT, width=2)
    d.ellipse([rump[0] - 17, 15 + tail * 2, rump[0] - 13, 19 + tail * 2], fill=MANE)
    def leg(hip, bend, off, color, paw):
        """One jointed leg."""
        swing, up = math.sin(phase + off) * 4, max(0.0, math.cos(phase + off)) * 3
        foot = (hip[0] + swing + bend * 0.3, 30 - up)
        d.line([hip, (hip[0] + bend + swing * 0.4, 25 - up * 0.6), foot], fill=color, width=3, joint="curve")
        d.ellipse([foot[0] - 1.5, foot[1] - 1.5, foot[0] + 3, foot[1] + 1], fill=paw)
    leg((rump[0] + 3, 20), -4, math.pi, SHADE, SHADE); leg((chest[0] + 3, 21), 2, math.pi * 1.5, SHADE, SHADE)
    d.ellipse([rump[0] - 5, rump[1] - 5, rump[0] + 5, rump[1] + 5], fill=COAT)
    d.polygon([(rump[0], 14), (chest[0], 15), (chest[0], 25), (rump[0], 23)], fill=COAT)
    d.ellipse([chest[0] - 6, chest[1] - 6, chest[0] + 6, chest[1] + 5], fill=COAT)
    leg((rump[0], 21), -5, 0, COAT, MUZZLE); leg((chest[0], 22), 2, math.pi * 0.5, COAT, MUZZLE)
    mane(d, x + 9, 19, 9)
    side_head(d, x + 11, 19, 1.0)

def turning(d, t):
    """We swing round in front of him: the rump slides away behind, the head comes to the middle and turns to us."""
    mix = lambda a, b: a + (b - a) * t
    s = 0.72
    cy = 29 - 18 * s
    rx, ry, cx = mix(19, 32), mix(19, 16), mix(34, 32)
    d.line([(rx - 3, ry - 1), (mix(10, 42), mix(21, 10)), (mix(5, 46), mix(19, 11)), (mix(3, 45), mix(17, 16))], fill=COAT, width=2)
    d.ellipse([mix(2, 43) - 2, mix(15, 15) - 2, mix(2, 43) + 2, mix(17, 17) + 1], fill=MANE)
    for side, sx, fx in ((-1, 22, 32 - 11.5 * s), (1, 17, 32 + 11.5 * s)):                 # hind legs
        d.line([(mix(sx, 32 + side * 6), mix(20, 18)), (mix(sx - 4, 32 + side * 10), 24), (mix(sx - 3, fx), 29)], fill=SHADE, width=3, joint="curve")
    d.ellipse([rx - mix(5, 7), ry - 5, rx + mix(5, 7), ry + 5], fill=COAT if t < 0.5 else SHADE)
    d.polygon([(rx, ry - 5), (cx, cy + 2), (cx, cy + 12), (rx, ry + 4)], fill=COAT)
    d.ellipse([cx - 7, cy + 1, cx + 7, cy + 13], fill=COAT)
    for side, sx in ((-1, 30), (1, 34)):                                                  # forelegs
        fx = 32 + side * 5.4 * s
        d.line([(mix(sx, fx), mix(22, cy + 7)), (mix(sx + 2, fx), 29)], fill=COAT, width=3)
        d.ellipse([mix(sx + 2, fx) - 2.5, 28, mix(sx + 2, fx) + 2.5, 30], fill=MUZZLE)
    hx, hy = mix(36, 32), mix(19, cy)
    mane(d, hx - mix(2, 0), hy + mix(0, 1), mix(9, 10.5))
    side_head(d, hx, hy, 1 - t)

def plain(tick, pan):
    """The grass plain, panned by `pan`."""
    img = dusk(tick)
    return ImageChops.offset(img, -pan, 0) if pan else img


def scene(team, lift):
    """The whole Lions win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(20):                                            # stalks in, stopping once with a paw raised
        t = min(1.0, (i + 1) / 18)
        walk = i if i < 10 else (9 if i < 13 else i - 3)
        img = plain(i, 0); stalking(ImageDraw.Draw(img), -16 + 38 * t, walk * 0.75, math.sin(walk * 0.6)); frames.append(img)
    for i, t in enumerate((0.15, 0.35, 0.55, 0.75, 0.9)):           # we swing round to meet him
        img = plain(20 + i, round(12 * t)); turning(ImageDraw.Draw(img), t); frames.append(img)
    for i in range(12):                                            # and on he comes, one paw then the other
        s = 0.72 + 0.34 * (i + 1) / 12
        floor = 29 + 3 * (i + 1) / 12
        img = plain(25 + i, 12); lion(img, s, floor - 18 * s, step=i * 1.05, tail=math.sin(i * 0.7), sway=math.sin(i * 1.05) * 1.2); frames.append(img)
    for i in range(8):                                             # stops, shakes its mane
        img = plain(37 + i, 12); k = (-1) ** i * min(1.0, (i + 1) / 2, (8 - i) / 2)
        lion(img, 1.06, 13, shake=k, tail=math.sin(i)); frames.append(img)

    def rings(d, i):
        """Sound or shock rings spreading out."""
        for k in range(3):
            r = 9 + ((i * 6 + k * 13) % 39)
            for a in ((150, 210), (-30, 30)):
                d.arc([32 - r, 17 - r, 32 + r, 17 + r], a[0], a[1], fill=WHITE if k % 2 else SILVER)
    seeds = [(32, 18)] + [(32 + math.cos(k * math.tau / 7) * 12, 18 + math.sin(k * math.tau / 7) * 9) for k in range(7)]
    rng = random.Random(9)
    seeds += [(x + rng.uniform(-4, 4), y + rng.uniform(-3, 3)) for x in (5, 20, 44, 59) for y in (3, 16, 29)]
    cell = {(x, y): min(range(len(seeds)), key=lambda n: (x - seeds[n][0]) ** 2 + (y - seeds[n][1]) ** 2) for x in range(W) for y in range(H)}
    edges = [p for p, n in cell.items() if cell.get((p[0] + 1, p[1]), n) != n or cell.get((p[0], p[1] + 1), n) != n]

    for i, (s, reach) in enumerate(((1.15, 0), (1.3, 0), (1.36, 0), (1.4, 10), (1.45, 10), (1.45, 20), (1.5, 20), (1.5, 30), (1.55, 30), (1.55, 80), (1.55, 80))):   # ROAR
        img = plain(45 + i, 12); lion(img, s, 13, mouth=1.0 if i else 0.6, sway=(-1) ** i)
        d = ImageDraw.Draw(img); rings(d, i)
        for x, y in edges:
            if math.hypot(x - 32, y - 18) < reach:
                d.point((x, y), fill=WHITE)
        out = kit.canvas(); out.paste(img, ((-1) ** i, 0)); frames.append(out)
    cracked = frames[-1]

    lift = shared
    pieces = []
    for n, (sx, sy) in enumerate(seeds):
        mask = Image.new("L", (W, H), 0)
        for p, m in cell.items():
            if m == n:
                mask.putpixel(p, 255)
        pieces.append((mask, math.hypot(sx - 32, sy - 18) / 14, rng.uniform(-1.5, 1.5) + (sx - 32) * 0.09))
    for i in range(12):                                            # and the panel comes apart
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
