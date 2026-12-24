"""The Commanders' win: a commander raises a saber and the cavalry charges past, sweeping the screen, then the trophy lift (C1-114)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

ACCENT = tables.football_teams()["nfl/commanders"][1]
BURGUNDY, GOLD, WHITE, BLACK = (130, 25, 30), ACCENT, (255, 255, 255), (0, 0, 0)
COAT, FAR, MANE, HOOF = (215, 205, 190), (140, 128, 115), (60, 45, 35), (60, 42, 35)
SKIN, STEEL = (210, 145, 100), (215, 225, 240)


def dawn(tick):
    """The dawn sky at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(28):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 27) for a, b in zip((30, 4, 20), (200, 105, 30))))
    STONE, SHADOW = (225, 215, 205), (150, 130, 130)
    d.polygon([(6, 27), (7, 5), (9, 2), (11, 5), (12, 27)], fill=STONE)          # the Washington Monument
    d.polygon([(9, 2), (11, 5), (12, 27), (9, 27)], fill=SHADOW)
    if tick % 6 < 3:
        d.point((8, 6), fill=(255, 40, 40)); d.point((10, 6), fill=(255, 40, 40))
    d.rectangle([43, 22, 63, 27], fill=SHADOW)                                  # the Capitol
    for x in range(44, 63, 2):
        d.line([(x, 23), (x, 26)], fill=STONE)
    d.line([(43, 22), (63, 22)], fill=STONE)
    d.rectangle([49, 18, 57, 21], fill=STONE)
    for x in (50, 52, 54, 56):
        d.line([(x, 19), (x, 21)], fill=SHADOW)
    d.pieslice([49, 12, 57, 24], 180, 360, fill=STONE)
    d.rectangle([52, 9, 54, 12], fill=STONE)
    d.point((53, 8), fill=GOLD)
    for x, r in ((1, 2), (17, 2), (21, 1), (39, 2), (42, 1)):                   # cherry blossoms
        d.line([(x, 27), (x, 25)], fill=(70, 35, 30))
        d.ellipse([x - r - 1, 25 - r - 1, x + r + 1, 25 + 1], fill=(225, 115, 150))
    d.rectangle([0, 27, W - 1, 28], fill=(45, 30, 20))
    d.rectangle([0, 29, W - 1, H - 1], fill=(35, 30, 75))                       # reflecting pool
    for y in (29, 30, 31):
        for x, w, c in ((7, 4, SHADOW), (49, 8, SHADOW)):
            d.line([(x + (tick + y) % 2, y), (x + w + (tick + y) % 2, y)], fill=c if y < 31 else (95, 80, 110))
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

def gallop(phase):
    """Where the legs are at this point of the gallop."""
    pose = list(STAND)
    for knee, off in ((3, 0.0), (5, 0.9), (7, 2.4), (9, 3.3)):
        sw, up = math.sin(phase + off), max(0, math.cos(phase + off))
        pose[knee] = (pose[knee][0] + sw * 3, pose[knee][1] - up * 1.5)
        pose[knee + 1] = (pose[knee + 1][0] + sw * 6, pose[knee + 1][1] - up * 4)
    return tuple(pose)

