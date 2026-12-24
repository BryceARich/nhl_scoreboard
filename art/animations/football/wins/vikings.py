"""The Vikings' win: a longship lands and a viking blows a great horn, then the trophy lift (C1-118)."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
import tables
from kit import W, H

ACCENT = tables.football_teams()["nfl/vikings"][1]
PURPLE, GOLD, WHITE, BLACK = (105, 50, 170), ACCENT, (255, 255, 255), (0, 0, 0)
WOOD, DARKWOOD, SKIN, BEARD, IRON = (150, 90, 40), (85, 48, 22), (220, 155, 115), (210, 100, 20), (170, 178, 190)


def fjord(tick, pan=0):
    """Dusk over the water, a shore that comes into view as pan grows."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(22):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 21) for a, b in zip((16, 4, 44), (170, 70, 110))))
    d.ellipse([6, 12, 20, 26], fill=(255, 170, 70))
    for x, top, half in ((20, 9, 16), (42, 13, 14), (68, 7, 18)):
        d.polygon([(x - half, 22), (x, top), (x + half, 22)], fill=(52, 24, 82))
    d.rectangle([0, 22, W - 1, H - 1], fill=(22, 30, 80))
    for k in range(16):
        x, y = (k * 13 + tick * (1 + k % 2)) % (W + 6) - 3, 23 + k % 9
        d.line([(x, y), (x + 3, y)], fill=(80, 90, 170))
    shore = 64 - pan                                              # the beach he lands on
    d.polygon([(shore + 6, 27), (shore + 18, 25), (W + 4, 25), (W + 4, H), (shore - 4, H)], fill=(120, 90, 70))
    return img

def outlined(img, layer):
    """Paste a layer onto img with an outline round it."""
    mask = layer.convert("L").point(lambda v: 255 if v else 0)
    img.paste((8, 4, 10), (0, 0), mask.filter(ImageFilter.MaxFilter(3))); img.paste(layer, (0, 0), mask)

