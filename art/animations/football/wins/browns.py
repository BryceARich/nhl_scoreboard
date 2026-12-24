"""The Browns' win: a big dog races in with a bone, skids and barks, then the trophy lift (C1-101)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/browns"]
ORANGE, BROWN, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
FUR, DARK, TAN, TONGUE, BONE = (185, 115, 45), (105, 62, 22), (225, 170, 100), (255, 100, 130), (245, 240, 220)

def backdrop(tick):
    """The setting behind the action at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(25):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 24) for a, b in zip((40, 14, 4), (200, 70, 6))))
    for x in range(1, W, 4):                             # the crowd's wall behind
        d.line([(x, 17), (x, 24)], fill=(90, 40, 12))
    d.line([(0, 17), (W - 1, 17)], fill=(90, 40, 12))
    d.rectangle([0, 25, W - 1, H - 1], fill=(20, 80, 30))
    d.line([(0, 25), (W - 1, 25)], fill=(120, 160, 120))
    return img

def bone(d, x, y):
    """A dog bone at (x, y)."""
    d.line([(x - 4, y), (x + 4, y)], fill=BONE, width=2)
    for ex in (x - 5, x + 5):
        for ey in (y - 1, y + 2):
            d.ellipse([ex - 1, ey - 1, ex + 1, ey + 1], fill=BONE)

def dog(d, x, y, phase=None, lean=0.0, mouth=0.0, holding=True, wag=0):
    """Our own bulldog facing right: stubby legs, barrel chest, a big flat-faced head with jowls and an underbite.
    Its chest is at x, its paws on row y. lean > 0 drops the rump in a skid; mouth 0..1 opens the jaws."""
    by = y - 8 + lean
    d.line([(x - 18, by - 3 + lean * 2), (x - 21, by - 5 - wag + lean * 2)], fill=FUR, width=3)   # stub tail
    reach = math.sin(phase) if phase is not None else 0
    for hx, dx, color in ((x - 13, -reach * 3, DARK), (x + 1, reach * 3, DARK), (x - 16, reach * 3, FUR), (x - 3, -reach * 3, FUR)):
        front = hx > x - 9
        foot = hx + dx + (lean * 5 if front else lean * 2)
        rise = 2 if phase is not None and ((dx > 0) == (math.cos(phase) > 0)) else 0
        bow = 2 if front else 0                                                                    # bowed front legs
        d.line([(hx, by + 2), (hx + bow, y - 3), (foot, y - 1 - rise)], fill=color, width=4)
        d.rectangle([foot - 2, y - 1 - rise, foot + 3, y - rise], fill=WHITE if color == FUR else TAN)
    d.ellipse([x - 19, by - 6 + lean * 2, x - 7, by + 4 + lean * 2], fill=FUR)                     # small rump
    d.polygon([(x - 15, by - 5 + lean * 2), (x - 2, by - 8), (x + 2, by + 4), (x - 13, by + 3 + lean * 2)], fill=FUR)
    d.ellipse([x - 10, by - 9, x + 6, by + 5], fill=FUR)                                           # barrel chest
    d.ellipse([x - 3, by - 3, x + 5, by + 5], fill=WHITE)
    d.ellipse([x - 13, by - 7, x - 7, by - 2], fill=DARK)                                          # saddle patch
    d.line([(x - 6, by - 4), (x + 2, by + 1)], fill=ORANGE, width=3)                               # spiked collar
    for k in range(3):
        d.point((x - 6 + k * 3, by - 4 + k * 2), fill=WHITE)
    left, top = x - 5, by - (16 if mouth else 15)
    head(d, left, top, mouth > 0)
    if holding:
        mx, my = left + 9, top + 12                                                                # a long bone held crosswise
        d.line([(mx - 11, my - 1), (mx + 11, my - 1)], fill=BLACK)
        d.line([(mx - 11, my + 2), (mx + 11, my + 2)], fill=BLACK)
        d.line([(mx - 11, my), (mx + 11, my)], fill=BONE, width=2)
        for ex in (mx - 12, mx + 12):
            for ey in (my - 1, my + 2):
                d.ellipse([ex - 1, ey - 1, ex + 1, ey + 1], fill=BONE)

