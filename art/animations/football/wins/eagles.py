"""The Eagles' win: an eagle dives from high up, talons first, and tears the panel, then the trophy lift (C1-113)."""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import W, H

GREEN, SILVER, WHITE, BLACK = (0, 95, 90), (165, 172, 175), (255, 255, 255), (0, 0, 0)
FEATHER, DARK, GOLD, EDGE = (115, 70, 35), (70, 40, 20), (255, 190, 20), (170, 115, 60)

def sky(tick):
    """The sky behind the action."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((0, 40, 60), (20, 130, 125))))
    for x, y, r in ((8, 7, 7), (50, 22, 9), (30, 28, 6), (60, 5, 5)):
        x = (x + tick // 2) % 80 - 8
        for dx, rr in ((-r, r * 0.45), (0, r * 0.7), (r, r * 0.45)):
            d.ellipse([x + dx - rr, y - rr * 0.6, x + dx + rr, y + rr * 0.6], fill=(120, 175, 175))
    return img

def soar(d, cx, cy, s, flap):
    """Our own eagle far off, coming toward us, wings out. flap -1..1."""
    for side in (-1, 1):
        tip = (cx + side * 17 * s, cy - flap * 7 * s)
        mid = (cx + side * 8 * s, cy - 3 * s - flap * 3 * s)
        d.polygon([(cx, cy - 2 * s), mid, tip, (tip[0] - side * 2 * s, tip[1] + 2.5 * s), (mid[0], mid[1] + 4 * s), (cx, cy + 3 * s)], fill=FEATHER)
        d.line([(cx, cy - 2 * s), mid, tip], fill=EDGE)
        for k in range(3):
            d.line([(tip[0] - side * k * 2 * s, tip[1] + k * s), (tip[0] + side * (2.5 - k) * s, tip[1] - (1 - k) * s)], fill=DARK)
    d.ellipse([cx - 3 * s, cy - 3 * s, cx + 3 * s, cy + 5 * s], fill=DARK)
    d.ellipse([cx - 2.6 * s, cy - 5.5 * s, cx + 2.6 * s, cy - 0.5 * s], fill=WHITE)
    d.polygon([(cx - s, cy - 2 * s), (cx + s, cy - 2 * s), (cx, cy + 0.8 * s)], fill=GOLD)
    for side in (-1, 1):
        d.point((cx + side * 1.3 * s, cy - 3.5 * s), fill=BLACK)

def strike(d, cx, cy, s, reach):
    """The strike: wings swept up, head down, both feet thrown at us. reach 0..1 opens the talons."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    for side in (-1, 1):                                                               # wings raised in a V
        wing = [(2, -2), (9, -12), (20, -17), (27, -15), (22, -12), (26, -9), (20, -7), (22, -3), (14, -2), (6, 3)]
        d.polygon(at([(side * x, y) for x, y in wing]), fill=FEATHER, outline=DARK)
        d.line(at([(side * 2, -2), (side * 9, -12), (side * 20, -17), (side * 27, -15)]), fill=EDGE, width=max(1, round(s)))
    d.ellipse([cx - 6 * s, cy - 6 * s, cx + 6 * s, cy + 6 * s], fill=DARK)
    d.polygon(at([(-4, 3), (4, 3), (6, 9), (0, 7), (-6, 9)]), fill=WHITE)                # tail
    d.ellipse([cx - 4.5 * s, cy - 11 * s, cx + 4.5 * s, cy - 2 * s], fill=WHITE)         # head
    for side in (-1, 1):
        d.line(at([(side * 3.6, -9), (side * 0.8, -7)]), fill=DARK, width=max(1, round(0.8 * s)))
        d.rectangle([cx + side * 2 * s - 0.6 * s, cy - 7.2 * s, cx + side * 2 * s + 0.6 * s, cy - 6.2 * s], fill=GOLD)
    d.polygon(at([(-2, -6), (2, -6), (1.6, -2), (0, -0.5), (-1.6, -2)]), fill=GOLD, outline=(190, 120, 0))
    spread = 1 + reach
    for side in (-1, 1):                                                               # feet and talons
        fx, fy = side * (6 + reach * 6), 4 + reach * 3
        d.line(at([(side * 3, 2), (fx, fy)]), fill=GOLD, width=max(2, round(2.2 * s)))
        for dx, dy in ((-3.2, 2), (0, 4), (3.2, 2)):
            toe = (fx + dx * spread * 0.8, fy + dy * spread * 0.6)
            d.line(at([(fx, fy), toe]), fill=GOLD, width=max(1, round(1.3 * s)))
            d.polygon(at([(toe[0] - 0.8, toe[1]), (toe[0] + 0.8, toe[1]), (toe[0], toe[1] + 2.4)]), fill=WHITE)


