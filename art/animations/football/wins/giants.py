"""The Giants' win: Giants, a giant plucks a glowing football out of the night and spikes it through the screen, then the trophy lift (C1-112)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN = tables.football_teams()["nfl/giants"][0]
BLUE, RED, WHITE, BLACK = MAIN, (200, 25, 55), (255, 255, 255), (0, 0, 0)
SKIN, SHADE, BEARD, NIGHT = (200, 138, 95), (140, 88, 60), (80, 45, 22), (8, 6, 16)

BUILDINGS = ((0, 7, 17), (8, 6, 13), (15, 5, 22), (21, 8, 20), (30, 5, 24), (36, 7, 21), (44, 6, 19), (51, 6, 12), (58, 6, 18))   # x, width, roof row

def sky():
    """The sky behind the action."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((4, 6, 28), (110, 35, 75))))
    rng = random.Random(1)
    for _ in range(16):
        d.point((rng.randrange(W), rng.randrange(12)), fill=(150, 160, 200))
    return img

def towers(img, low=0):
    """The city's towers, lit, sitting lower by `low`."""
    d = ImageDraw.Draw(img)
    for n, (x, w, top) in enumerate(BUILDINGS):
        top = min(H - 1, top + low)
        d.rectangle([x, top, x + w - 1, H - 1], fill=(14, 28, 62) if n % 2 else (22, 40, 84))
        d.line([(x, top), (x + w - 1, top)], fill=(70, 100, 165))
        lit = random.Random(n * 7)
        for wy in range(top + 2, H - 1, 3):
            for wx in range(x + 1, x + w - 1, 2):
                if lit.random() < 0.45:
                    d.point((wx, wy), fill=(255, 205, 90))
    return img

def face(d, cx, cy, mood="calm"):
    """Our own giant in a plain football helmet: the face lost in its shadow, two red eyes burning."""
    d.ellipse([cx - 12, cy - 15, cx + 12, cy + 9], fill=BLUE, outline=(110, 160, 245))        # shell
    d.polygon([(cx - 12, cy - 2), (cx - 9, cy + 11), (cx - 4, cy + 14), (cx + 4, cy + 14), (cx + 9, cy + 11), (cx + 12, cy - 2)], fill=BLUE)
    d.rectangle([cx - 2, cy - 15, cx + 1, cy - 8], fill=RED)                                   # stripe
    d.line([(cx - 3, cy - 15), (cx - 3, cy - 8)], fill=WHITE); d.line([(cx + 2, cy - 15), (cx + 2, cy - 8)], fill=WHITE)
    d.polygon([(cx - 9, cy - 7), (cx + 9, cy - 7), (cx + 10, cy + 3), (cx + 6, cy + 11), (cx - 6, cy + 11), (cx - 10, cy + 3)], fill=NIGHT)   # the shadow inside
    glow = 2 if mood != "calm" else 1
    for side in (-1, 1):
        ex, ey = cx + side * 4, cy - 2
        d.ellipse([ex - 2 - glow, ey - 1 - glow, ex + 2 + glow, ey + 1 + glow], fill=(60 + glow * 25, 0, 6))
        d.polygon([(ex - side * 2, ey + 1), (ex + side * 2, ey - 1), (ex + side * 2, ey + 1), (ex - side, ey + 2)], fill=(255, 30, 20))
        d.point((ex, ey), fill=(255, 190 if glow > 1 else 110, 90))
    if mood == "grin":
        d.line([(cx - 4, cy + 5), (cx - 2, cy + 6), (cx + 2, cy + 6), (cx + 4, cy + 5)], fill=(200, 200, 215))
    elif mood == "roar":
        d.ellipse([cx - 4, cy + 3, cx + 4, cy + 9], fill=(120, 8, 16))
        d.line([(cx - 2, cy + 4), (cx + 2, cy + 4)], fill=WHITE)
    bar = (215, 220, 230)                                                                      # facemask
    d.line([(cx - 10, cy + 2), (cx + 10, cy + 2)], fill=bar)
    d.line([(cx - 9, cy + 8), (cx + 9, cy + 8)], fill=bar)
    for x in (-6, 6):
        d.line([(cx + x, cy + 2), (cx + x, cy + 11)], fill=bar)
    d.line([(cx - 10, cy - 1), (cx - 9, cy + 8), (cx - 5, cy + 11), (cx + 5, cy + 11), (cx + 9, cy + 8), (cx + 10, cy - 1)], fill=bar)
    for side in (-1, 1):
        d.ellipse([cx + side * 10 - 1, cy - 1, cx + side * 10 + 1, cy + 1], fill=WHITE)


