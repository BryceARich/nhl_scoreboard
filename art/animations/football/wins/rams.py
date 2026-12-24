"""The Rams' win: two rams back up, charge and butt heads in a flash, then the trophy lift (C1-125)."""

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kit
from kit import W, H

BLUE, GOLD, WHITE, BLACK = (0, 75, 190), (255, 200, 20), (255, 255, 255), (0, 0, 0)
FLEECE, SHADE, FACE, HORN, RIDGE, ROCK = (185, 165, 140), (130, 112, 95), (215, 195, 165), (255, 195, 40), (175, 120, 10), (90, 80, 105)


def peaks(tick):
    """A mountain ledge at dusk, in royal blue."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(28):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 27) for a, b in zip((4, 8, 36), (20, 70, 160))))
    for x, top, half in ((10, 9, 18), (34, 14, 16), (55, 6, 20)):
        d.polygon([(x - half, 27), (x, top), (x + half, 27)], fill=(24, 30, 70))
        d.polygon([(x - 4, top + 5), (x, top), (x + 4, top + 5), (x, top + 4)], fill=(190, 205, 235))
    d.rectangle([0, 27, W - 1, H - 1], fill=ROCK)
    d.line([(0, 27), (W - 1, 27)], fill=(150, 140, 165))
    return img

def ram(img, x, step=None, low=0.0, gallop=False, paw=0.0):
    """Our own ram, side on, facing right; x is the middle of its body. low 0..1 drops the head to butt."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    def leg(hx, off, color, lifted=0.0):
        """One jointed leg."""
        sw = math.sin(step + off) if step is not None else 0.0
        up = max(0.0, math.cos(step + off)) * 2.5 if step is not None else 0.0
        reach = 6 if gallop else 3
        knee = (hx + sw * reach * 0.5 + lifted * 3, 24 - up * 0.5 - lifted * 2)
        foot = (hx + sw * reach + lifted * 2, 29 - up - lifted * 3)
        d.line([(hx, 20), knee, foot], fill=color, width=2, joint="curve")
        d.rectangle([foot[0] - 1, foot[1], foot[0] + 1, foot[1] + 1], fill=(60, 45, 35))
    leg(x - 7, math.pi * (0.2 if gallop else 1), SHADE); leg(x + 5, math.pi * (1.2 if gallop else 1.5), SHADE)
    for cx, cy, r in ((-7, 17, 5.5), (-2, 15, 6), (3, 16, 6), (-3, 19, 5.5), (3, 19, 5)):             # woolly body
        d.ellipse([x + cx - r, cy - r, x + cx + r, cy + r], fill=FLEECE)
    for cx, cy in ((-9, 17), (-4, 13), (1, 14), (-2, 19), (4, 19)):
        d.arc([x + cx - 2, cy - 2, x + cx + 2, cy + 2], 200, 340, fill=SHADE)
    d.ellipse([x - 14, 13, x - 10, 17], fill=WHITE)                                    # white rump and tail
    leg(x - 5, 0 if gallop else 0, FLEECE); leg(x + 7, math.pi * (1.0 if gallop else 0.5), FLEECE, paw)
    hx, hy = x + 9, 11 + low * 4
    d.polygon([(x + 2, 12), (hx - 1, hy - 3), (hx + 1, hy + 4), (x + 7, 20)], fill=FLEECE)     # neck
    stamp(img, layer)
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    # the head, drawn level, then tipped as one piece
    tip = (hx + 10, hy + 6)
    d.polygon([(hx - 3, hy - 4), (hx + 4, hy - 5), (tip[0] + 1, tip[1] - 2), (tip[0], tip[1] + 2), (tip[0] - 4, tip[1] + 3), (hx - 2, hy + 4)], fill=FACE, outline=SHADE)
    d.point((tip[0], tip[1]), fill=(60, 30, 30))
    d.line([(tip[0] - 3, tip[1] + 2), (tip[0], tip[1] + 1)], fill=SHADE)
    # the horn: thick at the brow, sweeping up, back, down and forward to a point under his chin
    spiral = []
    for k in range(33):
        t = k / 32
        a = math.radians(-35 - 275 * t)
        r = 7.4 - 2.6 * t
        spiral.append((hx - 2 + math.cos(a) * r, hy - 1.5 + math.sin(a) * r, 2.2 - 1.4 * t))
    spiral += [(hx + 1 + k, hy + 3 - k * 0.5, 0.7) for k in range(4)]             # the forward flick of the tip
    for grow, color in ((1.0, (20, 10, 4)), (0.0, HORN)):
        for px, py, w in spiral:
            d.ellipse([px - w - grow, py - w - grow, px + w + grow, py + w + grow], fill=color)
    for k in range(4, 30, 4):                                                     # growth rings across it
        px, py, w = spiral[k]
        a = math.radians(-35 - 275 * k / 32)
        d.line([(px - math.cos(a) * w, py - math.sin(a) * w), (px + math.cos(a) * w, py + math.sin(a) * w)], fill=RIDGE)
    d.rectangle([hx - 1, hy - 2, hx, hy - 1], fill=BLACK)                        # the eye, in the curl of the horn
    layer = layer.rotate(-52 * low, resample=Image.NEAREST, center=(hx - 2, hy))   # chin down, horns forward
    stamp(img, layer)

