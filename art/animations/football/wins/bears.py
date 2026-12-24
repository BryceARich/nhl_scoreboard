"""The Bears' win: a bear rears up, roars and swipes claw marks across the screen, then the trophy lift (C1-115)."""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import W, H

NAVY, ORANGE, WHITE, BLACK = (11, 22, 80), (230, 75, 5), (255, 255, 255), (0, 0, 0)
FUR, DARK, RIM, SNOUT = (120, 68, 34), (75, 40, 20), (175, 110, 60), (200, 160, 115)

def woods(tick):
    """The night woods at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(28):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 27) for a, b in zip((8, 14, 50), (200, 70, 15))))
    for x, h in ((2, 17), (9, 22), (16, 13), (48, 14), (55, 23), (62, 16)):       # pines
        for k in range(3):
            top = 28 - h + k * h // 4
            d.polygon([(x - 3 - k, top + h // 3), (x, top), (x + 3 + k, top + h // 3)], fill=(8, 20, 34))
        d.line([(x, 28 - h // 3), (x, 28)], fill=(8, 20, 34), width=2)
    d.rectangle([0, 28, W - 1, H - 1], fill=(14, 26, 20))
    return img

# Side-on poses, drawn facing right then flipped: rump, shoulder hump, head, snout tip,
# hind (knee, foot) near and far, fore (elbow, paw) near and far.
FOURS = ((15, 20), (28, 17), (41, 19), (50, 22), (19, 24), (16, 29), (11, 24), (8, 29), (31, 24), (33, 29), (25, 24), (23, 29))
UP = ((21, 21), (25, 13), (34, 7), (44, 6), (28, 23), (25, 29), (15, 25), (11, 29), (33, 20), (39, 22), (31, 25), (37, 27))

SHUT = ("..FF..........",
        ".FDDF.........",
        ".FDFFFFF......",
        "..FFFFFFF.....",
        ".FFFFFDDDF....",
        ".FFFFFFEFFF...",
        "FFFFFFFFFSSSKK",
        "FFFFFFFFSSSSKK",
        "FFFFFFFFSSSSS.",
        ".FFFFFFDDDDD..",
        ".FFFFFFSSSS...",
        "..FFFFF.......")
ROARING = ("..FF..........",
           ".FDDF.........",
           ".FDFFFFF......",
           "..FFFFFFF...KK",
           ".FFFFFDDDFSSKK",
           ".FFFFFFEFSSSS.",
           "FFFFFFFFSSSS..",
           "FFFFFFFMWMW...",
           "FFFFFFMMMMM...",
           ".FFFFFMMMMW...",
           ".FFFFFSWSSSS..",
           "..FFFFFSSSS...")

def bear(img, rise, s=1.0, roar=0.0, paw=None, lean=0.0):
    """Our own grizzly in profile: humped shoulders, small ears, a long snout. rise 0 on all fours .. 1 reared up."""
    layer = Image.new("RGB", (W, H)); d = ImageDraw.Draw(layer)
    rump, hump, head, tip, k1, f1, k2, f2, e1, p1, e2, p2 = [(a[0] + (b[0] - a[0]) * rise + lean, a[1] + (b[1] - a[1]) * rise) for a, b in zip(FOURS, UP)]
    def oval(c, r, color):
        """A filled oval of radius r centred on c."""
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=color)
    def limb(a, b, c, color, wide, claw=True):
        """A jointed leg from a through b to c, with claws if asked."""
        d.line([a, b], fill=color, width=wide); d.line([b, c], fill=color, width=wide - 2)
        oval(b, wide / 2 - 1, color)
        d.ellipse([c[0] - 2, c[1] - 2, c[0] + 4, c[1] + 1], fill=color)
        if claw:
            for k in (0, 2, 4):
                d.point((c[0] + k, c[1] + 2), fill=WHITE)
    limb(rump, k2, f2, DARK, 5)                                              # far legs
    limb(hump, e2, p2, DARK, 5)
    oval((rump[0] - 7, rump[1] + 1), 2, DARK)                                # stub tail
    oval(rump, 6, FUR); oval(hump, 6.5, FUR)
    dx, dy = hump[0] - rump[0], hump[1] - rump[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = dy / n, -dx / n
    d.polygon([(rump[0] + nx * 6, rump[1] + ny * 6), (hump[0] + nx * 6.5, hump[1] + ny * 6.5),
               (hump[0] - nx * 5.5, hump[1] - ny * 5.5), (rump[0] - nx * 5, rump[1] - ny * 5)], fill=FUR)
    d.arc([hump[0] - 7, hump[1] - 7, hump[0] + 7, hump[1] + 7], 180, 290, fill=RIM, width=2)   # light on the hump
    d.polygon([(hump[0], hump[1] - 5), (head[0] - 2, head[1] - 4), (head[0], head[1] + 4), (hump[0] + 3, hump[1] + 5)], fill=FUR)  # thick neck
    sprite = ROARING if roar > 0.3 else SHUT                                  # a head drawn pixel by pixel
    ox, oy = round(head[0]) - 5, round(head[1]) - 6
    inks = {"F": (140, 82, 42), "D": DARK, "R": RIM, "S": SNOUT, "K": (20, 10, 8), "E": (255, 170, 20), "M": (165, 15, 25), "W": WHITE}
    for y, row in enumerate(sprite):
        for x, ch in enumerate(row):
            if ch in inks:
                d.point((ox + x, oy + y), fill=inks[ch])
    d.line([(k1[0] - 3, k1[1] - 3), rump], fill=DARK)
    limb(rump, k1, f1, (140, 82, 42), 6)                                                # near hind leg
    if not paw:
        limb((hump[0] + 1, hump[1] + 2), e1, p1, (140, 82, 42), 5)
        d.line([(hump[0] - 2, hump[1] + 4), (e1[0] - 2, e1[1] + 2)], fill=DARK)
    else:
        px, py, r = paw
        root = (hump[0] + 2, hump[1] + 2)
        elbow = ((root[0] + px) / 2 + 2, (root[1] + py) / 2 - 3)
        d.line([root, elbow], fill=RIM, width=8); d.line([elbow, (px, py)], fill=RIM, width=max(6, round(r)))
        oval(elbow, 3, RIM)
        oval((px, py), r, RIM)
        for k in (-0.7, -0.2, 0.3, 0.8):
            d.polygon([(px + r * 0.6, py + k * r - r * 0.18), (px + r * 0.6, py + k * r + r * 0.18), (px + r * 1.6, py + k * r + r * 0.45)], fill=WHITE)
        oval((px - r * 0.1, py), r * 0.45, DARK)
    layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
    from PIL import ImageFilter
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((14, 6, 4), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)


def scene(team, lift):
    """The whole Bears win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(8):                                            # on all fours, sniffing
        img = woods(i); bear(img, 0.0, lean=-18 + 20 * min(1, (i + 1) / 6)); frames.append(img)
    for i in range(7):                                            # up it rears
        img = woods(8 + i); bear(img, (i + 1) / 7, 0.85 + 0.1 * (i + 1) / 7); frames.append(img)
    for i, r in enumerate((0.4, 0.8, 1, 1, 1, 1, 1, 0.8, 0.4)):   # ROAR
        img = woods(15 + i); bear(img, 1, 0.98, roar=r, lean=(-1) ** i if 1 < i < 7 else 0)
        if 1 < i < 7:
            d = ImageDraw.Draw(img)
            for side in (-1, 1):
                for k in range(2):
                    q = 14 + ((i + k * 3) % 6) * 3
                    d.arc([22 - q, 8 - q * 0.7, 22 + q, 8 + q * 0.7], 160 if side < 0 else -20, 200 if side < 0 else 20, fill=WHITE)
        frames.append(img)
    for i, paw in enumerate(((34, 6, 4.5), (25, 4, 5), (18, 5, 5.5))):           # winds back
        img = woods(24 + i); bear(img, 1, 0.98, roar=0.5, paw=paw); frames.append(img)

    def claws(img, t):
        """Four rakes from top right to bottom left, drawn as far as t."""
        d = ImageDraw.Draw(img)
        for k in range(4):
            pts = [(68 - 70 * u + k * 9 - 14 - 4 * math.sin(math.pi * u), -3 + 38 * u + k * 1.0) for u in (j / 12 for j in range(13)) if u <= t]
            if len(pts) > 1:
                d.line(pts, fill=ORANGE, width=3, joint="curve")
                d.line(pts, fill=WHITE, width=1)

    for i, (paw, t) in enumerate((((42, 8, 6), 0.3), ((49, 19, 7), 0.65), ((53, 26, 7.5), 1.0))):      # SWIPE
        img = woods(27 + i); bear(img, 1, 0.98, roar=1, paw=paw); claws(img, t)
        out = kit.canvas(); out.paste(img, ((-2, 2, -1)[i], 0)); frames.append(out)
    for i in range(5):
        img = woods(30 + i); bear(img, 1, 0.98, roar=0.6); claws(img, 1.0); frames.append(img)
    struck = frames[-1]

    lift = shared

    def rip_x(k, y):
        """Where claw rake k is on row y."""
        u = max(0.0, min(1.0, (y + 3 - k) / 38))
        return 68 - 70 * u + k * 9 - 14 - 4 * math.sin(math.pi * u)
    for i, gap in enumerate((1, 2.5, 4)):                         # the rakes gape open
        hole = Image.new("L", (W, H), 0); md = ImageDraw.Draw(hole)
        for k in range(4):
            left = [(rip_x(k, y) - gap * math.sin(math.pi * (y + 2) / (H + 4)), y) for y in range(H)]
            right = [(rip_x(k, y) + gap * math.sin(math.pi * (y + 2) / (H + 4)), y) for y in range(H - 1, -1, -1)]
            md.polygon(left + right, fill=255)
        img = struck.copy(); img.paste(lift[i], (0, 0), hole); frames.append(img)
    opened = frames[-1]
    for i in range(10):                                           # and the strips drop away
        img = lift[3 + i].copy()
        for k in range(-1, 4):
            mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
            left = [((rip_x(k, y) + 3) if k >= 0 else -40, y) for y in range(H)]
            right = [((rip_x(k + 1, y) - 3) if k < 3 else 100, y) for y in range(H - 1, -1, -1)]
            md.polygon(left + right, fill=255)
            u = max(0, i + 1 - (3 - k) * 1.2)
            off = (0, round(0.75 * u * u))
            moved = Image.new("L", (W, H), 0); moved.paste(mask, off)
            picture = Image.new("RGB", (W, H)); picture.paste(struck, off)
            img.paste(picture, (0, 0), moved)
        frames.append(img)
    frames += lift[13:]
    return frames
