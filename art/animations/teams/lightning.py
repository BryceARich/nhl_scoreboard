"""Tampa Bay Lightning: a storm over the bay that ends in a strike on the water, and a bolt from the top."""
import math
import random
from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

SKY, CLOUD, CLOUD_EDGE, GLOW = (3, 8, 22), (30, 38, 70), (78, 94, 140), (110, 150, 235)
SEA, SEA_HI, SIL = (4, 14, 36), (36, 80, 150), (8, 18, 30)
WHITE, BLUE, BOLT_GLOW = (240, 245, 255), (25, 85, 205), (70, 120, 235)
HORIZON = 21
WINDOWS = [(11, 14), (21, 12), (35, 11), (39, 12), (47, 13), (57, 15)]


PALE = (150, 185, 255)


def bolt_segments(rng, x0, y0, x1, y1, depth=0):
    """A jagged strike from (x0, y0) to (x1, y1) with branches: a list of (x, y, x2, y2, u, main).

    u is how far down the main bolt a segment is (0 to 1); branches have main False.
    """
    segs, pts = [], [(x0, y0)]
    n = max(3, int(abs(y1 - y0) / 3))
    for i in range(1, n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + rng.uniform(-3, 3) * (1 - t * 0.6), y0 + (y1 - y0) * t))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        segs.append((a[0], a[1], b[0], b[1], i / n, depth == 0))
    if depth < 2:
        for i in range(2, n - 1):
            if rng.random() < (0.55 if depth == 0 else 0.25):
                bx, by = pts[i]
                side = rng.choice([-1, 1])
                segs += bolt_segments(rng, bx, by, bx + side * rng.uniform(5, 13), by + rng.uniform(5, 11), depth + 1)
    return segs


def draw_bolt(d, segs, reach):
    """Draw segments whose start is above `reach` (a y).

    The main bolt is two pixels wide (white beside pale blue) for its first half, thins to one pixel by
    alternating rows, and ends in a single white pixel. Branches are one white pixel wide.
    """
    for x0, y0, x1, y1, u, main in segs:
        if y0 > reach:
            continue
        steps = max(1, int(math.hypot(x1 - x0, min(y1, reach) - y0) * 2))
        for k in range(steps + 1):
            t = k / steps
            x, y = round(x0 + (x1 - x0) * t), round(y0 + (min(y1, reach) - y0) * t)
            d.point((x, y), fill=WHITE)
            wide = main and (u < 0.5 or (u < 0.75 and y % 2 == 0))
            if wide:
                d.point((x + 1, y), fill=PALE)


def flash(img, amount):
    """The image blended toward white by `amount` (0 to 1)."""
    return Image.blend(img, kit.canvas(WHITE), amount)


