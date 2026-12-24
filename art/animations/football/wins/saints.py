"""The Saints' win: a second-line trumpeter marches in as gold notes and beads rain down, then the trophy lift (C1-121)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import W, H

GOLD, BRIGHT, WHITE, BLACK = (211, 172, 90), (255, 205, 60), (255, 255, 255), (0, 0, 0)
SKIN, SUIT, SHADE, SHIRT, PURPLE, GREEN = (150, 100, 70), (70, 66, 92), (44, 42, 62), (235, 232, 225), (150, 60, 200), (40, 170, 80)


def street(tick):
    """A French Quarter night: brick fronts, lit doors and iron balconies over the pavement."""
    img = kit.canvas((14, 8, 26)); d = ImageDraw.Draw(img)
    for k, x in enumerate(range(0, W, 16)):
        d.rectangle([x, 0, x + 15, 27], fill=((60, 22, 28), (24, 40, 46), (52, 34, 18), (38, 22, 52))[k])
        d.rectangle([x + 5, 14, x + 10, 27], fill=(120, 80, 30))
        d.line([(x + 7, 14), (x + 7, 27)], fill=(40, 24, 10))
        d.rectangle([x + 5, 1, x + 10, 7], fill=(110, 80, 35))
    d.line([(0, 8), (W - 1, 8)], fill=(10, 8, 12)); d.line([(0, 11), (W - 1, 11)], fill=(10, 8, 12))
    for x in range(1, W, 3):
        d.line([(x, 8), (x, 11)], fill=(10, 8, 12))
    d.rectangle([0, 28, W - 1, H - 1], fill=(34, 30, 40))
    return img

def stamp(img, layer):
    """Paste a transparent layer onto img."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((4, 2, 8), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def trumpeter(img, x, phase=None, blow=0.0, lean=0.0, y=20):
    """Our own trumpeter, side on, facing right, hips at (x, y). phase: the high-stepping march."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    for off, color in ((math.pi, SHADE), (0.0, SUIT)):
        if phase is None:
            sw, up = (-0.7 if off else 0.8), 0
        else:
            sw, up = math.sin(phase + off), max(0.0, math.cos(phase + off))
        knee = (x + sw * 3 + up * 2, y + 5 - up * 3)
        foot = (x + sw * 5 - up, y + 10 - up * 5)
        d.line([(x, y), knee, foot], fill=color, width=3, joint="curve")
        d.line([foot, (foot[0] + 3, foot[1])], fill=WHITE, width=2)                    # spats
    chest = (x - lean * 2.5, y - 9)
    d.polygon([(x - 3, y + 1), (x + 3, y + 1), (chest[0] + 4, chest[1]), (chest[0] - 4, chest[1])], fill=SUIT)
    d.line([(chest[0] - 2, chest[1] + 1), (x + 3, y - 1)], fill=BRIGHT, width=2)       # gold sash
    hx, hy = chest[0] + 1 - lean, chest[1] - 3 - lean
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=SKIN)
    d.polygon([(hx - 4, hy - 2), (hx + 4, hy - 3), (hx + 3, hy - 6), (hx - 3, hy - 5)], fill=WHITE)   # band cap
    d.line([(hx - 3, hy - 3), (hx + 6, hy - 3)], fill=BRIGHT)
    d.point((hx + 1, hy), fill=BLACK)
    if blow:
        d.point((hx + 2, hy + 1), fill=(200, 120, 90))                                  # puffed cheek
    # the trumpet, from his lips, tipping up as he leans back
    a = -lean * 0.55
    mouth = (hx + 3, hy + 2)
    p = lambda along, down: (mouth[0] + math.cos(a) * along - math.sin(a) * down, mouth[1] + math.sin(a) * along + math.cos(a) * down)
    d.line([p(0, 0), p(12, 0)], fill=BRIGHT, width=2)
    d.line([p(3, 2.5), p(10, 2.5)], fill=GOLD, width=1)
    d.line([p(3, 0), p(3, 2.5)], fill=GOLD); d.line([p(10, 0), p(10, 2.5)], fill=GOLD)
    for k in (5, 7, 9):
        d.line([p(k, -2), p(k, 0)], fill=WHITE)
    d.polygon([p(11, -1), p(16, -4), p(16, 5), p(11, 1)], fill=BRIGHT)
    d.line([p(16, -4), p(16, 5)], fill=WHITE)
    hand = p(6, 1.5)
    elbow = (chest[0] + 4, chest[1] + 7)
    d.line([(chest[0], chest[1] + 2), elbow, hand], fill=SHADE, width=2)
    d.ellipse([hand[0] - 1.5, hand[1] - 1.5, hand[0] + 1.5, hand[1] + 1.5], fill=SKIN)
    stamp(img, layer)
    return p(17, 0)

def note(d, x, y, color):
    """A music note at (x, y)."""
    d.ellipse([x - 2, y - 1, x + 1, y + 1], fill=color)
    d.line([(x + 1, y), (x + 1, y - 6)], fill=color)
    d.line([(x + 1, y - 6), (x + 3, y - 4)], fill=color)

rng = random.Random(5)
drops = [(rng.randrange(W), rng.randrange(-40, 0), rng.choice((BRIGHT, BRIGHT, PURPLE, GREEN)), rng.uniform(2.0, 3.4)) for _ in range(70)]
def beads(d, t):
    """Strings of beads falling, t ticks after the first."""
    for x, y0, color, v in drops:
        y = y0 + t * v
        for k in range(3):
            yy = y - k * 3
            if -2 < yy < H:
                d.rectangle([x, yy, x + 1, yy + 1], fill=color)


def scene(team, lift):
    """The whole Saints win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(20):                                            # high-stepping in, horn up
        img = street(i); bell = trumpeter(img, -14 + i * 2, phase=i * 0.9, lean=0.1, y=20 - abs(round(math.sin(i * 0.9))))
        if i > 5:
            d = ImageDraw.Draw(img)
            for k in range(3):
                age = (i * 2 + k * 6) % 18
                note(d, bell[0] + 2 + age * 0.8, bell[1] - age * 0.5 + math.sin(age) * 2, BRIGHT if k != 1 else WHITE)
        frames.append(img)
    for i in range(26):                                            # plants his feet, leans back and blows; it rains
        lean = min(1.0, (i + 1) / 5)
        img = street(20 + i); d = ImageDraw.Draw(img)
        beads(d, max(0, i - 6))
        bell = trumpeter(img, 24, blow=1, lean=lean)
        d = ImageDraw.Draw(img)
        for k in range(6):
            age = (i * 2 + k * 5) % 30
            if age < i * 2:
                ang = -1.3 + (k % 3) * 0.55
                note(d, bell[0] + math.cos(ang) * age * 1.1, bell[1] + math.sin(ang) * age * 0.6 + 2, (BRIGHT, WHITE, BRIGHT)[k % 3])
        frames.append(img)

    def curtain(img, drop, part=0.0):
        """Strands of beads let down like a curtain to `drop` rows, then drawn aside by `part` 0..1."""
        d = ImageDraw.Draw(img)
        for n, x in enumerate(range(0, W, 3)):
            side = -1 if x < 32 else 1
            shift = side * part * 36
            bottom = drop + (n * 7) % 5
            d.line([(x + shift, 0), (x + shift, bottom - 1)], fill=(60, 45, 20))
            d.line([(x + 1 + shift, 0), (x + 1 + shift, bottom - 1)], fill=(60, 45, 20))
            d.line([(x + 2 + shift, 0), (x + 2 + shift, bottom - 1)], fill=(16, 10, 4))
            color = (GOLD, GOLD, PURPLE, GOLD, GREEN)[n % 5]
            for y in range((n % 3), int(bottom), 3):
                d.rectangle([x + shift, y, x + 1 + shift, y + 1], fill=color)

    held = frames[-1]
    for i, drop in enumerate((5, 11, 18, 25, 33)):
        img = held.copy(); curtain(img, drop); frames.append(img)

    lift = shared
    for i, part in enumerate((0.0, 0.08, 0.2, 0.36, 0.55, 0.76, 1.0)):   # and the curtain is drawn back
        img = lift[i].copy(); curtain(img, 33, part); frames.append(img)
    frames += lift[7:]
    return frames
