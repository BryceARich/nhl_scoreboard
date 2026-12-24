"""The 49ers' win: a gold miner strikes the screen with a pickaxe until it shatters in a burst of gold, then the trophy lift (C1-124)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import W, H

RED, GOLD, BRIGHT, WHITE, BLACK = (185, 25, 30), (215, 170, 50), (255, 215, 70), (255, 255, 255), (0, 0, 0)
SKIN, BEARD, DENIM, DARKDENIM, WOOD, IRON = (215, 150, 110), (190, 185, 180), (70, 100, 170), (45, 65, 115), (150, 95, 45), (175, 185, 200)


def mine(tick):
    """Inside the diggings: rock walls shot with gold, timber props and a lantern."""
    img = kit.canvas((34, 20, 16)); d = ImageDraw.Draw(img)
    rng = random.Random(6)
    for _ in range(90):
        x, y = rng.randrange(W), rng.randrange(27)
        d.ellipse([x, y, x + rng.randrange(2, 6), y + rng.randrange(1, 4)], fill=rng.choice(((48, 30, 22), (24, 14, 12), (58, 36, 26))))
    for k in range(14):
        x, y = rng.randrange(W), rng.randrange(3, 25)
        d.point((x, y), fill=BRIGHT if (tick + k) % 7 == 0 else (130, 100, 30))
    for x in (2, 56):
        d.rectangle([x, 2, x + 4, 28], fill=(85, 52, 26))
    d.rectangle([0, 0, W - 1, 3], fill=(100, 62, 30))
    d.line([(52, 4), (52, 8)], fill=IRON)
    d.rectangle([50, 9, 54, 13], fill=(255, 190, 60), outline=IRON)
    d.rectangle([0, 29, W - 1, H - 1], fill=(62, 40, 26))
    return img

def stamp(img, layer):
    """Paste a transparent layer onto img."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((8, 3, 2), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def miner(img, x, pick=-100.0, step=None, lean=0.0):
    """Our own forty-niner, side on, facing right, hips at (x, 22). pick: the handle's angle in degrees,
    0 level ahead, -90 straight up, -150 back over his shoulder."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    y = 22
    for off, color in ((math.pi, DARKDENIM), (0.0, DENIM)):
        sw = math.sin(step + off) if step is not None else (-0.8 if off else 0.8)
        up = max(0.0, math.cos(step + off)) * 2 if step is not None else 0
        foot = (x + sw * 5, y + 8 - up)
        d.line([(x, y), (x + sw * 3 + 1, y + 4 - up * 0.6), foot], fill=color, width=3, joint="curve")
        d.line([foot, (foot[0] + 3, foot[1])], fill=(110, 70, 40), width=2)
    chest = (x + lean * 4, y - 9 + abs(lean))
    d.line([(x, y), chest], fill=RED, width=7)                                     # red flannel
    d.line([(x - 2, y), (chest[0] - 2, chest[1])], fill=DARKDENIM)                 # suspender
    d.line([(x - 3, y), (x + 3, y)], fill=(60, 35, 20), width=2)
    hx, hy = chest[0] + 1 + lean * 1.5, chest[1] - 4 + lean
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=SKIN)
    d.polygon([(hx - 2, hy + 1), (hx + 4, hy + 1), (hx + 4, hy + 5), (hx + 1, hy + 7), (hx - 1, hy + 3)], fill=BEARD)
    d.polygon([(hx - 6, hy - 2), (hx + 7, hy - 2), (hx + 4, hy - 3), (hx + 3, hy - 7), (hx - 2, hy - 6), (hx - 3, hy - 3)], fill=(150, 105, 55))   # slouch hat
    d.line([(hx - 2, hy - 3), (hx + 3, hy - 3)], fill=GOLD)
    d.point((hx + 2, hy), fill=BLACK)
    a = math.radians(pick)
    shoulder = (chest[0] + 1, chest[1] + 1)
    hand = (shoulder[0] + math.cos(a) * 6, shoulder[1] + math.sin(a) * 6 + 2)
    head = (hand[0] + math.cos(a) * 9, hand[1] + math.sin(a) * 9)
    d.line([(hand[0] - math.cos(a) * 3, hand[1] - math.sin(a) * 3), head], fill=WOOD, width=2)
    nx, ny = -math.sin(a), math.cos(a)                                             # the curved iron head
    pts = [(head[0] + nx * k - math.cos(a) * abs(k) * 0.35, head[1] + ny * k - math.sin(a) * abs(k) * 0.35) for k in (-7, -4, 0, 4, 7)]
    d.line(pts, fill=IRON, width=2, joint="curve")
    d.point(pts[0], fill=WHITE); d.point(pts[-1], fill=WHITE)
    d.line([shoulder, ((shoulder[0] + hand[0]) / 2 - 1, (shoulder[1] + hand[1]) / 2 + 2), hand], fill=(215, 50, 50), width=3)
    d.ellipse([hand[0] - 1.5, hand[1] - 1.5, hand[0] + 1.5, hand[1] + 1.5], fill=SKIN)
    stamp(img, layer)

HIT = (43, 19)                                                 # where the point meets the glass
rng = random.Random(11)
seeds = [HIT] + [(HIT[0] + math.cos(k * math.tau / 7) * 10, HIT[1] + math.sin(k * math.tau / 7) * 8) for k in range(7)]
seeds += [(x + rng.uniform(-4, 4), y + rng.uniform(-3, 3)) for x in (5, 20, 34, 56) for y in (3, 16, 29)]
cell = {(x, y): min(range(len(seeds)), key=lambda n: (x - seeds[n][0]) ** 2 + (y - seeds[n][1]) ** 2) for x in range(W) for y in range(H)}
edges = [p for p, n in cell.items() if cell.get((p[0] + 1, p[1]), n) != n or cell.get((p[0], p[1] + 1), n) != n]

SEEDED = rng.getstate()                                       # so every drawing scatters the same

def cracks(d, reach):
    """Cracks in the glass out to `reach` pixels."""
    for x, y in edges:
        if math.hypot(x - HIT[0], y - HIT[1]) < reach:
            d.point((x, y), fill=WHITE)

def flecks(d, t, n, seed, speed=1.0):
    """n gold flecks flying from the strike at time t."""
    r = random.Random(seed)
    for _ in range(n):
        a, v = r.uniform(0, math.tau), r.uniform(1.5, 5) * speed
        x = HIT[0] + math.cos(a) * v * t
        y = HIT[1] + math.sin(a) * v * t + 0.35 * t * t
        c = r.choice((BRIGHT, BRIGHT, GOLD, WHITE))
        d.rectangle([x, y, x + 1, y + 1], fill=c)


def scene(team, lift):
    """The whole 49ers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    rng.setstate(SEEDED)
    frames = []
    for i in range(10):                                            # he tramps in, pick on his shoulder
        img = mine(i); miner(img, -8 + i * 3.6, pick=-135, step=i * 1.2); frames.append(img)
    def swing(t, angle, lean, reach, burst=None, shake=0):
        """One frame of the pick swinging at time t."""
        img = mine(t); miner(img, 26, pick=angle, lean=lean); d = ImageDraw.Draw(img)
        cracks(d, reach)
        if burst is not None:
            flecks(d, burst + 1, 26, 40 + int(reach))
            if burst == 0:
                d.polygon([(HIT[0] + (10 - (k % 2) * 7) * math.cos(k * math.tau / 12), HIT[1] + (10 - (k % 2) * 7) * math.sin(k * math.tau / 12)) for k in range(12)], fill=BRIGHT)
        out = kit.canvas(); out.paste(img, (shake, abs(shake) // 2)); return out
    t, reach = 10, 0
    for strike, grow in enumerate((11, 23, 36)):                    # wind up, STRIKE, three times
        for angle, lean in ((-60, 0), (-115, -0.5), (-150, -0.8)):
            frames.append(swing(t, angle, lean, reach)); t += 1
        frames.append(swing(t, -55, 0.3, reach)); t += 1
        reach = grow
        for k in range(3):
            frames.append(swing(t, 12, 1.0, reach, burst=k, shake=(2, -1, 0)[k])); t += 1
    for k in range(2):
        frames.append(swing(t + k, -150, -0.8, 40 + k * 10))
    frames.append(swing(t + 2, 12, 1.0, 90, burst=0, shake=2))      # the last one
    cracked = frames[-2].copy(); cracks(ImageDraw.Draw(cracked), 90)

    lift = shared
    pieces = []
    for n, (sx, sy) in enumerate(seeds):
        mask = Image.new("L", (W, H), 0)
        for pt, m in cell.items():
            if m == n:
                mask.putpixel(pt, 255)
        dx, dy = sx - HIT[0], sy - HIT[1]
        pieces.append((mask, dx * 0.17 + rng.uniform(-0.6, 0.6), dy * 0.17 - 1.2))
    for i in range(12):                                            # it bursts, and gold flies
        img = lift[i].copy()
        for mask, vx, vy in pieces:
            u = i + 1
            off = (round(vx * u * 1.3), round(vy * u + 0.5 * u * u))
            moved = Image.new("L", (W, H), 0); moved.paste(mask, off)
            picture = Image.new("RGB", (W, H)); picture.paste(cracked, off)
            img.paste(picture, (0, 0), moved)
        flecks(ImageDraw.Draw(img), i + 1, max(10, 110 - i * 9), 99, 1.3)
        frames.append(img)
    frames += lift[12:]
    return frames