# A bulldog face turned to us, drawn as its left half and mirrored about the last column.
SHUT = [".DDD......", "DDDDFFFFFW", "DDDFFFFFWW", "DDFDDDFFWW", ".FFFWKKFWW", ".FFFWWKFWW", "FFFFFFFWKK",
        "FFFWWWWWKK", "FFWWWWWWWD", "FWWWWWWDDW", "FWWWWDDTTT", ".WWWDTWTTT", "..WW.TTTTT", "......TTTT"]
BARK = SHUT[:9] + ["FWWWWDDDDD", "FWWWDRRRRR", ".WWWRWRRRR", ".WW.RWRPPP", "....TRRPPP", ".....TTTTT"]
INKS = {"D": DARK, "F": FUR, "W": WHITE, "K": BLACK, "T": TAN, "R": (110, 10, 20), "P": TONGUE}

def head(d, x, y, barking):
    """The dog's head at (x, y), mouth open when barking."""
    for j, row in enumerate(BARK if barking else SHUT):
        for i, c in enumerate(row + row[-2::-1]):
            if c != ".":
                d.point((x + i, y + j), fill=INKS[c])


def scene(team, lift):
    """The whole Browns win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i in range(12):                                      # races in with the bone
        t = (i + 1) / 12
        img = backdrop(i); d = ImageDraw.Draw(img)
        x = -6 + 36 * t
        dog(d, x, 29 - abs(math.sin(i * 1.2)) * 2, phase=i * 1.2, wag=i % 2 * 2)
        frames.append(img)
    for i in range(8):                                       # the skid, throwing turf
        t = (i + 1) / 8
        img = backdrop(12 + i); d = ImageDraw.Draw(img)
        x = 30 + 8 * (1 - (1 - t) ** 2)
        dog(d, x, 29, lean=1 - max(0, t - 0.7) * 3, wag=i % 2)
        rng = random.Random(i)
        for n in range(int(34 * (1 - t * 0.6))):
            d.point((x + rng.uniform(4, 22), 29 - rng.uniform(0, 9) * (1 - t * 0.5)), fill=((60, 150, 60), TAN, DARK)[n % 3])
        frames.append(img)
    for i in range(4):                                       # drops the bone
        img = backdrop(20 + i); d = ImageDraw.Draw(img)
        dog(d, 38, 29, holding=False, wag=i % 2 * 3)
        bone(d, 49, min(29, 21 + i * 4))
        frames.append(img)
    for i in range(18):                                      # two barks
        img = backdrop(24 + i); d = ImageDraw.Draw(img)
        open_ = 1.0 if i % 9 < 5 else 0.0
        shake = (i % 2) * 2 - 1 if open_ else 0
        dog(d, 38 + shake, 29, mouth=open_, holding=False, wag=(i // 2) % 2 * 3)
        bone(d, 49, 29)
        if open_:
            for k in range(3):
                r = 4 + ((i % 9) + k * 2) * 2
                d.arc([51 - r, 11 - r, 51 + r, 11 + r], -40, 40, fill=(WHITE, ORANGE, WHITE)[k], width=1)
        frames.append(img)
    loud = frames[-6]

    lift = shared
    for i in range(10):                                      # the last bark rings out and opens onto the trophy
        img = loud.copy(); r = 8 + i * 8
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).ellipse([52 - r, 11 - r, 52 + r, 11 + r], fill=255)
        img.paste(lift[i], (0, 0), mask)
        d = ImageDraw.Draw(img)
        for k, color in ((0, WHITE), (2, ORANGE)):
            d.ellipse([52 - r - k, 11 - r - k, 52 + r + k, 11 + r + k], outline=color)
        frames.append(img)
    frames += lift[10:]
    return frames
