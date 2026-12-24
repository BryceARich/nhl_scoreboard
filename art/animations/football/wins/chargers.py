"""The Chargers' win: a bolt strikes the field and electricity races round the edges, then the trophy lift (C1-110)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/chargers"]
BLUE, GOLD, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
ICE, DEEP = (170, 225, 255), (4, 30, 70)

def field(tick, glow=0.0):
    """The field under a stormy sky, lit by `glow`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(20):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 19) for a, b in zip((3, 8, 24), (10, 50, 95))))
    rng = random.Random(5)
    for k in range(16):                                        # storm clouds rolling in
        x = (rng.randrange(90) + tick * (1 + k % 2) // 2) % 90 - 12
        y, rx = rng.randrange(-1, 5), rng.randrange(6, 12)
        d.ellipse([x - rx, y - 3, x + rx, y + 3], fill=rng.choice(((35, 45, 75), (50, 62, 95), (25, 32, 58))))
    d.rectangle([0, 20, W - 1, H - 1], fill=(8, 75, 30))       # the field, in perspective
    d.line([(0, 20), (W - 1, 20)], fill=(150, 190, 150))
    for x in range(-48, 113, 16):
        d.line([(32 + (x - 32) * 0.45, 20), (x, H)], fill=(90, 145, 95))
    for x in (5, 58):                                          # goalposts
        d.line([(x, 20), (x, 15)], fill=GOLD)
        d.line([(x - 4, 15), (x + 4, 15)], fill=GOLD)
        d.line([(x - 4, 15), (x - 4, 8)], fill=GOLD)
        d.line([(x + 4, 15), (x + 4, 8)], fill=GOLD)
    if glow:
        img = Image.blend(img, kit.canvas(ICE), glow)
    return img

def bolt(d, pts, seed, core=WHITE, edge=GOLD, width=1):
    """A jagged stroke through `pts`."""
    rng = random.Random(seed)
    path = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // 4))
        for k in range(1, n + 1):
            jit = 0 if k == n else 2.2
            path.append((x0 + (x1 - x0) * k / n + rng.uniform(-jit, jit), y0 + (y1 - y0) * k / n + rng.uniform(-jit, jit)))
    d.line(path, fill=edge, width=width + 2)
    d.line(path, fill=core, width=width)

def great_bolt(d, reach, seed):
    """Our own fat forked strike from the clouds to midfield, drawn down to row `reach`."""
    shape = [(38, 0), (27, 13), (34, 13), (25, 27)]
    clip = [p for p in shape if p[1] <= reach] or [shape[0], (33, reach)]
    if len(clip) < 2:
        clip = [shape[0], (33, reach)]
    bolt(d, clip, seed, width=3)
    if reach > 13:
        bolt(d, [(31, 10), (44, 17), (49, 24)], seed + 1)
        bolt(d, [(33, 6), (20, 10), (13, 17)], seed + 2)


def scene(team, lift):
    """The whole Chargers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(12):                                            # the storm gathers
        img = field(i, 0.2 if i in (5, 9) else 0); d = ImageDraw.Draw(img)
        if i in (5, 6):
            bolt(d, [(12, 3), (15, 9), (11, 13)], i)
        if i in (9, 10):
            bolt(d, [(52, 2), (48, 8), (53, 12)], i)
        frames.append(img)
    for i, reach in enumerate((5, 13, 27)):                        # the strike
        img = field(12 + i); great_bolt(ImageDraw.Draw(img), reach, 3); frames.append(img)
    for i, (glow, shake) in enumerate(((0.45, 2), (0.0, -2), (0.3, 2), (0.0, -1), (0.0, 1), (0.0, 0))):
        img = field(15 + i, glow); d = ImageDraw.Draw(img)
        great_bolt(d, 27, 3 + i)
        r = 4 + i * 5
        d.arc([25 - r, 27 - r // 2, 25 + r, 27 + r // 2], 180, 360, fill=GOLD)
        for k in range(8):
            a = math.pi * (1 + k / 7)
            d.line([(25 + math.cos(a) * r * 0.6, 27 + math.sin(a) * r * 0.4), (25 + math.cos(a) * r, 27 + math.sin(a) * r * 0.7)], fill=WHITE)
        out = kit.canvas(); out.paste(img, (shake, 0)); frames.append(out)

    # from the bottom middle, both ways round the panel, meeting at the top
    left = [(25, 30), (1, 30), (1, 1), (32, 1)]
    right = [(25, 30), (62, 30), (62, 1), (32, 1)]
    def along(path, t):
        """The point a fraction t along a path."""
        total = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
        want, out = total * t, [path[0]]
        for a, b in zip(path, path[1:]):
            n = math.dist(a, b)
            if want <= n:
                out.append((a[0] + (b[0] - a[0]) * want / n, a[1] + (b[1] - a[1]) * want / n)); break
            out.append(b); want -= n
        return out

    for i in range(11):                                            # it races round the edges
        t = (i + 1) / 11
        img = Image.blend(field(21 + i), kit.canvas(), 0.55 * t); d = ImageDraw.Draw(img)
        for n, path in enumerate((left, right)):
            run = along(path, t)
            bolt(d, run, i * 7 + n, core=ICE, edge=BLUE)
            hx, hy = run[-1]
            d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=WHITE, outline=GOLD)
        frames.append(img)
    ring = [(1, 1), (62, 1), (62, 30), (1, 30), (1, 1)]
    for i in range(6):                                             # the frame is live, and arcs leap inward
        img = kit.canvas(DEEP); d = ImageDraw.Draw(img)
        bolt(d, ring, 100 + i, core=WHITE, edge=GOLD if i % 2 else BLUE)
        rng = random.Random(40 + i)
        for k in range(3 + i * 2):
            a = rng.choice(((rng.randrange(W), 1), (rng.randrange(W), 30), (1, rng.randrange(H)), (62, rng.randrange(H))))
            t = 0.3 + i * 0.14
            bolt(d, [a, (a[0] + (32 - a[0]) * t, a[1] + (16 - a[1]) * t)], i * 31 + k, core=ICE, edge=BLUE)
        frames.append(img)
    charged = frames[-1]
    frames.append(kit.canvas((70, 110, 135)))

    lift = shared
    for i in range(8):                                             # the flash leaves the trophy, still crackling round the edge
        img = lift[i].copy()
        if i < 3:
            img = Image.blend(img, kit.canvas(ICE), 0.3 - i * 0.1)
        d = ImageDraw.Draw(img)
        if i < 6:
            bolt(d, ring, 200 + i, core=ICE if i % 2 else WHITE, edge=BLUE)
        frames.append(img)
    frames += lift[8:]
    return frames