def scene(team, lift):
    """The whole Giants win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    lift = shared
    def football(d, x, y, r, glow=True):
        """A football of size r at (x, y), glowing if asked."""
        if glow:
            for k, c in ((r + 3, (90, 60, 30)), (r + 1.5, (200, 140, 40))):
                d.ellipse([x - k * 1.35, y - k, x + k * 1.35, y + k], fill=c)
        d.ellipse([x - r * 1.4, y - r * 0.9, x + r * 1.4, y + r * 0.9], fill=(150, 70, 30), outline=(255, 220, 120))
        d.line([(x - r * 0.7, y), (x + r * 0.7, y)], fill=WHITE)
        for k in (-0.4, 0, 0.4):
            d.line([(x + k * r, y - r * 0.3), (x + k * r, y + r * 0.3)], fill=WHITE)

    def giant(img, rise, arm, mood, ball=None):
        """Waist up among the towers. arm: where his right hand is."""
        d = ImageDraw.Draw(img)
        cx, cy = 24, 12 + rise
        d.polygon([(cx - 17, cy + 13), (cx - 9, cy + 8), (cx + 9, cy + 8), (cx + 17, cy + 13), (cx + 13, cy + 34), (cx - 13, cy + 34)], fill=BLUE, outline=(90, 150, 240))
        d.line([(cx - 14, cy + 16), (cx - 8, cy + 10)], fill=RED, width=2)
        def arm_to(sh, el, hd):
            """An arm from shoulder to elbow to hand."""
            d.line([sh, el], fill=BLUE, width=7, joint="curve")
            d.line([el, hd], fill=SKIN, width=5)
            d.ellipse([hd[0] - 3.5, hd[1] - 3.5, hd[0] + 3.5, hd[1] + 3.5], fill=SKIN, outline=SHADE)
        arm_to((cx - 13, cy + 13), (cx - 18, cy + 21), (cx - 14, cy + 28))
        face(d, cx, cy, mood)
        sh = (cx + 13, cy + 13)
        el = ((sh[0] + arm[0]) / 2 + 6, (sh[1] + arm[1]) / 2 + 3)
        arm_to(sh, el, arm)
        if ball:
            football(ImageDraw.Draw(img), *ball)

    def night(rise, arm, mood, ball=None, low=8):
        """The giant in the night city in one pose."""
        img = sky(); giant(img, rise, arm, mood)
        towers(img, low)
        d = ImageDraw.Draw(img)
        if arm[1] < 24:                                       # his raised arm stays in front of the towers
            sh = (37, 25 + rise)
            el = ((sh[0] + arm[0]) / 2 + 6, (sh[1] + arm[1]) / 2 + 3)
            d.line([sh, el], fill=BLUE, width=7, joint="curve"); d.line([el, arm], fill=SKIN, width=5)
            d.ellipse([arm[0] - 3.5, arm[1] - 3.5, arm[0] + 3.5, arm[1] + 3.5], fill=SKIN, outline=SHADE)
        if ball:
            football(d, *ball)
        return img

    for i in range(12):                                          # he stands up among the towers
        frames.append(night(round(30 - 29 * min(1, (i + 1) / 10)), (44, 40), "calm"))
    for i in range(12):                                          # a glowing ball drops out of the night
        t = i / 11
        bx, by = 66 - 14 * t, -5 + 11 * t
        reach = min(1, i / 8)
        frames.append(night(0, (44 + 7 * reach, 34 - 25 * reach), "calm", (bx, by, 3)))
    for i in range(6):                                           # caught!
        img = night(0, (51, 8), "grin" if i else "calm", (52, 5, 3 + (1 if i < 2 else 0)))
        frames.append(img)
    for arm in ((48, 4), (43, 2), (38, 2), (38, 2), (38, 2)):    # winds up, roaring
        frames.append(night(0, arm, "roar", (arm[0] + 1, arm[1] - 1, 3)))
    for i, r in enumerate((4, 6, 9, 13, 19, 27)):                # and spikes it at us
        img = night(0, (44 - i, 6 + i * 4), "roar")
        football(ImageDraw.Draw(img), 38 - i, 8 + i * 1.6, r, glow=i < 4)
        frames.append(img)
    hit = frames[-1]
    seeds = [(32, 16)] + [(32 + math.cos(k * math.tau / 7) * 12, 16 + math.sin(k * math.tau / 7) * 9) for k in range(7)]
    rng = random.Random(9)
    seeds += [(x + rng.uniform(-4, 4), y + rng.uniform(-3, 3)) for x in (5, 20, 44, 59) for y in (3, 16, 29)]
    cell = {(x, y): min(range(len(seeds)), key=lambda n: (x - seeds[n][0]) ** 2 + (y - seeds[n][1]) ** 2) for x in range(W) for y in range(H)}
    edges = [p for p, n in cell.items() if cell.get((p[0] + 1, p[1]), n) != n or cell.get((p[0], p[1] + 1), n) != n]
    cracked = hit.copy()
    for reach in (14, 28, 80):
        d = ImageDraw.Draw(cracked)
        for x, y in edges:
            if math.hypot(x - 32, y - 16) < reach:
                d.point((x, y), fill=WHITE)
        frames.append(cracked.copy())
    frames += [cracked.copy()] * 2
    pieces = []
    for n, (sx, sy) in enumerate(seeds):
        mask = Image.new("L", (W, H), 0)
        for p, m in cell.items():
            if m == n:
                mask.putpixel(p, 255)
        pieces.append((mask, math.hypot(sx - 32, sy - 16) / 14, rng.uniform(-1.5, 1.5) + (sx - 32) * 0.09))
    for i in range(12):
        img = lift[i].copy()
        for mask, delay, drift in pieces:
            u = max(0.0, i + 1 - delay)
            off = (round(drift * u), round(0.55 * u * u))
            moved = Image.new("L", (W, H), 0); moved.paste(mask, off)
            picture = Image.new("RGB", (W, H)); picture.paste(cracked, off)
            img.paste(picture, (0, 0), moved)
        frames.append(img)
    frames += lift[12:]
    return frames
