"""Colorado Avalanche: a mountain at night, a slide, a yeti and a skier, textured snow and drifts.

goal: a crack runs under the peak and one continuous slide grows until it buries the panel.
win: a yeti drops onto the summit, roars, roars again in close-up and brings the snow down.
power_play, penalty_kill: a skier stops hard and throws a wall of powder.
Every intro ends in textured snow that slides down off the card.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

BLUE, BURG, BURG_HI = (40, 120, 220), (150, 40, 78), (210, 66, 112)
SNOW, SHADE, DEEP = (235, 240, 255), (130, 170, 220), (84, 116, 176)
ROCK, ROCK_EDGE, SKIN = (38, 42, 66), (80, 90, 130), (226, 170, 130)
FUR, FUR_SH, FACE = (222, 232, 246), (140, 170, 214), (84, 104, 140)


def sky(tick, moon=True):
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W - 1, y)], fill=(round(4 + 20 * t), round(6 + 26 * t), round(24 + 50 * t)))
    rng = random.Random(3)
    for k in range(16):
        d.point((rng.randrange(W), rng.randrange(16)), fill=(220, 220, 255) if (tick + k) % 7 == 0 else (80, 86, 130))
    if moon:
        d.ellipse([54, 2, 59, 7], fill=(220, 226, 240))
    return img, d


def cloud(d, x, y, r):
    """A powder puff with volume: deep underside, shaded body, bright crown."""
    r = max(1.0, r)
    d.ellipse([x - r, y - r + 2, x + r, y + r + 2], fill=DEEP)
    d.ellipse([x - r, y - r, x + r, y + r], fill=SHADE)
    d.ellipse([x - r + 1, y - r, x + r * 0.5, y + r * 0.4], fill=SNOW)


PACK = (50, 82, 144)                                                                    # body of the snow, dim enough for a full panel


def powder_wall(img, t, seed=5):
    """Billows that grow from the bottom until they bury the panel."""
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    level = H + 8 - (H + 22) * t
    top = min(H, max(0, round(level + 5)))
    if top < H:
        d.rectangle([0, top, W - 1, H - 1], fill=PACK)
    for _ in range(60):
        x, y = rng.randrange(W), level + 8 + rng.random() * (H + 14)
        if top < y < H:
            r = 1 + rng.random() * 2.5
            d.arc([x - r * 2, y - r, x + r * 2, y + r * 2], 190, 350, fill=SHADE if rng.random() < 0.7 else SNOW)
    for x in range(-4, W + 10, 8):
        r = 5 + rng.random() * 3
        y = level + rng.uniform(-1, 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=SHADE)
        d.ellipse([x - r + 1, y - r, x + r * 0.4, y + r * 0.2], fill=SNOW)
        d.ellipse([x - r + 1, y - r * 0.4, x + r - 1, y + r + 2], fill=PACK)


def buried():
    img = kit.canvas(PACK)
    powder_wall(img, 1.0, 7)
    return img

def mountains(d, shake=0):
    far = [(-4, 26), (8, 13), (16, 19), (27, 9), (38, 20), (50, 8), (68, 24)]
    d.polygon([(x + shake, y) for x, y in far] + [(68, H), (-4, H)], fill=(24, 30, 62))
    near = [(-4, 30), (6, 24), (14, 27), (30, 3), (35, 7), (38, 5), (52, 22), (58, 19), (68, 30)]
    d.polygon([(x + shake, y) for x, y in near] + [(68, H), (-4, H)], fill=ROCK)
    d.line([(x + shake, y) for x, y in near], fill=ROCK_EDGE)
    d.polygon([(22 + shake, 13), (30 + shake, 3), (35 + shake, 7), (38 + shake, 5), (45 + shake, 13), (40 + shake, 11), (37 + shake, 15), (33 + shake, 11), (29 + shake, 14), (26 + shake, 11)], fill=SNOW)
    d.line([(31 + shake, 6), (26 + shake, 12)], fill=SHADE)


def mass(d, t, tick):
    """One slide: a fixed set of puffs stretched from the crack to a front that only ever advances. t runs 0..1."""
    rng = random.Random(9)
    puffs = sorted(((rng.random(), rng.uniform(-1, 1), rng.uniform(0.7, 1.15)) for _ in range(120)))
    swell = max(0.0, t - 0.55) / 0.45                                           # at the end it billows up past the peak
    top = 11 - 17 * swell
    body = tuple(round(a + (b - a) * min(1.0, swell * 1.3)) for a, b in zip(SHADE, PACK))
    front = 13 + 27 * t ** 1.3
    for u, v, size in puffs:
        x = 34 + v * (4 + 40 * t ** 1.4) * min(1.0, 0.25 + u * 0.75 + 0.7 * swell)
        y = top + (front - top) * u + math.sin(tick * 1.3 + u * 20) * 0.8
        r = max(1.2, (1.6 + 8.5 * t ** 1.5) * (0.5 + 0.6 * u) * size)
        d.ellipse([x - r, y - r + 2, x + r, y + r + 2], fill=DEEP)
        d.ellipse([x - r, y - r, x + r, y + r], fill=body)
        d.ellipse([x - r + 1, y - r, x + r * (0.3 - 0.35 * swell), y + r * (0.1 - 0.45 * swell)], fill=SNOW)    # less white as it fills the panel
        d.ellipse([x - r + 1, y - r + 2, x + r * 0.8, y + r], fill=body)


def yeti(d, x, y, s, arms, roar):
    """An original shaggy snow creature, feet at (x, y). arms 0 down .. 1 raised."""
    P = lambda px, py: (x + px * s, y + py * s)
    W_ = lambda n: max(2, round(n * s))
    for side in (-1, 1):
        d.line([P(side * 3, -7), P(side * 4, 0)], fill=FUR_SH, width=W_(3.4))
        hand = P(side * (10 - 2 * arms), -8 - 14 * arms)
        d.line([P(side * 4, -14), P(side * 9, -12 - 3 * arms), hand], fill=FUR, width=W_(3))
        d.ellipse([hand[0] - 2 * s, hand[1] - 2 * s, hand[0] + 2 * s, hand[1] + 2 * s], fill=FACE)
    d.polygon([P(-7, -16), P(-5, -18), P(5, -18), P(7, -16), P(5, -9), P(6, -6), P(3, -7), P(0, -4), P(-3, -7), P(-6, -6), P(-5, -9)], fill=FUR, outline=FUR_SH)
    d.ellipse([P(-5, -25)[0], P(-5, -25)[1], P(5, -15)[0], P(5, -15)[1]], fill=FUR, outline=FUR_SH)
    d.ellipse([P(-3.2, -23)[0], P(-3.2, -23)[1], P(3.2, -16.5)[0], P(3.2, -16.5)[1]], fill=FACE)
    for side in (-1, 1):
        d.line([P(side * 3.2, -23), P(side * 0.8, -21.6)], fill=SNOW)
        d.point(P(side * 1.5, -20.6), fill=(120, 230, 255))
    if roar:
        d.ellipse([P(-2, -19.5)[0], P(-2, -19.5)[1], P(2, -16.5)[0], P(2, -16.5)[1]], fill=(40, 0, 16))
        for side in (-1, 1):
            d.point(P(side * 1.2, -19), fill=SNOW)
    else:
        d.line([P(-1.5, -18), P(1.5, -18)], fill=(20, 24, 48))


def skier(d, x, y, s):
    """A skier in a hard stop, skis across the fall line, heading left."""
    P = lambda px, py: (x + px * s, y + py * s)
    W_ = lambda n: max(1, round(n * s))
    for off in (0, 3):
        d.line([P(-10 + off, -1 + off * 0.3), P(7 + off, 2 + off * 0.3)], fill=BURG, width=W_(1.4))
    d.line([P(-3, 1), P(-1, -5), P(2, -8)], fill=(24, 24, 44), width=W_(2.6))
    d.line([P(2, 2), P(4, -4), P(2, -8)], fill=(24, 24, 44), width=W_(2.6))
    d.polygon([P(-1, -8), P(5, -8), P(6, -16), P(0, -15)], fill=BURG_HI)
    d.line([P(1, -14), P(-6, -10), P(-10, 0)], fill=SNOW, width=1)
    d.line([P(1, -14), P(-6, -10)], fill=BURG_HI, width=W_(1.8))
    hx, hy = P(1, -18); r = 2.8 * s
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=SKIN)
    d.pieslice([hx - r, hy - r - 0.5, hx + r, hy + r], 180, 360, fill=BURG)
    d.line([P(-2, -18), P(1, -18)], fill=(255, 190, 40), width=W_(1.2))


class Avalanche(Team):
    name = "avalanche"
    colors = Colors(primary=(150, 40, 78), secondary=(30, 100, 190), outline=(60, 150, 240), highlight=SNOW)

    def __init__(self):
        rng = random.Random(19)
        for _ in range(90):  # keeps today's flake positions
            rng.random(), rng.uniform(-1, 1), rng.uniform(0.5, 1.0)
        self.flakes = [(rng.randrange(W), rng.randrange(H), rng.choice([1, 1, 2])) for _ in range(22)]

    def intro_frames(self, event):
        """A different long intro for the win."""
        if event.quick:
            return self.quick_intro()
        return self.win_intro() if event.fireworks else self.intro()

    # --- goal -----------------------------------------------------------------------------------
    def intro(self):
        """Goal: the crack, then one continuous slide."""
        frames = []
        for i in range(4):
            img, d = sky(i); mountains(d); frames.append(img)
        crack = [(23, 13), (26, 9), (28, 11), (31, 8), (33, 11), (36, 9), (39, 12), (43, 11)]
        for i in range(5):
            img, d = sky(4 + i); mountains(d, i % 2 if i > 1 else 0)
            path = crack[: 2 + i + (i > 2)]
            d.line([(x, y + 1) for x, y in path], fill=BLUE, width=2); d.line(path, fill=(4, 8, 30), width=2)
            frames.append(img)
        steps = 20
        for i in range(steps):
            t = (i + 1) / steps
            img, d = sky(9 + i); mountains(d, (i % 2) * 2 - 1 if i > 3 else i % 2)
            mass(d, t, i)
            if t > 0.3:
                rng = random.Random(100 + i)
                for _ in range(int(30 * t)):
                    x, y = rng.randrange(W), rng.uniform(8 + 10 * (1 - t), min(H - 1, 16 + 22 * t))
                    d.point((x, y - 4), fill=SNOW)
            frames.append(img)
        settled = buried()
        return frames + [Image.blend(frames[-1], settled, k / 3) for k in (1, 2)] + [settled] * 2

    # --- win ------------------------------------------------------------------------------------
    def _peak(self, tick, shake=0):
        img, d = sky(tick)
        d.polygon([(-4, 32), (20 + shake, 25), (44 + shake, 25), (68, 32)], fill=(70, 80, 128)); d.line([(-4, 32), (20 + shake, 25), (44 + shake, 25), (68, 32)], fill=SHADE)
        d.polygon([(16 + shake, 27), (20 + shake, 25), (44 + shake, 25), (50 + shake, 27), (40 + shake, 28), (32 + shake, 27), (24 + shake, 29)], fill=SNOW)
        return img, d

    def _face(self, tick, mouth, grow):
        img, d = sky(tick, moon=False)
        jit = (tick % 2) * 2 - 1 if mouth > 0.5 else 0
        cx, cy, r = 32 + jit, 17, 15 * grow
        rng = random.Random(8)
        for k in range(26):                                                                # shaggy edge
            a = k * 2 * math.pi / 26
            px, py = cx + r * 1.15 * math.cos(a), cy + r * math.sin(a)
            d.polygon([(px - 3, py), (cx + r * 1.45 * math.cos(a + 0.05), cy + r * 1.3 * math.sin(a + 0.05)), (px + 3, py)], fill=FUR_SH)
        d.ellipse([cx - r * 1.2, cy - r * 1.05, cx + r * 1.2, cy + r * 1.05], fill=FUR)
        d.ellipse([cx - r * 0.85, cy - r * 0.72, cx + r * 0.85, cy + r * 0.95], fill=FACE)
        for side in (-1, 1):
            d.line([(cx + side * r * 0.7, cy - r * 0.55), (cx + side * r * 0.12, cy - r * 0.22)], fill=SNOW, width=max(2, round(r * 0.16)))
            ex, ey = cx + side * r * 0.36, cy - r * 0.14
            d.rectangle([ex - 1.5, ey, ex + 1.5, ey + 2], fill=(120, 230, 255))
        mh = r * (0.12 + 0.55 * mouth)
        top = cy + r * 0.22
        d.ellipse([cx - r * 0.55, top, cx + r * 0.55, top + mh], fill=(70, 4, 26))
        for k in (-2, -1, 0, 1, 2):
            x = cx + k * r * 0.2
            d.polygon([(x - 1.5, top + 1), (x + 1.5, top + 1), (x, top + 4)], fill=SNOW)
            if mh > 7:
                d.polygon([(x - 1.5, top + mh - 1), (x + 1.5, top + mh - 1), (x, top + mh - 4)], fill=SNOW)
        d.polygon([(cx - 2.5, cy + r * 0.04), (cx + 2.5, cy + r * 0.04), (cx, cy + r * 0.18)], fill=(20, 24, 48))
        return img, d

    def win_intro(self):
        """Win: the yeti roars and brings the mountain down."""
        frames = []
        for i in range(3):
            img, d = self._peak(i); frames.append(img)
        for i, y in enumerate((8, 17, 27, 25)):                                              # it drops onto the summit
            img, d = self._peak(3 + i, (i == 2) * 2); yeti(d, 32, y, 1.0, 0.8 if i < 2 else 0.1, False)
            if i >= 2:
                for k in range(8):
                    cloud(d, 16 + k * 5, 27 - (k % 2) * (i - 1) * 2, 2)
            frames.append(img)
        for i, arms in enumerate((0.3, 0.7, 1.0, 1.0, 1.0, 1.0)):                               # arms up, ROAR
            img, d = self._peak(7 + i, (i % 2) * (i > 1)); yeti(d, 32, 25, 1.0, arms, i > 1)
            if i > 2:
                for q in (i * 3, i * 3 + 7):
                    d.arc([32 - q, 6 - q * 0.6, 32 + q, 6 + q * 0.6], 140, 220, fill=SNOW)
                    d.arc([32 - q, 6 - q * 0.6, 32 + q, 6 + q * 0.6], -40, 40, fill=SNOW)
            frames.append(img)
        for i, (mouth, grow) in enumerate(((0.2, 0.75), (0.2, 0.95), (0.6, 1.0), (1.0, 1.05), (1.0, 1.1), (1.0, 1.15), (1.0, 1.2))):   # close-up
            img, d = self._face(i, mouth, grow)
            if i > 2:
                rng = random.Random(i)
                for _ in range(14 * (i - 2)):
                    a, rr = rng.random() * 6.28, rng.uniform(16, 36)
                    x, y = 32 + rr * math.cos(a), 20 + rr * 0.55 * math.sin(a)
                    d.line([(x, y), (x + 3 * math.cos(a), y + 2 * math.sin(a))], fill=SNOW)
            frames.append(img)
        base = frames[-1]
        for i in range(5):                                                                    # the roar brings the mountain down
            img = base.copy(); powder_wall(img, (i + 1) / 5); frames.append(img)
        return frames + [buried()] * 2

    # --- power play and penalty kill ------------------------------------------------------------
    def quick_intro(self):
        frames = []
        for i, (x, y, s) in enumerate(((66, 15, 0.7), (52, 19, 0.85), (40, 24, 1.05), (31, 28, 1.25), (29, 29, 1.28))):
            img, d = sky(i)
            d.polygon([(-4, 27), (68, 14), (68, 33), (-4, 33)], fill=(132, 154, 202))
            d.line([(x + 6, y - 1), (68, 13)], fill=SHADE)
            rng = random.Random(i)
            for _ in range(i * 14 if i > 2 else 8):                                             # spray thrown by the stop
                px, py = x - rng.random() * (8 + i * 5), y - rng.random() * (4 + i * 4)
                cloud(d, px, py + 3, 1 + rng.random() * (i - 1) * 0.7)
            skier(d, x, y, s)
            frames.append(img)
        base = frames[-1]
        for i in range(4):
            img = base.copy(); powder_wall(img, (i + 1) / 4, 11); frames.append(img)
        return frames

    # --- the snow leaving, and the card ---------------------------------------------------------
    def uncover(self, card, progress):
        edge = round(-4 + (H + 14) * progress ** 1.3)
        if edge >= H + 6:
            return
        snow = buried()
        mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
        if edge + 3 < H:
            d.rectangle([0, max(0, edge + 3), W - 1, H - 1], fill=255)
        for x in range(-4, W + 8, 7):
            y = edge + round(2.5 * math.sin(x * 0.5))
            d.ellipse([x - 5, y - 2, x + 5, y + 8], fill=255)
        card.paste(snow, (0, 0), mask)
        crest = ImageDraw.Draw(card)
        for x in range(-4, W + 8, 7):
            y = edge + round(2.5 * math.sin(x * 0.5))
            crest.arc([x - 5, y - 2, x + 5, y + 8], 190, 350, fill=SNOW, width=2)

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for x, y, speed in self.flakes:
            d.point(((x + (tick // 3) % 2) % W, (y + tick * speed) % H), fill=(110, 130, 180))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 3 + round(1.3 * math.sin(x * 0.35) + 0.7 * math.sin(x * 0.9))
            d.line([(x, top), (x, H - 1)], fill=SNOW)
            d.point((x, H - 1), fill=SHADE)