def stamp(img, layer):
    """Paste a transparent layer onto img."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((6, 4, 16), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def pair(tick, x, mirror=None, **pose):
    """Both rams, each the mirror of the other, the left one's body at x."""
    img = peaks(tick)
    left = kit.canvas(); ram(left, x, **pose)
    both = kit.canvas(); ram(both, x, **pose)
    ground = peaks(tick)
    for flip in (False, True):
        layer = kit.canvas(); ram(layer, x, **pose)
        if flip:
            layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
        mask = layer.convert("L").point(lambda v: 255 if v else 0)
        dark = ImageChops.difference(layer, kit.canvas()).convert("L").point(lambda v: 255 if v else 0)
        img.paste(layer, (0, 0), dark)
    return img


def dust(d, x, t):
    """Dust kicked up at x at time t."""
    for k in range(3):
        a = t + k * 3
        px, py, r = x - (a % 7) - k * 3, 28 - (a % 3), 1 + (a % 3) * 0.6
        d.ellipse([px - r, py - r, px + r, py + r], fill=(160, 145, 150))


def scene(team, lift):
    """The whole Rams win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(9):                                             # face to face, heads up
        frames.append(pair(i, 9, low=0.15 if i % 6 < 3 else 0.0))
    for i in range(9):                                             # they back away
        frames.append(pair(9 + i, 9 - 5 * (i + 1) / 9, step=-i * 1.3, low=0.2))
    for i in range(6):                                             # paw the rock and drop their heads
        img = pair(18 + i, 4, low=min(1, (i + 1) / 4), paw=(0.3, 1, 0.3)[i % 3])
        frames.append(img)
    for i, x in enumerate((5, 7, 9, 12)):                         # CHARGE
        img = pair(24 + i, x, step=i * 1.7, low=1, gallop=True); d = ImageDraw.Draw(img)
        dust(d, x - 2, i); dust(d, W - 1 - (x - 2), i)
        frames.append(img)
    CLASH = (31.5, 17)
    def star(d, r, color):
        """A burst of light of size r."""
        d.polygon([(CLASH[0] + math.cos(k * math.tau / 16) * (r if k % 2 == 0 else r * 0.4), CLASH[1] + math.sin(k * math.tau / 16) * (r if k % 2 == 0 else r * 0.4)) for k in range(16)], fill=color)
    for i in range(3):                                             # horn on horn, held a beat
        img = pair(28, 12, low=1); d = ImageDraw.Draw(img)
        for dy in (-1, 1):
            for dx in (-4, 0, 4):
                d.line([(31.5 + dx * 0.5, CLASH[1] + dy * 7), (31.5 + dx, CLASH[1] + dy * (11 + i))], fill=WHITE)
        out = kit.canvas(); out.paste(img, ((2, -2, 1)[i], 0)); frames.append(out)
    for i, r in enumerate((13, 24, 18, 11)):                       # CRACK
        img = pair(28, 12, low=1); d = ImageDraw.Draw(img)
        star(d, r, GOLD); star(d, r * 0.55, WHITE)
        for k in range(2):
            q = r + 5 + k * 6 + i * 3
            d.arc([CLASH[0] - q, CLASH[1] - q, CLASH[0] + q, CLASH[1] + q], 0, 360, fill=WHITE if k else GOLD)
        out = kit.canvas(); out.paste(img, ((3, -3, 2, -1)[i], 0)); frames.append(out)
    for i in range(3):                                             # they hold, shoving, and light splits the middle
        img = pair(32 + i, 12, low=1); d = ImageDraw.Draw(img)
        half = 1 + i
        d.rectangle([32 - half - 1, 0, 31 + half + 1, H - 1], fill=GOLD)
        d.rectangle([32 - half, 0, 31 + half, H - 1], fill=WHITE)
        frames.append(img)
    split = frames[-1]

    lift = shared
    for i, off in enumerate((2, 5, 9, 14, 20, 27, 33)):            # each ram carries its half of the screen away
        img = lift[i].copy()
        img.paste(split.crop((0, 0, 32, H)), (-off, 0)); img.paste(split.crop((32, 0, W, H)), (32 + off, 0))
        frames.append(img)
    frames += lift[7:]
    return frames
