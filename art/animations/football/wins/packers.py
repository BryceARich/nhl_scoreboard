"""The Packers' win: a cheese wheel rolls across, and a fan in a cheese hat leaps into the stands, then the trophy lift (C1-117)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

ACCENT = tables.football_teams()["nfl/packers"][1]
GREEN, GOLD, WHITE, BLACK = (30, 110, 65), ACCENT, (255, 255, 255), (0, 0, 0)
CHEESE, HOLE, RIND, SKIN, PANTS = (255, 190, 25), (185, 120, 0), (255, 225, 110), (215, 150, 105), (50, 70, 120)

SEATS = [(x + (row % 2) * 3, 5 + row * 5, row) for row in range(3) for x in range(-2, W + 4, 6)]

def stands(tick, cheer=0.0):
    """The crowd behind the wall; cheer 0..1 gets their arms up."""
    img = kit.canvas((6, 14, 24)); d = ImageDraw.Draw(img)
    rng = random.Random(8)
    for x, y, row in SEATS:
        shirt = rng.choice(((24, 80, 48), (24, 80, 48), (180, 130, 10), (90, 100, 110)))
        hop = 1 if cheer and (x + tick) % 4 < 2 else 0
        d.rectangle([x - 2, y - hop, x + 2, y + 4], fill=shirt)
        d.rectangle([x - 1, y - 3 - hop, x + 1, y - 1 - hop], fill=rng.choice(((170, 115, 80), (120, 80, 55), (200, 150, 110))))
        if rng.random() < 0.3:
            d.polygon([(x - 2, y - 3 - hop), (x + 2, y - 3 - hop), (x + 2, y - 6 - hop)], fill=(210, 150, 15))
        if cheer:
            for side in (-1, 1):
                d.line([(x + side * 2, y - hop), (x + side * 3, y - 1 - hop - round(4 * cheer))], fill=shirt)
    img = Image.blend(img, kit.canvas(), 0.45)                          # the crowd sits back in the dark
    d = ImageDraw.Draw(img)
    d.rectangle([0, 19, W - 1, 25], fill=(18, 70, 42))                  # the wall
    d.line([(0, 19), (W - 1, 19)], fill=GOLD)
    for x in range(3, W, 9):
        d.line([(x, 22), (x + 3, 22)], fill=WHITE)
    d.rectangle([0, 26, W - 1, H - 1], fill=(20, 85, 35))               # the field
    d.line([(0, 26), (W - 1, 26)], fill=(120, 175, 120))
    return img

def wheel(d, x, y, angle, r=9.0):
    """A wheel of cheese on edge, centered at (x, y), turned by angle degrees. Its thick waxed side shows behind."""
    d.ellipse([x - r - 5, y - r - 1, x + r - 3, y + r + 1], fill=(0, 0, 0))
    d.ellipse([x - r - 4, y - r, x + r - 4, y + r], fill=(185, 40, 30))             # red wax round the back
    d.rectangle([x - 4, y - r, x, y + r], fill=(185, 40, 30))
    d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=(0, 0, 0))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(185, 40, 30))
    d.ellipse([x - r + 2, y - r + 2, x + r - 2, y + r - 2], fill=CHEESE, outline=RIND)
    a = math.radians(angle)
    for k, q, rad in ((0.0, 0.5, 1.9), (2.0, 0.45, 1.2), (3.5, 0.52, 1.5), (5.1, 0.3, 0.9)):    # the holes go round
        cx, cy = x + math.cos(a + k) * r * q, y + math.sin(a + k) * r * q
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=HOLE)

def fan(img, x, y, run=None, up=0.0, lean=0.0):
    """Our own fan in a cheese hat, side on, hips at (x, y). run: stride phase. up 0..1 throws the arms high."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    for off, color in ((math.pi, (60, 80, 140)), (0.0, (90, 120, 200))):
        sw = math.sin(run + off) if run is not None else (0.35 if off else -0.35)
        lift = max(0.0, math.cos(run + off)) * 3 if run is not None else 0
        knee = (x + sw * 3 + lean, y + 4 - lift * 0.5)
        foot = (x + sw * 5 - lean * 2, y + 8 - lift)
        d.line([(x, y), knee, foot], fill=color, width=2, joint="curve")
        d.line([foot, (foot[0] + 2, foot[1])], fill=WHITE, width=2)
    chest = (x + 2 + lean, y - 7)
    d.line([(x, y), chest], fill=(60, 185, 105), width=5)
    d.line([(x - 1, y - 3), (x + 4 + lean, y - 4)], fill=GOLD)
    for side, color in ((-1, (20, 75, 45)), (1, (45, 140, 85))):
        sw = math.sin((run or 0) + (math.pi if side > 0 else 0)) * 4
        hand = (chest[0] + sw * (1 - up) + side * up * 6, chest[1] + 4 * (1 - up) - 8 * up)
        d.line([chest, hand], fill=color, width=2)
        d.point(hand, fill=SKIN)
    hx, hy = chest[0] + 1 + lean * 0.3, chest[1] - 4
    d.ellipse([hx - 2.5, hy - 2.5, hx + 2.5, hy + 2.5], fill=SKIN)
    d.point((hx + 1, hy), fill=BLACK)
    d.polygon([(hx - 5, hy - 2), (hx + 5, hy - 2), (hx + 5, hy - 8)], fill=CHEESE, outline=RIND)     # the hat
    d.point((hx + 3, hy - 4), fill=HOLE); d.point((hx, hy - 3), fill=HOLE)
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    from PIL import ImageFilter
    img.paste((0, 0, 0), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)


