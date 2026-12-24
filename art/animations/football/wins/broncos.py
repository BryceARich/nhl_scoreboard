"""The Broncos' win: Blucifer comes off the plinth at DIA, runs to the mountains, bucks and kicks the panel, then the trophy lift (C1-107)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/broncos"]
ORANGE, NAVY, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
COAT, FAR, MANE, HOOF = (30, 105, 235), (15, 55, 150), (252, 96, 2), (45, 35, 60)
RED, OUTLINE = (255, 30, 20), (6, 6, 24)


def backdrop(tick, pan):
    """A dusk sky over one long strip of ground: the airport's white tent roof at pan 0, the mountains at pan 64."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(27):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 26) for a, b in zip((50, 20, 70), (235, 130, 80))))
    for x, peak, half in ((74, 6, 20), (97, 10, 18), (118, 4, 22), (140, 9, 18)):      # mountains
        x -= pan
        d.polygon([(x - half, 27), (x, peak), (x + half, 27)], fill=(70, 40, 90))
        d.polygon([(x - half * 0.32, peak + (27 - peak) * 0.32), (x, peak), (x + half * 0.32, peak + (27 - peak) * 0.32),
                   (x + 2, peak + 5), (x - 1, peak + 8), (x - 3, peak + 5)], fill=(235, 225, 240))
    for k, (x, peak) in enumerate(((3, 17), (11, 14), (19, 17), (28, 13), (37, 16), (46, 14), (55, 17), (63, 15))):   # tent roof
        x -= pan
        d.polygon([(x - 7, 24), (x - 3, peak + 5), (x, peak), (x + 3, peak + 5), (x + 7, 24)], fill=(225, 225, 235) if k % 2 else (195, 195, 215))
        d.line([(x, peak), (x, peak - 2)], fill=(150, 150, 170))
    d.rectangle([-pan, 23, 66 - pan, 26], fill=(60, 60, 85))              # the terminal under it
    for x in range(2, 66, 5):
        d.point((x - pan, 24), fill=(255, 200, 90))
    d.rectangle([0, 27, W - 1, H - 1], fill=(125, 85, 55))                # the plain
    d.line([(0, 27), (W - 1, 27)], fill=(175, 125, 75))
    rng = random.Random(2)
    for _ in range(26):
        d.point(((rng.randrange(128) - pan) % W, rng.randrange(28, H)), fill=(165, 120, 70))
    return img

def plinth(img, pan):
    """The statue's plinth, shifted by `pan`."""
    d = ImageDraw.Draw(img)
    d.polygon([(21 - pan, 31), (23 - pan, 27), (39 - pan, 27), (41 - pan, 31)], fill=(120, 115, 130), outline=(180, 175, 190))

# Side-on poses, facing right: rump, chest, head, two hind (knee, hoof), two fore (knee, hoof), tail tip.
STAND = ((-9, 18), (7, 18), (13, 9), (-12, 24), (-11, 29), (-6, 24), (-5, 29), (8, 24), (9, 29), (13, 24), (14, 29), (-17, 23))
REAR = ((-7, 21), (3, 13), (7, 5), (-4, 25), (-9, 29), (-9, 26), (-13, 29), (11, 12), (11, 19), (12, 17), (8, 22), (-15, 27))
GATHER = ((-8, 15), (7, 20), (15, 21), (-5, 21), (-10, 25), (-1, 23), (-5, 28), (8, 25), (8, 29), (13, 24), (14, 29), (-16, 8))
BUCK = ((-8, 12), (7, 19), (14, 23), (-15, 11), (-21, 5), (-13, 17), (-22, 15), (8, 25), (7, 29), (13, 24), (14, 29), (-10, 2))
KICK = ((-8, 13), (7, 20), (14, 23), (-15, 9), (-23, 8), (-15, 17), (-23, 17), (8, 25), (7, 29), (13, 25), (14, 29), (-8, 2))

