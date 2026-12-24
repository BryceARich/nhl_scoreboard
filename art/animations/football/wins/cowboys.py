"""The Cowboys' win: a mounted cowboy spins a lasso and hauls the trophy into view, then the trophy lift (C1-111)."""

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kit
from kit import W, H

NAVY, SILVER, WHITE, BLACK = (0, 34, 68), (175, 188, 195), (255, 255, 255), (0, 0, 0)
COAT, FAR, MANE, HOOF = (170, 90, 40), (105, 52, 24), (45, 25, 15), (60, 42, 35)
SKIN, SHIRT, JEANS, ROPE, HAT = (210, 145, 100), (30, 80, 170), (60, 100, 150), (235, 200, 120), (240, 235, 225)


def sin(x):
    """math.sin, rounded so every machine draws the same pixels."""
    return round(math.sin(x), 9)


def cos(x):
    """math.cos, rounded so every machine draws the same pixels."""
    return round(math.cos(x), 9)

def range_land(tick):
    """The open range at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(27):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 26) for a, b in zip((2, 10, 40), (60, 95, 150))))
    rng = random.Random(11)
    for _ in range(18):
        d.point((rng.randrange(W), rng.randrange(13)), fill=SILVER)
    d.polygon([(34, 27), (40, 19), (52, 19), (56, 27)], fill=(30, 35, 70))        # a mesa
    d.polygon([(52, 27), (57, 22), (63, 22), (66, 27)], fill=(22, 28, 58))
    d.rectangle([0, 27, W - 1, H - 1], fill=(95, 60, 35))
    d.line([(0, 27), (W - 1, 27)], fill=(160, 115, 65))
    for k in range(18):
        x = (rng.randrange(W) - tick * 3) % W
        d.point((x, rng.randrange(28, H)), fill=(160, 115, 65))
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
        sw, up = sin(phase + off), max(0, cos(phase + off))
        pose[knee] = (pose[knee][0] + sw * 3, pose[knee][1] - up * 1.5)
        pose[knee + 1] = (pose[knee + 1][0] + sw * 6, pose[knee + 1][1] - up * 4)
    return tuple(pose)

def cowboy(d, x, y, hand, swing=0.0):
    """Seated at (x, y), side on, with his rope arm ending at `hand`."""
    d.polygon([(x - 5, y + 1), (x - 4, y - 2), (x - 2, y), (x + 4, y), (x + 6, y - 2), (x + 7, y + 1)], fill=(75, 35, 18))   # saddle
    d.line([(x - 4, y + 1), (x + 6, y + 1)], fill=SILVER)
    knee = (x + 5 + swing, y + 3)
    heel = (x + 4 + round(swing * 3), y + 8 - round(abs(swing)))                      # the leg swings with the stride
    for color, width in (((15, 8, 8), 4), ((95, 150, 225), 2)):
        d.line([(x, y - 1), knee, heel], fill=color, width=width, joint="curve")
    d.line([heel, (heel[0] + 3, heel[1])], fill=(225, 190, 140), width=2)             # tan boot
    d.polygon([(x - 2, y), (x + 3, y), (x + 3, y - 7), (x - 1, y - 7)], fill=SHIRT)
    d.line([(x - 2, y - 1), (x + 3, y - 1)], fill=SILVER)
    d.ellipse([x - 1, y - 11, x + 3, y - 7], fill=SKIN)
    d.line([(x - 4, y - 11), (x + 6, y - 11)], fill=HAT, width=1)                     # wide brim
    d.polygon([(x - 1, y - 11), (x - 1, y - 13), (x + 1, y - 14), (x + 3, y - 13), (x + 3, y - 11)], fill=HAT)
    d.line([(x + 3, y - 3), (x + 9, y - 3)], fill=SKIN)                               # rein hand
    d.line([(x, y - 6), hand], fill=SHIRT, width=2)
    d.point(hand, fill=SKIN)

def mounted(i, x, hand_off, pose=None, moving=True):
    """The cowboy on horseback in one pose."""
    bob = round(abs(sin(i * 0.95)) * 2) if moving else 0
    img = range_land(i if moving else 40)
    pose = list(pose or gallop(i * 1.2))
    pose[0], pose[1], pose[2] = (-9, 16), (7, 16), (15, 10)
    layer = kit.canvas()
    bronco(layer, x, tuple(pose), lift=bob)
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((20, 8, 8), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    seat = (x - 4, 13 - bob)
    hand = (seat[0] + hand_off[0], seat[1] + hand_off[1])
    cowboy(d, seat[0], seat[1], hand, sin(i * 1.2) if moving else 0.8)
    if moving:
        puff(d, x - 16, 30, 7, 5, i)
    return img, hand

def loop(d, c, rx, ry, turn=0.0):
    """The lasso loop, turned by `turn`."""
    d.ellipse([c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry], outline=ROPE, width=1)
    a = turn
    d.point((c[0] + cos(a) * rx, c[1] + sin(a) * ry), fill=WHITE)


def scene(team, lift):
    """The whole Cowboys win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(30):                                          # rides in, the loop going round overhead
        x = -18 + 38 * min(1.0, (i + 1) / 16)
        moving = i < 20
        a = i * 1.35
        off = (round(-1 + cos(a) * 2), round(-11 + sin(a)))
        img, hand = mounted(i, x, off, STAND if not moving else None, moving)
        d = ImageDraw.Draw(img)
        grow = min(1.0, (i + 1) / 10)
        c = (hand[0] + cos(a) * 6 * grow, max(3, hand[1] - 1) + sin(a) * 1.5)
        d.line([hand, (c[0] - cos(a) * 9 * grow, c[1] - sin(a) * 2)], fill=ROPE)
        loop(d, c, 4 + 8 * grow, 1 + 2 * grow, a)
        frames.append(img)
    for i, (cx, cy, rx, ry) in enumerate(((30, 4, 11, 4), (40, 6, 9, 5), (50, 10, 8, 6), (58, 14, 7, 8), (64, 16, 7, 9))):   # the throw
        img, hand = mounted(30 + i, 20, (6, -8), STAND, False)
        d = ImageDraw.Draw(img)
        d.line([hand, ((hand[0] + cx) / 2, min(hand[1], cy) - 3), (cx - rx, cy)], fill=ROPE, joint="curve")
        loop(d, (cx, cy), rx, ry, i)
        frames.append(img)
    for i in range(3):                                           # caught: the rope snaps tight
        img, hand = mounted(35 + i, 20, (4 - i, -6), STAND, False)
        d = ImageDraw.Draw(img)
        d.line([hand, (W - 1, 14 + (i % 2))], fill=ROPE)
        frames.append(img)
    last, hand = mounted(38, 20, (0, -5), STAND, False)

    lift = shared
    for i, edge in enumerate((61, 58, 53, 47, 40, 32, 24, 16, 9, 3, 0)):      # and hauls the next card across
        img = last.copy()
        img = ImageChops.offset(img, 0, 0)
        old = kit.canvas(); old.paste(last, (edge - W, 0))
        img = old
        img.paste(lift[i], (edge, 0))
        d = ImageDraw.Draw(img)
        d.line([(edge, 0), (edge, H)], fill=SILVER, width=1)
        hx = hand[0] + edge - W
        loop(d, (edge + 2, 14), 2, 3)
        d.line([(max(0, hx), hand[1] if hx >= 0 else 9), (edge, 14)], fill=ROPE)
        frames.append(img)
    frames += lift[11:]
    return frames
