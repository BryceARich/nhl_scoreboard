"""The Colts' win: a young horse gallops across and kicks its back hooves into the glass, then the trophy lift (C1-104)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/colts"][0]
BLUE, WHITE, BLACK = MAIN, (255, 255, 255), (0, 0, 0)
COAT, FAR, MANE, HOOF, IRON, SOLE = (232, 232, 240), (150, 155, 180), (60, 120, 235), (60, 45, 40), (215, 220, 235), (130, 95, 70)

def backdrop(tick, scroll=0):
    """The setting at frame `tick`, scrolled by `scroll`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(26):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 25) for a, b in zip((2, 8, 40), (0, 80, 170))))
    for x in range(-(scroll % 10), W, 10):               # paddock fence
        d.line([(x, 18), (x, 26)], fill=(150, 160, 190))
    for y in (20, 23):
        d.line([(0, y), (W - 1, y)], fill=(150, 160, 190))
    d.rectangle([0, 26, W - 1, H - 1], fill=(20, 85, 30))
    d.line([(0, 26), (W - 1, 26)], fill=(110, 160, 110))
    return img

def leg(d, hip, knee, foot, color):
    """One jointed leg."""
    d.line([hip, knee], fill=color, width=3)
    d.line([knee, foot], fill=color, width=2)
    d.rectangle([foot[0] - 1, foot[1] - 1, foot[0] + 1, foot[1]], fill=HOOF)

def colt(d, x, y, phase=None, kick=0.0, graze=0.0):
    """Our own young horse, side on, facing right: (x, y) is the middle of its body.
    phase: the gallop stride. kick 0..1 throws the hind legs back and up, dropping the forehand."""
    tip = kick * 5
    rx, ry = x - 9, y - tip                              # rump
    fx, fy = x + 8, y + tip * 0.3                        # shoulder
    def hind(off, color):
        """A hind leg of the colt."""
        if kick:
            leg(d, (rx, ry + 1), (rx - 7 - off, ry + 2 - kick * 3), (rx - 7 - off - 7 * kick, ry + 10 - 14 * kick), color)
        else:
            s = math.sin(phase + off) if phase is not None else 0
            lift = max(0, math.cos(phase + off)) * 4 if phase is not None else 0
            leg(d, (rx + off, ry + 1), (rx - 2 + s * 4 + off, ry + 6 - lift * 0.5), (rx + s * 8 + off, 29 - lift), color)
    def fore(off, color):
        """A front leg of the colt."""
        s = math.sin(phase + 2.3 + off) if phase is not None and not kick else 0
        lift = max(0, math.cos(phase + 2.3 + off)) * 5 if phase is not None and not kick else 0
        leg(d, (fx + off, fy + 1), (fx + off + s * 5 + lift * 0.6, fy + 6 - lift * 0.4), (fx + off + s * 8 + kick * 2, 29 - lift), color)
    hind(1.8, FAR); fore(1.8, FAR)
    tail = math.sin((phase or 0) * 0.8) * 2
    d.line([(rx - 3, ry - 1), (rx - 8, ry - 2 - tail - kick * 4), (rx - 12, ry + 2 + tail - kick * 6)], fill=MANE, width=3)
    d.polygon([(rx, ry - 4), (fx, fy - 4), (fx, fy + 3), (rx, ry + 3)], fill=COAT)
    d.ellipse([rx - 5, ry - 4, rx + 4, ry + 4], fill=COAT)
    d.ellipse([fx - 4, fy - 5, fx + 4, fy + 4], fill=COAT)
    drop = kick * 8 + graze * 10
    hx, hy = fx + 7 + kick * 2, fy - 10 + drop
    d.polygon([(fx - 3, fy - 4), (fx + 4, fy + 1), (hx + 2, hy + 3), (hx - 2, hy - 1)], fill=COAT)      # neck
    d.polygon([(hx - 3, hy - 2), (hx + 2, hy - 2), (hx + 8, hy + 3), (hx + 7, hy + 5), (hx, hy + 3)], fill=COAT)
    for ex in (hx - 2, hx + 1):
        d.polygon([(ex - 1, hy - 2), (ex, hy - 6), (ex + 1, hy - 2)], fill=COAT)
    d.line([(fx - 4, fy - 4), (hx - 3, hy - 3 - tail * 0.5)], fill=MANE, width=2)
    d.point((hx + 2, hy), fill=BLACK); d.point((hx + 7, hy + 3), fill=BLACK)
    hind(0, COAT); fore(0, COAT)