def blend(a, b, t):
    """The color a fraction t of the way from a to b."""
    return tuple((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b))

def bronco(img, x, pose, lift=0, glow=0, girth=1.0):
    """Our own drawing of the big blue mustang: blue, orange mane and tail, red eyes. glow lights the eyes up."""
    layer = Image.new("RGB", (W, H)); d = ImageDraw.Draw(layer)
    rump, chest, head, k1, h1, k2, h2, k3, h3, k4, h4, tail = [(x + px, py - lift) for px, py in pose]
    def leg(hip, knee, hoof, color):
        """One jointed leg."""
        d.line([hip, knee], fill=color, width=4 if girth > 0.85 else 3); d.line([knee, hoof], fill=color, width=2)
        d.rectangle([hoof[0] - 1, hoof[1] - 1, hoof[0] + 1, hoof[1]], fill=HOOF)
    leg(rump, k2, h2, FAR); leg(chest, k4, h4, FAR)
    mid = ((rump[0] + tail[0]) / 2 - 3, (rump[1] + tail[1]) / 2 - 2)
    d.line([(rump[0] - 3, rump[1] - 2), mid, tail], fill=MANE, width=3, joint="curve")
    r, c = 5 * girth, 5 * girth * (1 if girth == 1 else 0.9)
    d.ellipse([rump[0] - r, rump[1] - r, rump[0] + r, rump[1] + r], fill=COAT)
    d.ellipse([chest[0] - c, chest[1] - c, chest[0] + c, chest[1] + c], fill=COAT)
    dx, dy = chest[0] - rump[0], chest[1] - rump[1]
    n = math.hypot(dx, dy); nx, ny = dy / n * 4.5 * girth ** 2, -dx / n * 4.5 * girth ** 2
    d.polygon([(rump[0] + nx, rump[1] + ny), (chest[0] + nx, chest[1] + ny), (chest[0] - nx, chest[1] - ny), (rump[0] - nx, rump[1] - ny)], fill=COAT)
    d.polygon([(chest[0] - 4, chest[1] - 3), (chest[0] + 3, chest[1] + 3), (head[0] + 1, head[1] + 3), (head[0] - 3, head[1] - 1)], fill=COAT)
    hx, hy = head
    d.polygon([(hx - 3, hy - 2), (hx + 2, hy - 2), (hx + 7, hy + 3), (hx + 5, hy + 5), (hx - 1, hy + 3)], fill=COAT)
    for ex in (hx - 2, hx + 1):
        d.polygon([(ex - 1, hy - 2), (ex, hy - 5), (ex + 1, hy - 2)], fill=COAT)
    d.line([(chest[0] - 4, chest[1] - 5), (hx - 3, hy - 3)], fill=MANE, width=3)
    d.point((hx + 5, hy + 3), fill=OUTLINE)
    leg(rump, k1, h1, COAT); leg(chest, k3, h3, COAT)
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    edge = mask.filter(ImageFilter.MaxFilter(3))
    img.paste(OUTLINE, (0, 0), edge); img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rectangle([hx, hy - 1, hx + 1, hy], fill=RED)
    if glow:
        for dx, dy in ((-1, 0), (2, 0), (0, -2), (1, 1), (-2, -1), (3, -1))[:glow * 2]:
            d.point((hx + dx, hy + dy), fill=(255, 110, 60))

def puff(d, x, y, n, spread, seed):
    """A puff of n specks around (x, y)."""
    rng = random.Random(seed)
    for _ in range(n):
        px, py, r = x + rng.uniform(-spread, spread), y - rng.uniform(0, spread * 0.7), rng.uniform(0.5, 2)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(205, 165, 120))


