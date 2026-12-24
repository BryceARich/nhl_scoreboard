"""The Titans' win: a giant in armor rises and slams a sword into the ground, cracking it open, then the trophy lift (C1-106)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/titans"][0]
NAVY, LBLUE, RED, WHITE, BLACK = (12, 35, 64), MAIN, (220, 30, 50), (255, 255, 255), (0, 0, 0)
STEEL, LIGHT, SHADE, GOLD, LAVA, HOT = (120, 135, 165), (200, 215, 235), (60, 72, 105), (255, 190, 40), (240, 90, 0), (255, 200, 60)

def sky(tick, flash=False):
    """The stormy sky at frame `tick`, lit by lightning when `flash`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(26):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 25) for a, b in zip((4, 8, 28), (34, 80, 140))))
    for x, h in ((0, 9), (7, 13), (48, 11), (56, 15)):     # peaks
        d.polygon([(x - 6, 26), (x + 3, 26 - h), (x + 12, 26)], fill=(10, 22, 48))
    if flash:
        d.line([(52, 0), (48, 6), (53, 8), (47, 17)], fill=WHITE)
        d.line([(10, 0), (14, 5), (9, 9), (12, 13)], fill=LBLUE)
    return img

def ground(img, split=0.0):
    """The rocky ground, cracked open by `split`."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, 26, W - 1, H - 1], fill=(70, 52, 40))
    d.line([(0, 26), (W - 1, 26)], fill=(120, 95, 70))

def giant(img, top, raise_, drive=0.0):
    """Our own armored giant, front on. top: the row of its helmet crest (it rises out of the ground, which
    hides what is below row 26). raise_ 0..1 lifts the sword overhead; drive 0..1 plunges it into the earth."""
    layer = Image.new("RGB", (W, H)); d = ImageDraw.Draw(layer)
    y = top
    for side in (-1, 1):                                                             # legs
        d.polygon([(32 + side * 2, y + 21), (32 + side * 9, y + 21), (32 + side * 11, y + 32), (32 + side * 4, y + 32)], fill=SHADE, outline=STEEL)
    d.polygon([(19, y + 9), (45, y + 9), (40, y + 22), (24, y + 22)], fill=STEEL, outline=LIGHT)       # breastplate
    d.polygon([(28, y + 11), (36, y + 11), (36, y + 15), (32, y + 18), (28, y + 15)], fill=LBLUE, outline=WHITE)
    d.rectangle([24, y + 22, 40, y + 23], fill=GOLD)
    for side in (-1, 1):                                                             # great shoulder plates
        cx = 32 + side * 15
        d.pieslice([cx - 7, y + 6, cx + 7, y + 20], 180, 360, fill=LIGHT, outline=STEEL)
        d.polygon([(cx - 2 + side * 3, y + 7), (cx + side * 6, y + 2), (cx + 2 + side * 3, y + 8)], fill=LIGHT)
    d.rectangle([26, y + 3, 38, y + 11], fill=STEEL, outline=LIGHT)                  # great helm
    d.pieslice([26, y - 1, 38, y + 9], 180, 360, fill=LIGHT)
    d.rectangle([27, y + 5, 37, y + 6], fill=BLACK)
    for x in (29, 34):
        d.line([(x, y + 5), (x + 1, y + 5)], fill=HOT)
    d.line([(32, y + 6), (32, y + 10)], fill=SHADE)
    d.polygon([(31, y), (28, y - 4), (33, y - 2), (37, y - 5), (34, y)], fill=RED)   # plume
    # both hands on a long sword, point down
    hy = y + 17 - raise_ * 19 + drive * 8                                            # the grip
    for side in (-1, 1):
        shoulder = (32 + side * 15, y + 12)
        elbow = (32 + side * (15 - 4 * raise_), y + 19 - raise_ * 18 + drive * 3)
        d.line([shoulder, elbow, (32 + side * 2, hy)], fill=STEEL, width=4, joint="curve")
        d.line([shoulder, elbow], fill=LIGHT)
    blade = hy + 3
    d.polygon([(30, blade), (34, blade), (34, blade + 17), (32, blade + 21), (30, blade + 17)], fill=LIGHT, outline=LBLUE)
    d.line([(32, blade + 1), (32, blade + 17)], fill=WHITE)
    d.rectangle([26, blade - 1, 38, blade], fill=GOLD)
    d.line([(32, hy - 4), (32, hy - 1)], fill=GOLD, width=2)
    d.point((32, hy - 5), fill=RED)
    d.rectangle([29, hy - 1, 35, hy + 1], fill=SHADE, outline=LIGHT)                 # gauntlets
    cut = 27 if drive == 0 else int(27 + 2 * drive)
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    ImageDraw.Draw(mask).rectangle([0, cut, W - 1, H - 1], fill=0)
    img.paste(layer, (0, 0), mask)

def rubble(d, t, n, seed):
    """n rocks thrown up, at time t."""
    rng = random.Random(seed)
    for _ in range(n):
        a, v = rng.uniform(math.pi * 1.05, math.pi * 1.95), rng.uniform(10, 30)
        x, y = 32 + math.cos(a) * v * t * 1.3, 27 + math.sin(a) * v * t + 22 * t * t
        r = rng.choice((0, 0, 1))
        d.rectangle([x - r, y - r, x + r, y + r], fill=rng.choice(((120, 95, 70), (70, 52, 40), HOT, LAVA)))


def scene(team, lift):
    """The whole Titans win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(16):                                      # the ground trembles and it rises
        t = i / 15
        img = sky(i, i in (6, 7)); ground(img)
        giant(img, round(27 - 24 * t ** 0.8), 0)
        d = ImageDraw.Draw(img)
        rubble(d, 0.25 + 0.2 * (i % 3) / 3, 10, i)
        out = kit.canvas(); out.paste(img, ((-1) ** i if i < 13 else 0, 0)); frames.append(out)
    frames += [frames[-1]] * 3
    for i, r in enumerate((0.3, 0.6, 0.85, 1.0, 1.0, 1.0, 1.0)):    # up goes the sword
        img = sky(19 + i, i in (3, 5)); ground(img)
        giant(img, 3 + (1 if i < 2 else 0), r)
        if i >= 3:
            d = ImageDraw.Draw(img)
            x, y = 32, 3
            d.line([(x, 0), (x - 4, 3), (x + 2, 2)], fill=WHITE)
        frames.append(img)
    img = sky(26); ground(img); giant(img, 4, 0.4, 0.3); frames.append(img)
    CRACK = [(32, 27), (29, 29), (33, 31), (31, 32)]
    for i in range(9):                                       # SLAM: the earth splits
        t = (i + 1) / 9
        img = sky(27 + i, i < 2); ground(img)
        d = ImageDraw.Draw(img)
        wide = 30 * min(1.0, t * 1.4)
        rng = random.Random(8)
        for side in (-1, 1):
            x, y = 32, 27
            while abs(x - 32) < wide:
                nx, ny = x + side * rng.uniform(3, 6), 27 + rng.uniform(0, 4)
                d.line([(x, y), (nx, ny)], fill=LAVA, width=2)
                d.point((x, y), fill=HOT)
                x, y = nx, ny
        d.line(CRACK, fill=HOT, width=1 + round(3 * t))
        giant(img, 5, 0, 1.0)
        d = ImageDraw.Draw(img)
        rubble(d, t, int(40 * (1 - t * 0.5)), 3)
        if i == 0:
            img = Image.blend(img, kit.canvas((255, 255, 255)), 0.3)
        out = kit.canvas(); out.paste(img, (((-1) ** i) * max(0, 3 - i // 2), 0)); frames.append(out)
    struck = frames[-1]

    lift = shared

    # The crack runs up the whole panel and the two halves slide apart onto the trophy.
    rng = random.Random(12)
    seam = [(32 + rng.randint(-5, 5), y) for y in range(H + 3, -4, -4)]
    def seam_x(y):
        """Where the crack is on row y."""
        for (x0, y0), (x1, y1) in zip(seam, seam[1:]):
            if y1 <= y <= y0:
                return x0 + (x1 - x0) * (y0 - y) / (y0 - y1)
        return 32
    for reach in (22, 12, -1):
        img = struck.copy(); d = ImageDraw.Draw(img)
        pts = [(seam_x(y), y) for y in range(H - 1, reach, -1)]
        d.line(pts, fill=LAVA, width=3); d.line(pts, fill=HOT)
        frames.append(img)
    frames.append(frames[-1])
    split = frames[-1]
    left = Image.new("L", (W, H), 0)
    ImageDraw.Draw(left).polygon([(0, 0)] + [(seam_x(y), y) for y in range(0, H)] + [(0, H)], fill=255)
    right = left.point(lambda v: 255 - v)
    for i in range(11):
        img = lift[i].copy()
        off = round(40 * ((i + 1) / 11) ** 1.5) + 1
        for side, mask in ((-1, left), (1, right)):
            moved = Image.new("L", (W, H), 0); moved.paste(mask, (side * off, 0))
            picture = Image.new("RGB", (W, H)); picture.paste(split, (side * off, 0))
            img.paste(picture, (0, 0), moved)
            d = ImageDraw.Draw(img)
            d.line([(seam_x(y) + side * off, y) for y in range(H)], fill=LAVA if i < 8 else HOT)
        frames.append(img)
    frames += lift[11:]
    return frames