def outlined(img, layer, edge=(20, 6, 6)):
    """Paste a layer onto img with an outline round it."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste(edge, (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def officer(d, x, y, angle, gleam=0):
    """Seated at (x, y): burgundy coat, gold trim, a cocked hat. angle: the saber arm (-90 straight up, 0 forward)."""
    d.line([(x, y - 1), (x + 4, y + 2), (x + 3, y + 7)], fill=(50, 30, 30), width=2)
    d.polygon([(x - 2, y), (x + 3, y), (x + 3, y - 7), (x - 1, y - 7)], fill=BURGUNDY, outline=(175, 45, 45))
    d.line([(x + 2, y - 7), (x, y - 1)], fill=GOLD)
    d.point((x - 1, y - 7), fill=GOLD)
    d.ellipse([x - 1, y - 11, x + 3, y - 7], fill=SKIN)
    d.polygon([(x - 4, y - 10), (x + 1, y - 14), (x + 6, y - 10)], fill=(30, 25, 40), outline=GOLD)
    a = math.radians(angle)
    hand = (x + 2 + 6 * math.cos(a), y - 6 + 5 * math.sin(a))
    d.line([(x + 1, y - 6), hand], fill=BURGUNDY, width=2)
    tip = (hand[0] + 13 * math.cos(a), hand[1] + 13 * math.sin(a))
    mid = ((hand[0] + tip[0]) / 2 - math.sin(a) * 1.5, (hand[1] + tip[1]) / 2 + math.cos(a) * 1.5)
    d.line([hand, mid, tip], fill=STEEL, width=1, joint="curve")
    d.point(hand, fill=GOLD)
    if gleam:
        gx, gy = tip
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([(gx, gy), (gx + dx * gleam * 2, gy + dy * gleam * 2)], fill=WHITE)

def command(i, pose, angle, gleam=0):
    """The mounted commander in one pose."""
    img = dawn(i)
    up = 20                                                    # headroom, so the raised saber is not cut off
    layer = Image.new("RGB", (W, H + up))
    pose = tuple((x, y + up) for x, y in pose)
    bronco(layer, 30, pose)
    d = ImageDraw.Draw(layer)
    rump, chest = pose[0], pose[1]
    seat = (30 + (rump[0] + chest[0]) / 2 - 1, (rump[1] + chest[1]) / 2 - 3)
    officer(d, seat[0], seat[1], angle)
    k = 0.72                                                   # small enough that the saber stays on the panel
    small = layer.resize((round(W * k), round((H + up) * k)), Image.NEAREST)
    placed = kit.canvas(); placed.paste(small, (round(30 - 30 * k), round(29 - (29 + up) * k)))
    outlined(img, placed)
    if gleam:                                                  # the blade catches the sun, at its tip
        steel = [(x, y) for y in range(H) for x in range(W) if placed.getpixel((x, y)) == STEEL]
        if steel:
            gx, gy = min(steel, key=lambda p: (p[1], -p[0]))
            d = ImageDraw.Draw(img)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.line([(gx, gy), (gx + dx * gleam, gy + dy * gleam)], fill=WHITE)
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                d.point((gx + dx, gy + dy), fill=GOLD)
    return img

STILL = ((-9, 17), (7, 17), (13, 10), (-12, 24), (-11, 29), (-6, 24), (-5, 29), (8, 24), (9, 29), (13, 24), (14, 29), (-16, 24))
REARING = ((-7, 21), (3, 15), (9, 8), (-4, 25), (-9, 29), (-9, 26), (-13, 29), (11, 14), (11, 20), (13, 18), (9, 23), (-14, 27))


def scene(team, lift):
    """The whole Commanders win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(8):                                             # waiting at dawn, saber low
        frames.append(command(i, STILL, 20))
    for i, (t, angle) in enumerate(((0.3, -10), (0.7, -40), (1, -60), (1, -62), (1, -62), (1, -62), (1, -62), (1, -62))):   # up he goes
        frames.append(command(8 + i, blend(STILL, REARING, t), angle, (0, 0, 0, 1, 2, 3, 2, 1)[i]))
    for i, angle in enumerate((-60, -30, -5, 5, 5, 5)):            # CHARGE
        frames.append(command(16 + i, blend(REARING, STILL, min(1, (i + 1) / 2)), angle))
    last = frames[-1]

    def trooper(img, x, scale, floor, i, tone):
        """One charging horse and rider, scaled about its hooves."""
        global COAT, FAR, MANE
        saved = COAT, FAR, MANE
        COAT, FAR, MANE = tone
        layer = Image.new("RGB", (W, H)); d = ImageDraw.Draw(layer)
        pose = list(gallop(i * 1.4)); pose[0], pose[1], pose[2] = (-9, 16), (7, 16), (15, 10)
        bronco(layer, 30, tuple(pose))
        officer(d, 25, 13, -35)
        COAT, FAR, MANE = saved
        big = layer.resize((round(W * scale), round(H * scale)), Image.NEAREST)
        mask = big.convert("L").point(lambda v: 255 if v else 0)
        pos = (round(x - 30 * scale), round(floor - 29 * scale))
        canvas = Image.new("L", (W, H), 0); canvas.paste(mask, pos)
        colored = Image.new("RGB", (W, H)); colored.paste(big, pos)
        outlined(img, Image.composite(colored, Image.new("RGB", (W, H)), canvas))

    TONES = (((150, 80, 35), (90, 48, 20), (35, 20, 10)), ((215, 205, 190), (140, 128, 115), (60, 45, 35)), ((115, 35, 35), (75, 20, 22), (30, 10, 10)))
    def charge(img, lead, i):
        """The whole troop, its leading horse at x = lead; rows nearer us are bigger."""
        for row, (scale, floor, lag, step) in enumerate(((0.5, 19, 6, 19), (0.72, 26, 0, 27), (1.0, 33, 14, 37))):
            for k in range(5):
                x = lead - lag - k * step
                if -60 < x < 124:
                    trooper(img, x, scale, floor, i + k * 2 + row, TONES[(k + row) % 3])

    def dust_wall(img, left, right, i):
        """A wall of dust from `left` to `right`."""
        d = ImageDraw.Draw(img)
        d.rectangle([left, 0, right, H], fill=(95, 45, 28))
        rng = random.Random(3)
        for edge in (left, right):
            for y in range(-2, H + 4, 4):
                r = rng.uniform(2.5, 6)
                d.ellipse([edge - r + rng.uniform(-2, 2), y - r, edge + r, y + r], fill=(95, 45, 28))
        for _ in range(46):
            x, y, r = rng.uniform(left, max(left + 1, right)), rng.uniform(0, H), rng.uniform(1, 3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=rng.choice(((130, 70, 35), (70, 30, 20))))

    lift = shared
    for i in range(12):                                            # they thunder past, filling the panel
        lead = -6 + 8 * i
        img = last.copy()
        if lead > 10:
            dust_wall(img, -10, lead - 14, i)
        charge(img, lead, i)
        frames.append(img)
    for i in range(14):                                            # and leave the trophy behind them
        lead = 90 + 8 * i
        trail = -8 + 7 * i
        img = lift[i].copy()
        if trail < W:
            wave = last.copy()
            dust_wall(wave, trail, W + 10, 12 + i)
            mask = Image.new("L", (W, H), 0); dust_wall_mask = ImageDraw.Draw(mask)
            dust_wall_mask.rectangle([trail, 0, W, H], fill=255)
            rng = random.Random(3)
            for y in range(-2, H + 4, 4):
                r = rng.uniform(2.5, 6)
                dust_wall_mask.ellipse([trail - r, y - r, trail + r, y + r], fill=255)
            img.paste(wave, (0, 0), mask)
        charge(img, lead, 12 + i)
        frames.append(img)
    frames += lift[14:]
    return frames