def scene(team, lift):
    """The whole Broncos win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    def add(x, snow=None, pan=64, base=False, **pose):
        """Add one frame to the scene."""
        i = len(frames)
        img = backdrop(i, pan)
        if base:
            plinth(img, pan)
        bronco(img, x, **pose)
        if snow:
            puff(ImageDraw.Draw(img), *snow, i)
        frames.append(img)

    def statue(img, glow=0):
        """The rearing pose, drawn by hand so the belly stays slim and each of the four legs reads on its own."""
        layer = Image.new("RGB", (W, H)); d = ImageDraw.Draw(layer)
        mid = (22, 70, 175)
        def leg(pts, color):
            """One jointed leg."""
            d.line(pts[:2], fill=color, width=3); d.line(pts[1:], fill=color, width=2)
            x, y = pts[2]; d.rectangle([x - 1, y - 1, x + 1, y], fill=(130, 115, 150))
        leg([(28, 20), (31, 23), (32, 26)], mid)                        # far hind
        leg([(36, 14), (46, 13), (49, 18)], mid)                         # far fore, raised high
        d.line([(23, 18), (19, 20), (17, 26)], fill=MANE, width=3, joint="curve")          # tail to the plinth
        d.polygon([(22, 17), (27, 14), (31, 9), (37, 10), (37, 15), (32, 17), (28, 21), (23, 22)], fill=COAT)   # slim body
        d.polygon([(31, 10), (34, 4), (39, 3), (38, 11)], fill=COAT)                        # neck
        d.polygon([(35, 3), (40, 3), (46, 8), (44, 10), (39, 8)], fill=COAT)                # head
        for x in (36, 39):
            d.polygon([(x - 1, 3), (x, 0), (x + 1, 3)], fill=COAT)
        d.line([(30, 11), (33, 5), (36, 3)], fill=MANE, width=2)
        d.point((44, 9), fill=OUTLINE)
        leg([(25, 20), (21, 23), (26, 26)], COAT)                       # near hind, hock out behind
        leg([(34, 16), (42, 19), (39, 24)], COAT)                       # near fore, tucked
        mask = layer.convert("L").point(lambda v: 255 if v else 0)
        img.paste(OUTLINE, (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)
        d = ImageDraw.Draw(img)
        d.rectangle([39, 5, 40, 6], fill=RED)
        for dx, dy in ((-1, 0), (2, 0), (0, -2), (1, 2), (-2, -1), (3, -1))[:glow * 2]:
            d.point((39 + dx, 5 + dy), fill=(255, 110, 60))

    def gallop(phase):
        """Where the legs are at this point of the gallop."""
        pose = list(STAND)
        for knee, off in ((3, 0.0), (5, 0.9), (7, 2.4), (9, 3.3)):
            sw, up = math.sin(phase + off), max(0, math.cos(phase + off))
            pose[knee] = (pose[knee][0] + sw * 3, pose[knee][1] - up * 1.5)
            pose[knee + 1] = (pose[knee + 1][0] + sw * 6, pose[knee + 1][1] - up * 4)
        return tuple(pose)

    UPRIGHT = ((-6, 20), (3, 12), (7, 4), (-10, 23), (-5, 26), (3, 22), (4, 26), (12, 16), (10, 21), (14, 9), (17, 15), (-14, 26))
    for i, glow in enumerate((0, 0, 0, 0, 1, 2, 3, 1, 2, 3, 3)):          # a statue on its plinth, until the eyes light
        img = backdrop(len(frames), 0); plinth(img, 0); statue(img, glow); frames.append(img)
    for x, t, lift in ((32, 0.15, 1), (34, 0.45, 4), (37, 0.75, 4), (39, 1.0, 0)):     # it comes down off it
        add(x, pan=0, base=True, pose=blend(UPRIGHT, STAND, t), lift=lift, glow=1, girth=0.72 + 0.28 * t)
    for i in range(2):                                                    # and lands
        add(39, pan=0, base=True, pose=blend(STAND, GATHER, 0.5 - i * 0.3), snow=(46, 30, 16 - i * 4, 9))
        frames[-1] = frames[-1].transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, 2 - i * 2), fillcolor=(125, 85, 55))
    for i in range(18):                                                   # runs from the airport to the mountains
        t = (i + 1) / 18
        add(39 - round(7 * t), pan=round(64 * t * t * (3 - 2 * t)), base=True, pose=gallop(i * 1.25),
            lift=round(abs(math.sin(i * 0.95)) * 3), snow=(16, 30, 7, 6) if i % 2 else None)
    for a_, b_, t, lift in ((STAND, REAR, 0.5, 0), (STAND, REAR, 1, 0), (REAR, REAR, 0, 1), (REAR, REAR, 0, 1), (REAR, STAND, 0.6, 0)):   # rears
        add(32, pose=blend(a_, b_, t), lift=lift)
    for a_, b_, t, lift, snow in ((STAND, GATHER, 1, 0, (44, 30, 8, 5)), (GATHER, BUCK, 0.6, 2, None), (GATHER, BUCK, 1, 4, None),
                                  (GATHER, BUCK, 1, 4, None), (BUCK, GATHER, 0.7, 1, None), (GATHER, GATHER, 0, 0, (30, 30, 14, 8)),
                                  (GATHER, BUCK, 0.8, 3, None), (GATHER, BUCK, 0.4, 1, None)):                              # bucks
        add(32, pose=blend(a_, b_, t), lift=lift, snow=snow)
    for x, a_, b_, t in ((31, BUCK, GATHER, 1), (29, BUCK, GATHER, 1), (28, GATHER, KICK, 0.5), (28, GATHER, KICK, 1)):   # and lets fly
        add(x, pose=blend(a_, b_, t))
    hit = frames[-1]
    CENTER = (4, 11)

    def star(img, r):
        """A burst of light of size r."""
        d = ImageDraw.Draw(img)
        pts = []
        for k in range(16):
            a, q = k * math.tau / 16, r if k % 2 == 0 else r * 0.4
            pts.append((CENTER[0] + math.cos(a) * q, CENTER[1] + math.sin(a) * q))
        d.polygon(pts, fill=WHITE, outline=ORANGE)

    def cracks(img, reach):
        """Cracks in the glass out to `reach` pixels."""
        d = ImageDraw.Draw(img)
        rng = random.Random(14)
        for k in range(9):
            a = -1.35 + k * 0.34
            x, y = CENTER
            while math.hypot(x - CENTER[0], y - CENTER[1]) < reach:
                nx, ny = x + math.cos(a + rng.uniform(-0.5, 0.5)) * 7, y + math.sin(a + rng.uniform(-0.5, 0.5)) * 7
                d.line([(x, y), (nx, ny)], fill=WHITE)
                x, y = nx, ny

    for r, reach in ((12, 8), (9, 22), (5, 44), (0, 70), (0, 70)):   # the kick lands and the panel cracks
        img = hit.copy()
        cracks(img, reach)
        if r:
            star(img, r)
        out = kit.canvas(); out.paste(img, (-2 if r == 12 else (1 if r == 9 else 0), 0)); frames.append(out)
    broken = frames[-1]

    lift_frames = shared
    for i in range(11):                                      # and gets knocked spinning out of the frame
        t = (i + 1) / 11
        img = lift_frames[i].copy()
        size = (max(1, round(W * (1 - 0.55 * t))), max(1, round(H * (1 - 0.55 * t))))
        card = broken.convert("RGBA").resize(size, Image.NEAREST)
        ImageDraw.Draw(card).rectangle([0, 0, size[0] - 1, size[1] - 1], outline=(255, 255, 255, 255))
        card = card.rotate(70 * t, resample=Image.NEAREST, expand=True)
        cx, cy = W / 2 - 62 * t ** 1.4, H / 2 - 20 * t + 26 * t * t
        img.paste(card, (round(cx - card.width / 2), round(cy - card.height / 2)), card)
        frames.append(img)
    frames += lift_frames[11:]
    return frames
