"""The Bengals' win: a tiger prowls up, roars and claws three diagonal stripes down the panel, then the trophy lift (C1-100)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/bengals"][0]
ORANGE, WHITE, BLACK = MAIN, (255, 255, 255), (0, 0, 0)
DEEP, EYE, PINK, DARKRED = (170, 45, 5), (200, 255, 40), (255, 110, 130), (120, 10, 20)

def grass(img, tick, part=0.0, front=False):
    """Tall swaying grass; the front blades lean apart as `part` goes to 1, where the tiger comes through."""
    d = ImageDraw.Draw(img)
    rng = random.Random(5 if front else 3)
    for x in range(1 if front else 0, W, 3 if front else 2):
        h = rng.randrange(3, 8) if front else rng.randrange(3, 11)
        near = max(0.0, 1 - abs(x - 32) / 22)
        lean = math.copysign(near * part * 7, x - 32) if front else 0
        h = h * (1 - 0.55 * near * part) if front else h
        sway = math.sin(tick * 0.4 + x)
        d.line([(x, H), (x + sway + lean, H - h)], fill=(40, 135 + rng.randrange(40), 45) if front else (20, 80, 35))

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((2, 10, 14), (10, 50, 30))))
    grass(img, tick)
    return img

def body(d, cx, cy, s, step=0.0, swing_leg=False):
    """A body seen from the front: shoulders, chest and two straight front legs."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, fill: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)
    oval(0, 10, 11, 7, ORANGE)                                                                         # shoulders
    for side in (-1, 1):
        for y in (7, 10.5):
            d.polygon(at([(side * 13, y - 1), (side * 7, y + 0.5), (side * 12, y + 1.5)]), fill=BLACK)
    oval(0, 11, 4.5, 6, WHITE)                                                                         # chest
    for side in (-1, 1):
        if side > 0 and swing_leg:
            continue
        lift = max(0.0, step * side) * 3
        x = side * 5.5
        d.polygon(at([(x - 3, 11), (x + 3, 11), (x + 2.6, 25 - lift), (x - 2.6, 25 - lift)]), fill=ORANGE, outline=BLACK)
        for y in (16, 20):
            d.line(at([(x + side * 3, y - lift), (x, y + 1 - lift)]), fill=BLACK)
        oval(x + side * 0.6, 25.5 - lift, 4, 2.3, WHITE)
        for k in (-1.3, 1.3):
            d.line(at([(x + side * 0.6 + k, 25 - lift), (x + side * 0.6 + k, 27.5 - lift)]), fill=(120, 90, 80))

