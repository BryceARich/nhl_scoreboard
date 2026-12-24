"""The Chiefs' win: a rider on horseback draws a bow and fires; we close in on the arrowhead as it crosses the panel, then the trophy lift (C1-108)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/chiefs"]
RED, GOLD, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
COAT, FAR, MANE, HOOF = (230, 222, 205), (150, 140, 125), (50, 28, 18), (60, 42, 35)
SKIN, HAIR, HIDE, WOOD = (185, 115, 70), (20, 12, 12), (215, 165, 100), (200, 140, 60)


def plains(tick, speed=1):
    """The plains rushing by at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(27):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 26) for a, b in zip((55, 0, 20), (230, 75, 30))))
    d.ellipse([40, 12, 62, 34], fill=GOLD)
    d.rectangle([0, 27, W - 1, H - 1], fill=(70, 35, 20))
    d.line([(0, 27), (W - 1, 27)], fill=(150, 90, 35))
    rng = random.Random(3)
    for k in range(26):                                    # grass streaming by
        x, y = (rng.randrange(W) - tick * speed * 3) % W, rng.randrange(28, H)
        d.line([(x, y), (x, y - 1 - k % 2)], fill=(185, 120, 40))
    return img

# Side-on poses, facing right: rump, chest, head, two hind (knee, hoof), two fore (knee, hoof), tail tip.
STAND = ((-9, 18), (7, 18), (13, 9), (-12, 24), (-11, 29), (-6, 24), (-5, 29), (8, 24), (9, 29), (13, 24), (14, 29), (-17, 23))
REAR = ((-7, 21), (3, 13), (7, 5), (-4, 25), (-9, 29), (-9, 26), (-13, 29), (11, 12), (11, 19), (12, 17), (8, 22), (-15, 27))
GATHER = ((-8, 15), (7, 20), (15, 21), (-5, 21), (-10, 25), (-1, 23), (-5, 28), (8, 25), (8, 29), (13, 24), (14, 29), (-16, 8))
BUCK = ((-8, 12), (7, 19), (14, 23), (-15, 11), (-21, 5), (-13, 17), (-22, 15), (8, 25), (7, 29), (13, 24), (14, 29), (-10, 2))
KICK = ((-8, 13), (7, 20), (14, 23), (-15, 9), (-23, 8), (-15, 17), (-23, 17), (8, 25), (7, 29), (13, 25), (14, 29), (-8, 2))

def blend(a, b, t):
    """The color a fraction t of the way from a to b."""
    return tuple((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b))

def bronco(img, x, pose, lift=0):
    """Our own bronco: an orange horse with a blue mane and tail."""
    d = ImageDraw.Draw(img)
    rump, chest, head, k1, h1, k2, h2, k3, h3, k4, h4, tail = [(x + px, py - lift) for px, py in pose]
    def leg(hip, knee, hoof, color):
        """One jointed leg."""
        d.line([hip, knee], fill=color, width=3); d.line([knee, hoof], fill=color, width=2)
        d.rectangle([hoof[0] - 1, hoof[1] - 1, hoof[0] + 1, hoof[1]], fill=HOOF)
    leg(rump, k2, h2, FAR); leg(chest, k4, h4, FAR)
    mid = ((rump[0] + tail[0]) / 2 - 3, (rump[1] + tail[1]) / 2 - 2)
    d.line([(rump[0] - 3, rump[1] - 2), mid, tail], fill=MANE, width=3, joint="curve")
    d.ellipse([rump[0] - 4, rump[1] - 4, rump[0] + 4, rump[1] + 4], fill=COAT)
    d.ellipse([chest[0] - 4, chest[1] - 4, chest[0] + 4, chest[1] + 4], fill=COAT)
    dx, dy = chest[0] - rump[0], chest[1] - rump[1]
    n = math.hypot(dx, dy); nx, ny = dy / n * 3.6, -dx / n * 3.6
    d.polygon([(rump[0] + nx, rump[1] + ny), (chest[0] + nx, chest[1] + ny), (chest[0] - nx, chest[1] - ny), (rump[0] - nx, rump[1] - ny)], fill=COAT)
    d.polygon([(chest[0] - 4, chest[1] - 3), (chest[0] + 3, chest[1] + 3), (head[0] + 1, head[1] + 3), (head[0] - 3, head[1] - 1)], fill=COAT)
    hx, hy = head
    d.polygon([(hx - 3, hy - 2), (hx + 2, hy - 2), (hx + 7, hy + 3), (hx + 5, hy + 5), (hx - 1, hy + 3)], fill=COAT)
    for ex in (hx - 2, hx + 1):
        d.polygon([(ex - 1, hy - 2), (ex, hy - 5), (ex + 1, hy - 2)], fill=COAT)
    d.line([(chest[0] - 4, chest[1] - 5), (hx - 3, hy - 3)], fill=MANE, width=3)
    d.point((hx + 1, hy), fill=WHITE); d.point((hx + 5, hy + 3), fill=BLACK)
    leg(rump, k1, h1, COAT); leg(chest, k3, h3, COAT)