def longship(img, x, y, tick, rowing=True):
    """Our own longship, side on, bow to the right; x is its middle, y its deck."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    d.line([(x, y), (x, y - 17)], fill=WOOD, width=2)
    d.line([(x - 12, y - 17), (x + 12, y - 17)], fill=WOOD)
    for k in range(6):                                            # striped sail
        d.polygon([(x - 12 + k * 4, y - 16), (x - 8 + k * 4, y - 16), (x - 7 + k * 4, y - 5), (x - 11 + k * 4, y - 5)], fill=PURPLE if k % 2 == 0 else (225, 215, 200))
    d.polygon([(x - 22, y - 2), (x + 22, y - 2), (x + 17, y + 6), (x - 16, y + 6)], fill=WOOD)
    d.line([(x - 19, y + 2), (x + 19, y + 2)], fill=DARKWOOD)
    d.line([(x + 21, y - 2), (x + 26, y - 9), (x + 25, y - 13)], fill=WOOD, width=3)       # dragon neck
    d.polygon([(x + 23, y - 15), (x + 30, y - 13), (x + 29, y - 11), (x + 24, y - 11)], fill=GOLD)
    d.point((x + 25, y - 14), fill=(255, 40, 30))
    d.line([(x - 21, y - 2), (x - 26, y - 8), (x - 23, y - 11)], fill=WOOD, width=3)       # curled stern
    for k, sx in enumerate(range(-15, 18, 7)):                    # shields
        d.ellipse([x + sx - 2.5, y - 4, x + sx + 2.5, y + 1], fill=GOLD if k % 2 else PURPLE, outline=IRON)
    outlined(img, layer)
    d = ImageDraw.Draw(img)
    sweep = math.sin(tick * 0.9) * 4 if rowing else 3
    for sx in (-12, -4, 4, 12):
        d.line([(x + sx, y + 4), (x + sx - 3 + sweep, y + 10)], fill=DARKWOOD)

def viking(img, x, y, step=None, raise_=0.0, blow=0.0, s=1.0):
    """Our own viking, side on, facing right, hips at (x, y). raise_ 0..1 lifts the great horn to his mouth."""
    layer = kit.canvas(); d = ImageDraw.Draw(layer)
    x0, y0 = 32, 20
    for off, color in ((math.pi, (70, 45, 35)), (0.0, (115, 75, 50))):
        sw = math.sin(step + off) if step is not None else (0.6 if off else -0.6)
        up = max(0.0, math.cos(step + off)) * 2 if step is not None else 0
        foot = (x0 + sw * 4, y0 + 9 - up)
        d.line([(x0, y0), (x0 + sw * 2 + 1, y0 + 5 - up * 0.5), foot], fill=color, width=3, joint="curve")
        d.line([foot, (foot[0] + 2, foot[1])], fill=DARKWOOD, width=2)
    d.polygon([(x0 - 4, y0 - 9), (x0 - 9, y0 + 3), (x0 - 3, y0 + 1)], fill=PURPLE)            # cloak
    lean = -blow * 1.5
    d.polygon([(x0 - 3, y0 + 1), (x0 + 4, y0 + 1), (x0 + 5 + lean, y0 - 9), (x0 - 4 + lean, y0 - 9)], fill=(150, 100, 60))
    d.line([(x0 - 3, y0 - 1), (x0 + 4, y0 - 1)], fill=GOLD, width=2)
    hx, hy = x0 + 1 + lean * 2, y0 - 13
    d.ellipse([hx - 3, hy - 2, hx + 3, hy + 4], fill=SKIN)
    d.polygon([(hx - 2, hy + 2), (hx + 4, hy + 2), (hx + 3, hy + 8), (hx + 1, hy + 6)], fill=BEARD)
    d.pieslice([hx - 4, hy - 4, hx + 4, hy + 3], 180, 360, fill=IRON)
    d.line([(hx - 4, hy - 1), (hx + 4, hy - 1)], fill=GOLD)
    for side in (-1, 1):
        d.line([(hx + side * 3, hy - 2), (hx + side * 6, hy - 3), (hx + side * 6, hy - 6)], fill=(245, 235, 205), width=2)
    d.point((hx + 2, hy + 1), fill=BLACK)
    # the great horn: carried low, then swung up to his lips
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * raise_, a[1] + (b[1] - a[1]) * raise_)
    tip = mix((x0 + 2, y0), (hx + 4, hy + 2))
    mid = mix((x0 + 9, y0 + 3), (hx + 12, hy + 5))
    end = mix((x0 + 14, y0 - 1), (hx + 17, hy - 4))
    for width, pts in ((2, (tip, mid)), (4, (mid, ((mid[0] + end[0]) / 2 + 1, (mid[1] + end[1]) / 2))), (6, (((mid[0] + end[0]) / 2 + 1, (mid[1] + end[1]) / 2), end))):
        d.line(pts, fill=(235, 220, 185), width=width)
    d.ellipse([end[0] - 2, end[1] - 4, end[0] + 2, end[1] + 3], fill=GOLD, outline=(160, 110, 20))
    hand = mix((x0 + 8, y0 + 1), (hx + 10, hy + 6))
    d.line([(x0 + 2 + lean, y0 - 7), hand], fill=SKIN, width=2)
    big = layer.resize((round(W * s), round(H * s)), Image.NEAREST)
    moved = kit.canvas(); moved.paste(big, (round(x - x0 * s), round(y - y0 * s)))
    outlined(img, moved)
    return (x + (end[0] - x0) * s, y + (end[1] - y0) * s)


def scene(team, lift):
    """The whole Vikings win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(14):                                            # she rows in
        img = fjord(i, pan=round(26 * (i + 1) / 14))
        longship(img, -8 + i * 2, 20 + round(math.sin(i * 0.8)), i)
        frames.append(img)
    for i in range(5):                                             # and runs up the beach
        img = fjord(14 + i, pan=28 + i * 5)
        longship(img, 19 - i * 4, 20 + (1 if i == 1 else 0), 14, rowing=False)
        frames.append(img)
    for i in range(9):                                             # he strides ashore
        img = fjord(19 + i, pan=48)
        longship(img, -1 - i * 2, 20, 14, rowing=False)
        viking(img, 14 + i * 2.2, 21, step=i * 1.2)
        frames.append(img)
    for i, r in enumerate((0.3, 0.65, 1, 1, 1)):                    # up comes the horn
        img = fjord(28 + i, pan=48); longship(img, -19, 20, 14, rowing=False)
        viking(img, 32 - i * 2, 21 + i * 0.5, raise_=r, s=1.0 + 0.06 * i)
        frames.append(img)
    def call(i, blow=1.0):
        """The horn being blown at frame i, and where its mouth is."""
        img = fjord(33 + i, pan=48); longship(img, -19, 20, 14, rowing=False)
        mouth = viking(img, 23 + (i % 2), 23, raise_=1, blow=blow, s=1.25)
        return img, mouth

    def rings(d, c, i, grow=1.0):
        """Sound or shock rings spreading out."""
        for k in range(3):
            r = (4 + (i * 5 + k * 11) % 33) * grow
            d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], -60, 60, fill=GOLD if k % 2 else WHITE, width=1)
    for i in range(12):                                            # BWAAAM
        img, mouth = call(i)
        rings(ImageDraw.Draw(img), mouth, i)
        out = kit.canvas(); out.paste(img, ((-1) ** i if i > 2 else 0, 0)); frames.append(out)

    lift = shared
    for i, r in enumerate((5, 10, 17, 25, 34, 45, 58, 74)):          # one last great ring rolls out, the trophy inside it
        img, mouth = call(12 + i)
        hole = Image.new("L", (W, H), 0)
        box = [mouth[0] - r, mouth[1] - r, mouth[0] + r, mouth[1] + r]
        ImageDraw.Draw(hole).ellipse(box, fill=255)
        img.paste(lift[i], (0, 0), hole)
        d = ImageDraw.Draw(img)
        d.ellipse(box, outline=GOLD, width=2)
        d.ellipse([box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4], outline=WHITE)
        frames.append(img)
    frames += lift[8:]
    return frames