class Lightning(Team):
    name = "lightning"
    colors = Colors(primary=BLUE, secondary=(110, 160, 255), outline=WHITE, highlight=(200, 225, 255))

    def __init__(self):
        self.rng = random.Random(23)
        self.main = bolt_segments(random.Random(5), 34, 5, 28, HORIZON, 0)
        self.land = [s for s in self.main if s[5]][-1][2]
        self.quick_bolt = bolt_segments(random.Random(9), 26, 0, 38, H, 0)
        self.drops = [(self.rng.randrange(W), self.rng.randrange(H)) for _ in range(16)]

    # --- the scene -----------------------------------------------------------------------------
    def _scene(self, tick, dark=0.0, glow=None):
        img = kit.canvas(SKY); d = ImageDraw.Draw(img)
        for i, (x, y) in enumerate([(5, 2), (52, 3), (60, 8), (20, 1)]):
            d.point((x, y), fill=(60, 70, 100) if (tick + i) % 6 else (180, 200, 255))
        bottom = 6 + round(4 * dark)
        if glow is not None:                                               # lightning flickering inside the cloud
            d.ellipse([glow - 11, bottom - 9, glow + 11, bottom + 2], fill=GLOW)
        for k, cx in enumerate(range(-4, W + 8, 8)):                      # the cloud bank, drifting
            x = cx + round(2 * math.sin(tick * 0.3 + k)) - (tick // 3) % 3
            y = bottom - 2 * (k % 2)
            d.ellipse([x - 7, y - 9, x + 7, y + 3], fill=CLOUD)
            d.arc([x - 7, y - 9, x + 7, y + 3], 200, 340, fill=CLOUD_EDGE)
        d.rectangle([0, HORIZON, W - 1, H - 1], fill=SEA)
        for x in range(W):                                                 # the far shoreline's edge
            d.point((x, HORIZON), fill=(24, 56, 110))
        for r, y in enumerate(range(HORIZON + 1, H)):                      # rows of short waves rolling right to left
            speed = 0.5 + 0.25 * r
            for k in range(5 if r < 3 else 4):
                spacing = 14 + (r * 5) % 7
                x = round((k * spacing + (r * r * 5 + r * 11) % 17 - tick * speed) % (W + 8)) - 4
                crest = (60, 112, 184) if r % 2 else (40, 88, 160)
                d.line([(x, y), (x + 2 + r % 2, y)], fill=crest)              # the wave's body
                d.point((x - 1, y - 1), fill=crest)                           # its curl, leaning left
                d.point((x - 1, y), fill=(18, 42, 90))                        # the shadow under the curl
        for x, y in WINDOWS:                                               # the towers' lights, rippling
            for k in range(1, 6, 2):
                d.point((x + round(1.2 * math.sin(tick * 0.9 + k + x)), HORIZON + k), fill=(130, 100, 46))
        self._skyline(d)
        return img, d

    def _skyline(self, d):
        tops = [(0, 5, 17), (6, 9, 14), (10, 15, 12), (16, 19, 16), (20, 24, 10), (25, 29, 15), (30, 33, 13),
                (34, 40, 9), (41, 45, 14), (46, 50, 11), (51, 55, 16), (56, 60, 13), (61, 63, 17)]
        for x0, x1, y in tops:                                             # the towers along the far shore
            d.rectangle([x0, y, x1, HORIZON - 1], fill=SIL)
            d.line([(x0, y), (x1, y)], fill=(40, 56, 84))
        for x, y in [(11, 14), (13, 17), (21, 12), (22, 16), (35, 11), (37, 15), (39, 12), (47, 13), (52, 18), (57, 15)]:
            d.point((x, y), fill=(210, 170, 70))                           # lit windows
        for px, flip in ((4, 1), (59, -1)):                                # palms at each side
            d.line([(px, 29), (px + flip, 23), (px + 2 * flip, 17), (px + 2 * flip, 13)], fill=(26, 20, 22), width=2)
            for ang in (-160, -125, -90, -55, -20, 15, 195):
                a = math.radians(ang)
                tip = (px + 2 * flip + 7 * math.cos(a), 13 + 5 * math.sin(a) + 3)
                d.line([(px + 2 * flip, 13), tip], fill=(18, 78, 44), width=1)
                d.point((round(tip[0]), round(tip[1])), fill=(30, 110, 60))

    # --- intros --------------------------------------------------------------------------------
    def intro(self):
        frames = []
        for i in range(6):
            frames.append(self._scene(i, 0.1 * i / 5)[0])                  # a calm night, clouds drift
        for i in range(6):
            frames.append(self._scene(i + 6, 0.2 + 0.8 * (i + 1) / 6, glow=(20 if i % 3 == 1 else 46) if i > 1 else None)[0])
        for i, gx in enumerate((14, 50)):
            frames.append(self._scene(i + 12, 1.0, glow=gx)[0])             # flickers before the strike
        for reach, amt in ((11, 0.0), (HORIZON, 0.1), (HORIZON, 0.25), (HORIZON, 0.0), (HORIZON, 0.2)):   # the strike
            f, d = self._scene(14, 1.0, glow=28)
            draw_bolt(d, self.main, reach)
            if reach >= HORIZON:                                            # it lands on one point of the water
                ix, iy = round(self.land), HORIZON
                d.point((ix, iy), fill=WHITE)
                d.point((ix - 2, iy + 1), fill=SEA_HI); d.point((ix + 2, iy + 1), fill=SEA_HI)
            frames.append(flash(f, amt))
        for amt in (0.5, 0.85):                                             # the flash takes the panel
            f, d = self._scene(14, 1.0)
            draw_bolt(d, self.main, HORIZON)
            frames.append(flash(f, amt))
        return frames + [kit.canvas(WHITE)] * 2

    def quick_intro(self):
        """A strike from the top: it forks as it falls, then the flash takes the panel."""
        frames = []
        for reach, amt in ((5, 0.0), (9, 0.0), (14, 0.0), (20, 0.05), (26, 0.1), (H, 0.2)):
            f = kit.canvas(); d = ImageDraw.Draw(f)
            draw_bolt(d, self.quick_bolt, reach)
            frames.append(flash(f, amt))
        for amt in (0.6, 0.9):
            f = kit.canvas(); d = ImageDraw.Draw(f)
            draw_bolt(d, self.quick_bolt, H)
            frames.append(flash(f, amt))
        return frames + [kit.canvas(WHITE)]

    def uncover(self, card, progress):
        """The white flash fades into the card."""
        card.paste(flash(card.copy(), max(0.0, 1 - progress * 1.15)))

    # --- card ----------------------------------------------------------------------------------
    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for x, y in self.drops:
            d.point(((x - tick) % W, (y + tick * 2) % H), fill=(40, 70, 130))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 3 + round(1.1 * math.sin(x * 0.6 + tick * 0.9))
            d.line([(x, top), (x, H - 1)], fill=(20, 50, 110))
            d.point((x, top), fill=(120, 170, 240))