def scene(team, lift):
    """The whole Packers win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(16):                                            # a wedge tumbles across the field
        img = stands(i); d = ImageDraw.Draw(img)
        x = -10 + i * 5.6
        d.ellipse([x - 8, 28, x + 8, 31], fill=(8, 40, 18))
        wheel(d, x, 21, math.degrees(x / 9))          # turns exactly as far as it travels
        frames.append(img)
    for i in range(11):                                            # here comes the fan
        img = stands(16 + i, 0.3 if i > 6 else 0); d = ImageDraw.Draw(img)
        fan(img, -6 + i * 3.1, 22 - (i % 2), run=i * 1.3, lean=1)
        frames.append(img)
    for i, (x, y, up) in enumerate(((27, 23, 0), (30, 19, 0.4), (33, 16, 0.8), (36, 15, 1), (39, 15, 1), (41, 16, 1), (42, 17, 1))):   # THE LEAP
        img = stands(27 + i, min(1, (i + 1) / 4)); d = ImageDraw.Draw(img)
        fan(img, x, y, up=up, lean=2 if i else -1, run=None)
        frames.append(img)
    def mob(img, i):
        """Hands reaching in around the fan."""
        d = ImageDraw.Draw(img)
        for k, x in enumerate((28, 34, 51, 56)):
            top = 12 + (i + k) % 2 * 2 if k in (1, 2) else 9 + (i + k) % 2 * 2
            d.line([(x + (3 if x < 42 else -3), 24), (x, top)], fill=((24, 80, 48), (180, 130, 10))[k % 2], width=3)
            d.ellipse([x - 1.5, top - 2, x + 1.5, top + 1], fill=SKIN)
    for i in range(9):                                             # caught, and mobbed
        img = stands(34 + i, 1); d = ImageDraw.Draw(img)
        fan(img, 42, 18 + i % 2, up=1)
        mob(img, i)
        frames.append(img)
    last = frames[-1]

    def hats(img, top, i):
        """A surge of raised cheese hats and hands that rises from the bottom; `top` is its crest."""
        d = ImageDraw.Draw(img)
        d.rectangle([0, top + 8, W - 1, top + 44], fill=(24, 80, 48))
        rng = random.Random(4)
        for row in range(6):
            for x in range(-4, W + 6, 9):
                px, py = x + (row % 2) * 4 + rng.randint(-1, 1), top + row * 7 + rng.randint(-2, 2) + (i + x) % 2
                if rng.random() < 0.55:
                    d.rectangle([px - 2, py + 6, px + 2, py + 10], fill=SKIN)
                    d.polygon([(px - 4, py + 6), (px + 4, py + 6), (px + 4, py)], fill=CHEESE if row % 2 else (225, 160, 10), outline=RIND)
                else:
                    d.line([(px, py + 9), (px, py + 3)], fill=GREEN, width=2)
                    d.ellipse([px - 2, py, px + 2, py + 4], fill=SKIN)

    lift = shared
    for i, top in enumerate((28, 20, 12, 4, -4, -8)):              # the whole stand surges up over us
        img = last.copy(); hats(img, top, i); frames.append(img)
    for i, top in enumerate((-4, 3, 10, 17, 24, 31, 38)):          # and drops away on the trophy
        img = lift[i].copy()
        hats(img, top, 6 + i)
        frames.append(img)
    frames += lift[7:]
    return frames