def scene(team, lift):
    """The whole Eagles win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(16):                                          # a speck, then an eagle
        t = i / 15
        img = sky(i); soar(ImageDraw.Draw(img), 32 + math.sin(i / 3) * 8 * (1 - t), 7 + 9 * t, 0.2 + 0.85 * t ** 1.6, math.sin(i * 0.8))
        frames.append(img)
    for i, flap in enumerate((1, 1.3, 1.5)):                      # pulls its wings up
        img = sky(16 + i); soar(ImageDraw.Draw(img), 32, 15 - i * 2, 1.15, flap); frames.append(img)
    def speed(d, i):
        """Speed lines for frame i."""
        rng = random.Random(i)
        for _ in range(14):
            x, y, n = rng.randrange(W), rng.randrange(H), rng.randrange(4, 11)
            d.line([(x, y), (x, y + n)], fill=(150, 210, 205))
    for i, (cy, s, reach) in enumerate(((10, 0.6, 0), (11, 0.7, 0.2), (11, 0.82, 0.5), (12, 0.95, 0.8), (12, 1.05, 1), (12, 1.15, 1), (12, 1.25, 1), (12, 1.35, 1))):   # DIVE
        img = sky(19 + i); d = ImageDraw.Draw(img); speed(d, i); strike(d, 32, cy, s, reach); frames.append(img)
    for i in range(2):                                            # the talons hit
        img = frames[-1].copy()
        frames.append(Image.blend(img, kit.canvas(WHITE), 0.1 - i * 0.05))
    hit = frames[-1]

    SLASH = ((12, 1.0), (24, 0.0), (38, 0.5))                     # three tears, top to bottom, raking down and across
    def tear_x(x0, y, seed):
        """Where a talon rip that starts at x0 is on row y."""
        rng = random.Random(seed)
        jag = [rng.uniform(-1.5, 1.5) for _ in range(H + 1)]
        return x0 + y * 0.45 + jag[max(0, min(H, y))]
    lift = shared

    def torn(behind, depth, gap):
        """The hit picture with three rips down to row `depth`, each `gap` wide, showing `behind`."""
        img = hit.copy()
        hole = Image.new("L", (W, H), 0); md = ImageDraw.Draw(hole)
        for n, (x0, _) in enumerate(SLASH):
            left = [(tear_x(x0, y, n) - gap * math.sin(math.pi * min(1, (y + 3) / (H + 6))), y) for y in range(0, depth)]
            right = [(tear_x(x0, y, n + 9) + gap * math.sin(math.pi * min(1, (y + 3) / (H + 6))), y) for y in range(0, depth)]
            if len(left) > 1:
                md.polygon(left + right[::-1], fill=255)
        img.paste(behind, (0, 0), hole)
        d = ImageDraw.Draw(img)
        edge = hole.filter(ImageFilter.MaxFilter(3))
        edge.paste(0, (0, 0), hole)
        img.paste(WHITE, (0, 0), edge)
        return img

    from PIL import ImageFilter
    for depth in (12, 24, 32, 32):                                 # rake
        frames.append(torn(kit.canvas(), depth, 1.5))
    for i, gap in enumerate((3, 5, 8, 11)):                        # and the rips open onto the trophy
        frames.append(torn(lift[i], 32, gap))
    wide = frames[-1]
    # then the shreds drop away
    cuts = [-20] + [x0 for x0, _ in SLASH] + [84]
    for i in range(9):
        img = lift[4 + i].copy()
        u = ((i + 1) / 9) ** 1.5
        for n, (a, b) in enumerate(zip(cuts, cuts[1:])):
            mask = Image.new("L", (W, H), 0)
            md = ImageDraw.Draw(mask)
            md.polygon([(a + y * 0.45 + (11 if n else 0), y) for y in range(H)] + [(b + y * 0.45 - (11 if n < 3 else 0), y) for y in range(H - 1, -1, -1)], fill=255)
            off = (0, round((44 + n * 7) * u))
            moved = Image.new("L", (W, H), 0); moved.paste(mask, off)
            picture = Image.new("RGB", (W, H)); picture.paste(hit, off)
            img.paste(picture, (0, 0), moved)
        frames.append(img)
    frames += lift[13:]
    return frames