def shoe(d, cx, cy, r):
    """The sole of a hoof coming straight at us, shod."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=HOOF)
    d.polygon([(cx, cy - r * 0.1), (cx - r * 0.35, cy + r * 0.8), (cx + r * 0.35, cy + r * 0.8)], fill=SOLE)
    w = max(1, round(r * 0.26))
    d.arc([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82], 135, 45, fill=IRON, width=w)
    for side in (-1, 1):
        d.rectangle([cx + side * r * 0.62 - w / 2, cy + r * 0.45, cx + side * r * 0.62 + w / 2, cy + r * 0.7], fill=IRON)
    if r > 6:
        for a in (170, 215, 250, 290, 325, 10):
            d.point((cx + math.cos(math.radians(a)) * r * 0.69, cy + math.sin(math.radians(a)) * r * 0.69), fill=BLACK)

def turning(d, x, y, t):
    """Halfway round: the rump swings toward us, the body foreshortening as the head goes away."""
    hx, hy = x + 12 - 6 * t, y - 9 - t
    for off, color in ((5 - t * 2, FAR), (9 - t * 5, FAR)):
        leg(d, (x + off, y + 1), (x + off + 1, y + 6), (x + off + 1, 29), color)
    d.polygon([(x + 2, y - 4), (x + 9 - t * 4, y - 2), (hx + 2, hy + 3), (hx - 3, hy)], fill=FAR)
    d.polygon([(hx - 3, hy - 2), (hx + 2, hy - 2), (hx + 6, hy + 2), (hx, hy + 3)], fill=COAT)
    for ex in (hx - 2, hx + 1):
        d.polygon([(ex - 1, hy - 2), (ex, hy - 6), (ex + 1, hy - 2)], fill=COAT)
    d.line([(x + 1, y - 5), (hx - 3, hy - 2)], fill=MANE, width=2)
    d.ellipse([x - 10, y - 5, x + 10 - 4 * t, y + 6], fill=COAT)
    for off in (-7, -1 + t):
        leg(d, (x + off, y + 3), (x + off - 1, y + 7), (x + off, 30), COAT)
    d.line([(x - 8 + 6 * t, y - 3), (x - 12 + 10 * t, y + 3), (x - 12 + 11 * t, y + 8)], fill=MANE, width=3)

def behind(d, k):
    """Seen from behind: k 0 stands, looking back over its shoulder; 0..1 the rump comes up and the hind
    hooves drive straight at us, growing until their shod soles fill the view."""
    cx, up = 32, round(min(1, k * 2) * 4)
    for side in (-1, 1):                                                                  # front legs, far off
        d.line([(cx + side * 4, 18), (cx + side * 4, 27)], fill=FAR, width=2)
        d.rectangle([cx + side * 4 - 1, 27, cx + side * 4 + 1, 28], fill=HOOF)
    hy = 4 + min(1, k * 2) * 6                                                            # head, down as it kicks
    d.polygon([(cx + 1, 14), (cx + 6, 14), (cx + 9, hy + 3), (cx + 5, hy + 1)], fill=FAR)
    d.ellipse([cx + 4, hy - 1, cx + 11, hy + 7], fill=COAT)
    for ex in (cx + 5, cx + 10):
        d.polygon([(ex - 1, hy), (ex, hy - 4), (ex + 1, hy)], fill=COAT)
    d.point((cx + 6, hy + 3), fill=BLACK); d.point((cx + 9, hy + 3), fill=BLACK)
    d.line([(cx + 7, hy - 1), (cx + 3, 13)], fill=MANE, width=2)
    d.ellipse([cx - 6, 9 - up, cx + 6, 19 - up], fill=FAR)                                # barrel
    for side in (-1, 1):                                                                  # two round haunches
        d.ellipse([cx + side * 3 - 5, 11 - up, cx + side * 3 + 5, 21 - up], fill=COAT)
    d.line([(cx, 13 - up), (cx, 20 - up)], fill=FAR)
    d.line([(cx, 11 - up), (cx + 1, 18 - up), (cx, 25 - up * 2)], fill=MANE, width=3)     # tail
    for side in (-1, 1):
        hip = (cx + side * 5, 18 - up)
        if k == 0:
            hock = (cx + side * 7, 24)
            d.line([hip, hock], fill=COAT, width=4); d.line([hock, (cx + side * 6, 29)], fill=COAT, width=2)
            d.rectangle([cx + side * 6 - 2, 29, cx + side * 6 + 2, 31], fill=HOOF)
            continue
        r = 2 + 9 * k ** 1.6
        end = (cx + side * (8 + 7 * k), 27 - 8 * k)
        hock = (cx + side * (8 + 3 * k), 24 - 9 * k)
        wide = max(3, r * 1.1)
        dx, dy = end[0] - hock[0], end[1] - hock[1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        d.line([hip, hock], fill=COAT, width=5)
        d.polygon([(hock[0] + nx * 2, hock[1] + ny * 2), (end[0] + nx * wide / 2, end[1] + ny * wide / 2),
                   (end[0] - nx * wide / 2, end[1] - ny * wide / 2), (hock[0] - nx * 2, hock[1] - ny * 2)], fill=COAT, outline=FAR)
        if k < 0.25:
            d.ellipse([end[0] - r, end[1] - r, end[0] + r, end[1] + r], fill=HOOF)
        else:
            shoe(d, end[0], end[1], r)


def scene(team, lift):
    """The whole Colts win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(15):                                      # gallops in
        t = (i + 1) / 15
        img = backdrop(i, i * 4); d = ImageDraw.Draw(img)
        colt(d, -18 + 52 * t, 19 - abs(math.sin(i * 0.9)) * 2, phase=i * 1.1)
        frames.append(img)
    for i in range(3):                                       # pulls up
        img = backdrop(15 + i, 60); d = ImageDraw.Draw(img)
        colt(d, 34, 18, graze=(0.1, 0.2, 0.1)[i])
        frames.append(img)
    for i, t in enumerate((0.2, 0.4, 0.6, 0.8, 1.0)):        # we swing round behind it
        img = backdrop(18 + i, 60 + i * 5); d = ImageDraw.Draw(img)
        turning(d, 34 - 2 * t, 18, t)
        frames.append(img)
    for i, k in enumerate((0, 0, 0, 0.06, 0.12, 0.18, 0.3, 0.45, 0.62, 0.8, 1.0)):   # a look back, then the kick
        img = backdrop(23 + i, 85); d = ImageDraw.Draw(img)
        behind(d, k)
        frames.append(img)

    def crack(img, stage):
        """Crack the picture, further at each stage."""
        d = ImageDraw.Draw(img)
        for n, (cx, cy) in enumerate(((17, 19), (47, 19))):
            rng = random.Random(3 + n)
            for k in range(11):
                a = k * math.tau / 11 + rng.random() * 0.4
                x, y = cx, cy
                for seg in range(stage):
                    a += rng.uniform(-0.45, 0.45)
                    nx, ny = x + math.cos(a) * 9, y + math.sin(a) * 7
                    d.line([(x, y), (nx, ny)], fill=WHITE)
                    x, y = nx, ny
        return img

    hit = frames[-1]
    white = kit.canvas((120, 140, 190)); frames.append(white)
    for stage in (1, 2, 3, 3, 3):                            # the glass cracks
        img = hit.copy()
        if stage == 1:
            img = Image.blend(img, white, 0.3)
        frames.append(crack(img, stage))
    broken = frames[-1]

    lift = shared
    rng = random.Random(5)
    pieces = [(i * 8, j * 8, rng.uniform(0, 3), rng.uniform(-1.2, 1.2)) for i in range(8) for j in range(4)]
    for i in range(11):                                      # and falls out of the frame
        img = lift[i].copy()
        for x, y, delay, drift in pieces:
            u = max(0.0, i - delay)
            tile = broken.crop((x, y, x + 8, y + 8))
            img.paste(tile, (round(x + drift * u), round(y + 0.7 * u * u)))
        frames.append(img)
    frames += lift[11:]
    return frames