def rider(d, x, y, draw=0.0, loosed=False):
    """A mounted archer, side on, seated at (x, y). draw 0..1 pulls the string back to the cheek."""
    d.line([(x, y - 1), (x + 4, y + 2), (x + 3, y + 7)], fill=HIDE, width=2)            # leg down the flank
    d.polygon([(x - 2, y), (x + 3, y), (x + 3, y - 7), (x - 1, y - 7)], fill=HIDE)      # tunic
    d.line([(x - 1, y - 6), (x + 2, y - 2)], fill=RED)
    d.line([(x - 4, y - 8), (x - 1, y - 2)], fill=(120, 70, 30), width=2)               # quiver
    for k in (0, 2):
        d.point((x - 5 + k, y - 9 - k // 2), fill=WHITE)
    d.ellipse([x - 1, y - 12, x + 3, y - 8], fill=SKIN)
    d.pieslice([x - 2, y - 13, x + 3, y - 8], 130, 340, fill=HAIR)
    d.line([(x - 2, y - 11), (x - 4, y - 6)], fill=HAIR, width=2)                       # hair streaming back
    bx, by = x + 11, y - 6
    d.arc([bx - 7, by - 8, bx + 1, by + 8], 285, 75, fill=WOOD, width=1)                # the bow
    top, bottom = (bx - 2, by - 8), (bx - 2, by + 8)
    nock = (bx - 2 - 8 * draw, by)
    d.line([top, nock, bottom], fill=WHITE)
    d.line([(x + 1, y - 6), (bx, by)], fill=SKIN, width=1)                              # bow arm
    if not loosed:
        d.line([(x + 2, y - 5), (nock[0] - 1, by + 1), nock], fill=SKIN)                # string arm
        d.line([nock, (nock[0] + 14, by)], fill=GOLD)
        d.polygon([(nock[0] + 14, by - 2), (nock[0] + 17, by), (nock[0] + 14, by + 2)], fill=WHITE)
    else:
        d.line([(x + 2, y - 5), (x - 2, by - 1)], fill=SKIN)

def puff(d, x, y, n, spread, seed):
    """A puff of n specks around (x, y)."""
    rng = random.Random(seed)
    for _ in range(n):
        px, py, r = x + rng.uniform(-spread, spread), y - rng.uniform(0, spread * 0.7), rng.uniform(0.5, 2)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(190, 120, 60))

def gallop(phase):
    """Where the legs are at this point of the gallop."""
    pose = list(STAND)
    for knee, off in ((3, 0.0), (5, 0.9), (7, 2.4), (9, 3.3)):
        sw, up = math.sin(phase + off), max(0, math.cos(phase + off))
        pose[knee] = (pose[knee][0] + sw * 3, pose[knee][1] - up * 1.5)
        pose[knee + 1] = (pose[knee + 1][0] + sw * 6, pose[knee + 1][1] - up * 4)
    return tuple(pose)


def scene(team, lift):
    """The whole Chiefs win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    def stage(x, i, draw=0.0, loosed=False):
        """The rider at x, drawing the bow or with the arrow loosed."""
        bob = round(abs(math.sin(i * 0.95)) * 2)
        img = plains(i)
        pose = list(gallop(i * 1.2))
        pose[0], pose[1] = (-9, 16), (7, 16)                   # body carried high on long legs
        pose[2] = (15, 10)                                      # head forward, under the line of the arrow
        layer = kit.canvas()
        bronco(layer, x, tuple(pose), lift=bob)
        d = ImageDraw.Draw(layer)
        mask = layer.convert("L").point(lambda v: 255 if v else 0)
        img.paste((25, 6, 6), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)
        d = ImageDraw.Draw(img)
        rider(d, x - 6, 13 - bob, draw, loosed)
        puff(d, x - 16, 30, 7, 5, i)
        return img

    for i in range(12):                                       # rides in
        frames.append(stage(-20 + 44 * (i + 1) / 12, i))
    for i, draw in enumerate((0.15, 0.35, 0.6, 0.85, 1.0, 1.0, 1.0, 1.0)):     # draws
        frames.append(stage(24, 12 + i, draw))
    for i in range(4):                                        # looses
        img = stage(24, 20 + i, 0.0, True)
        d = ImageDraw.Draw(img)
        ax = 40 + i * 9
        d.line([(ax - 12, 7), (ax, 7)], fill=GOLD)
        d.polygon([(ax, 5), (ax + 3, 7), (ax, 9)], fill=WHITE)
        for k in range(3):
            d.line([(ax - 22 - k * 3, 6 + k), (ax - 15 - k * 2, 6 + k)], fill=WHITE)
        frames.append(img)

    def arrow(d, tip, s, fletch=False):
        """A stone arrowhead side on, its point at x = tip, sinew-lashed to the shaft. s = 1 fills the panel."""
        cy = 16
        at = lambda u, v: (tip - u * s, cy + v * s)
        d.rectangle([tip - 140 * s, cy - 3 * s, tip - 30 * s, cy + 3 * s], fill=WOOD)
        d.line([at(140, -1.5), at(32, -1.5)], fill=GOLD)
        if fletch:
            for way in (-1, 1):
                d.polygon([at(100, way * 3), at(118, way * 12), at(136, way * 12), at(124, way * 3)], fill=RED, outline=WHITE)
        head = [(0, 0), (10, -5), (13, -4), (18, -10), (22, -9), (28, -13), (30, -6), (27, -4), (34, -3),
                (34, 3), (27, 4), (30, 6), (28, 13), (22, 9), (18, 10), (13, 4), (10, 5)]
        d.polygon([at(u, v) for u, v in head], fill=(135, 140, 160), outline=WHITE)
        d.line([at(1, 0), at(27, 0)], fill=(215, 220, 235))
        for u, v in ((9, -3), (17, -6), (23, -8), (13, 2), (21, 6), (26, 9), (26, -3)):          # flaked facets
            d.line([at(u, v), at(u + 3, v + 2)], fill=(85, 90, 115))
        for u in (29, 32, 35):                                                                   # lashing
            d.line([at(u - 1.5, -4), at(u + 1.5, 4)], fill=GOLD, width=max(1, round(1.2 * s)))

    def rushing(i):
        """Speed lines behind the flying arrow."""
        img = kit.canvas(); d = ImageDraw.Draw(img)
        for y in range(H):
            d.line([(0, y), (W - 1, y)], fill=(90, 4, 24))
        rng = random.Random(i)
        for _ in range(14):
            x, y, n = rng.randrange(W), rng.randrange(H), rng.randrange(6, 20)
            d.line([(x, y), (x + n, y)], fill=rng.choice((GOLD, RED, (170, 40, 30))))
        return img

    for i, (tip, s) in enumerate(((34, 0.35), (40, 0.55), (46, 0.8), (51, 1.0), (52, 1.15), (53, 1.2), (52, 1.2), (53, 1.2), (52, 1.2))):   # we close in
        img = rushing(i); arrow(ImageDraw.Draw(img), tip, s); frames.append(img)
    last = frames[-1]

    lift_frames = shared
    for i, tip in enumerate((58, 68, 82, 100, 120, 142, 164, 186, 210)):    # it drives across, and the trophy follows it
        img = rushing(20 + i)
        wipe = max(0, min(W, tip - 137))                                     # behind the fletching
        arrow(ImageDraw.Draw(img), tip, 1.0, fletch=True)
        if wipe:
            img.paste(lift_frames[i].crop((0, 0, wipe, H)), (0, 0))
            ImageDraw.Draw(img).line([(wipe, 0), (wipe, H)], fill=GOLD)
        frames.append(img)
    frames += lift_frames[8:]
    return frames