def tiger(d, cx, cy, s, roar=0.0):
    """Our own tiger head, front on; s=1 is about 24 px wide. roar 0..1 opens the mouth."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, fill: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)
    for side in (-1, 1):
        oval(side * 8.5, -8.5, 4, 4, ORANGE); oval(side * 8.5, -8.5, 2, 2, WHITE)
    oval(0, 0, 12, 10.5, ORANGE)
    for side in (-1, 1):
        d.polygon(at([(side * 12, -1), (side * 14, 6), (side * 7, 8), (side * 8, 3)]), fill=WHITE)       # cheek ruffs
        for pts in ([(13, -3), (6, -1), (12, -0.5)], [(13, 3), (7, 3.5), (12, 5)], [(9, -8), (5, -5), (10, -5)]):
            d.polygon(at([(side * x, y) for x, y in pts]), fill=BLACK)
        d.polygon(at([(side * 1.2, -10.5), (side * 3.6, -10), (side * 1.6, -5)]), fill=BLACK)            # brow stripes
        oval(side * 5, -3.6, 2.8, 1.9, WHITE)
        d.polygon(at([(side * 2.5, -3.5), (side * 7.5, -4.8), (side * 6.5, -1.8), (side * 3.5, -1.5)]), fill=EYE)
        d.line(at([(side * 4.8, -3.8), (side * 4.8, -2)]), fill=BLACK, width=max(1, round(s * 0.8)))
    d.line(at([(0, -10), (0, -6)]), fill=BLACK, width=max(1, round(s)))
    open_ = roar * 6
    oval(0, 6 + open_ * 0.5, 6.5, 3.5 + open_ * 0.5, WHITE)
    d.polygon(at([(-2.6, 0.5), (2.6, 0.5), (0, 3.5)]), fill=PINK)                                        # nose
    if roar:
        oval(0, 6.5 + open_ * 0.6, 4.6, 1 + open_ * 0.55, DARKRED)
        oval(0, 7.5 + open_, 2.6, open_ * 0.25, PINK)
        for side in (-1, 1):
            d.polygon(at([(side * 4, 5.5), (side * 2, 5.5), (side * 3, 9)]), fill=WHITE)                 # fangs
            d.polygon(at([(side * 3.2, 8 + open_), (side * 1.6, 8 + open_), (side * 2.4, 5.5 + open_)]), fill=WHITE)
    else:
        d.line(at([(0, 3.5), (0, 6)]), fill=BLACK)
        d.line(at([(-3.5, 7), (0, 6), (3.5, 7)]), fill=BLACK)
    for side in (-1, 1):
        for y in (4.5, 6.5):
            d.line(at([(side * 6, y), (side * 13, y - 0.5 + (y - 5))]), fill=(235, 235, 235))            # whiskers

def pose(tick, x, y, s, roar, step=0.0, part=1.0, swing=False):
    """The tiger at (x, y), scaled by s, roaring, stepping or swiping."""
    img = backdrop(tick); d = ImageDraw.Draw(img)
    body(d, x, y - 3 * s, s * 0.95, step, swing)
    tiger(d, x, y - 3 * s, s * 0.73, roar)
    grass(img, tick, part, front=True)
    return img


def scene(team, lift):
    """The whole Bengals win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(6):                                       # two eyes behind the grass
        img = backdrop(i); d = ImageDraw.Draw(img)
        for side in (-1, 1):
            if i != 3:
                d.line([(32 + side * 4 - 1, 19), (32 + side * 4 + 1, 19)], fill=EYE)
        grass(img, i, 0, front=True)
        frames.append(img)
    for i in range(16):                                      # it walks forward through the grass
        t = (i + 1) / 16
        step = math.sin(i * 0.95)
        frames.append(pose(6 + i, 32 + step * 1.5 * (1 - t), 18 - 7 * t + abs(step), 0.4 + 0.55 * t, 0, step * (1 - t * 0.5), min(1, t * 1.4)))
    for i in range(10):                                      # the roar
        r = min(1, (i + 1) / 3)
        frames.append(pose(22 + i, 32 + ((i % 2) * 2 - 1 if i > 1 else 0), 11, 0.95 + 0.05 * r, r))

    A, B = (50, -4), (14, 34)                                # the swipe runs from upper right to lower left
    CUTS = (-11, 0, 11)

    def tip(off, u):
        """Where a claw tip is, u of the way through a swipe."""
        return (A[0] + off + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u)

    def slash(d, off, u, width, color):
        """One claw slash, u of the way drawn."""
        d.line([tip(off, 0), tip(off, u)], fill=color, width=width)

    def paw(d, cx, cy, leg_from):
        """A big raised paw, claws out toward the lower left, on a striped foreleg."""
        d.line([leg_from, (cx + 4, cy - 2)], fill=ORANGE, width=9)
        mx, my = (leg_from[0] + cx) / 2, (leg_from[1] + cy) / 2
        d.line([(mx - 2, my - 3), (mx + 4, my + 1)], fill=BLACK, width=2)
        d.ellipse([cx - 10, cy - 8, cx + 10, cy + 6], fill=ORANGE, outline=BLACK)
        for off, dy in zip(CUTS, (-1, 2, -1)):
            x, y = cx + off * 0.75 - 2, cy + 4 + dy
            d.ellipse([x - 3, y - 3, x + 3, y + 2], fill=WHITE, outline=(120, 90, 80))
            d.polygon([(x - 1, y), (x - 5, y + 6), (x + 1, y + 2)], fill=WHITE)

    for i, (px, py) in enumerate(((50, 26), (54, 17), (55, 9), (54, 5), (54, 5))):  # the paw rises
        img = pose(32 + i, 30, 12, 0.95, 1, swing=True)
        paw(ImageDraw.Draw(img), px, py, (42, 27))
        frames.append(img)
    for i, u in enumerate((0.25, 0.55, 0.85, 1.15)):         # the swipe, scratches trailing its claws
        img = pose(37 + i, 29, 13, 0.95, 1, swing=True); d = ImageDraw.Draw(img)
        for off in CUTS:
            slash(d, off, min(1, u), 5, ORANGE); slash(d, off, min(1, u), 3, WHITE)
        cx, cy = tip(0, u)
        paw(d, cx + 3, cy - 6, (42 + (i * 1), 22 + i * 3))
        frames.append(img)
    torn = pose(41, 30, 12, 0.95, 1)
    d = ImageDraw.Draw(torn)
    for off in CUTS:
        slash(d, off, 1, 5, ORANGE); slash(d, off, 1, 3, WHITE)
    frames += [torn] * 3

    lift = shared
    for i in range(11):                                      # the stripes widen until the panel is gone
        img = torn.copy(); t = (i + 1) / 11
        mask = Image.new("L", (W, H), 0); m = ImageDraw.Draw(mask)
        edge = Image.new("L", (W, H), 0); e = ImageDraw.Draw(edge)
        for off in CUTS:
            slash(m, off, 1, round(1 + 24 * t ** 1.4), 255)
            slash(e, off, 1, round(4 + 27 * t ** 1.4), 255)
        img.paste(ORANGE, (0, 0), edge)
        img.paste(lift[i], (0, 0), mask)
        frames.append(img)
    frames += lift[11:]
    return frames
