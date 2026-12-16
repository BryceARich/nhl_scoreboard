"""Seattle Kraken: a ship dragged under by tentacles (goal, win), an eye and six tentacles (power play, kill).

Every tentacle is one curve from a base to a pointed tip, drawn as a dim cyan outline around a dark
blue body that thins steadily to the tip, so it reads as a tentacle at every frame.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

SKY, SEA, SEA_HI, SEA_LO = (2, 10, 24), (6, 28, 52), (53, 100, 125), (14, 52, 82)
BODY, OUTLINE, SUCKER = (18, 58, 92), (62, 140, 170), (70, 150, 180)
BACK = (8, 34, 60)  # the dark water that covers the quick intro's panel
ICE, FOAM, RED = (153, 217, 217), (215, 240, 245), (233, 7, 43)
HULL, HULL_EDGE, SAIL, SAIL_SHADE = (96, 62, 54), (160, 120, 100), (205, 220, 228), (140, 158, 172)
ORDER = [1, 4, 6, 3, 5, 2]  # the quick intro: tentacle numbers, in the order they rise
TOP = [2, 3, 1, 6, 4, 5]  # which tentacle ends in each slot at the top (the bottom is 1 2 3 4 5 6)
HORIZON = 18
SHIP_X = 27  # the mast

# Control points (cubic Bezier, base first) for the two tentacles beside the ship, in three poses:
# rising on either side, wrapped over the ship, and dragged under. The right one mirrors the left.
RISE = [(8, 27), (3, 17), (6, 7), (13, 6)]
WRAP = [(8, 27), (6, 12), (22, 0), (31, 11)]
MIDDLE = [(30, 27), (24, 18), (30, 6), (36, 9)]  # a third, central one that joins in late


def mirror(pts):
    return [(W - 1 - x, y) for x, y in pts]


def lerp_pts(a, b, t):
    return [(ax + (bx - ax) * t, ay + (by - ay) * t) for (ax, ay), (bx, by) in zip(a, b)]


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def bezier(p, t):
    """A point on the cubic curve through control points p at t in 0..1, and its direction."""
    u = 1 - t
    x = u**3 * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t**3 * p[3][0]
    y = u**3 * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t**3 * p[3][1]
    dx = 3 * u * u * (p[1][0] - p[0][0]) + 6 * u * t * (p[2][0] - p[1][0]) + 3 * t * t * (p[3][0] - p[2][0])
    dy = 3 * u * u * (p[1][1] - p[0][1]) + 6 * u * t * (p[2][1] - p[1][1]) + 3 * t * t * (p[3][1] - p[2][1])
    return x, y, math.atan2(dy, dx)


def blob(d, x, y, r, fill):
    if r < 0.8:
        d.point((round(x), round(y)), fill=fill)
    else:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def tentacle(d, pts, grow, thick, side=1):
    """Draw a tentacle along the curve `pts`, as far as `grow` (0..1). However far it has grown it
    tapers to a point at its end. `side` picks which side the suckers sit on. Returns the tip, (x, y)."""
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(3))
    steps = max(4, int(length * max(grow, 0.05) / 0.6))
    dots = []
    for n in range(steps + 1):
        u = n / steps
        x, y, a = bezier(pts, grow * u)
        dots.append((x, y, max(0.35, thick * (1 - u) ** 0.85), a, u))
    for x, y, r, a, u in dots:
        blob(d, x, y, r + 1, OUTLINE)
    for x, y, r, a, u in dots:
        blob(d, x, y, r, BODY)
    last = -9
    for x, y, r, a, u in dots:
        if r > 1.4 and u * length - last >= 3.2:  # a sucker every few pixels along the underside
            last = u * length
            d.point((round(x + side * -math.sin(a) * r * 0.5), round(y + side * math.cos(a) * r * 0.5)), fill=SUCKER)
    return dots[-1][0], dots[-1][1]


def eye(d, cx, cy, openness):
    """A red eye with a slit pupil; openness 0 is shut (a lid line), 1 is wide open."""
    if openness <= 0.05:
        d.line([(cx - 8, cy), (cx + 8, cy)], fill=OUTLINE)
        return
    for x in range(-8, 9):
        half = round(4.5 * openness * math.sqrt(max(0.0, 1 - (x / 8.0) ** 2)))
        d.line([(cx + x, cy - half), (cx + x, cy + half)], fill=(120, 20, 30))
        d.point((cx + x, cy - half), fill=OUTLINE)
        d.point((cx + x, cy + half), fill=OUTLINE)
    r = max(1, round(3.2 * openness))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.line([(cx, cy - max(1, round(3 * openness))), (cx, cy + max(1, round(3 * openness)))], fill=BLACK)


class Kraken(Team):
    name = "kraken"
    colors = Colors(primary=ICE, secondary=(235, 252, 252), outline=RED, highlight=(240, 255, 255))

    def __init__(self):
        rng = random.Random(11)
        self.rng = rng
        self.bubbles = [(rng.randrange(W), rng.randrange(H), rng.choice([1, 1, 2])) for _ in range(14)]
        self.quick = False  # set by intro() and quick_intro(); uncover() has no event argument

    # --- The night sea -------------------------------------------------------------------------

    def _ship(self, angle, dy):
        """The ship as a transparent layer, tilted by `angle` degrees (negative leans it forward)."""
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.polygon([(12, HORIZON - 2), (41, HORIZON - 2), (37, HORIZON + 3), (16, HORIZON + 3)], fill=HULL)
        d.line([(12, HORIZON - 2), (41, HORIZON - 2)], fill=HULL_EDGE)
        d.line([(SHIP_X, 5), (SHIP_X, HORIZON - 2)], fill=HULL_EDGE)
        d.polygon([(SHIP_X + 1, 6), (SHIP_X + 1, HORIZON - 4), (38, HORIZON - 4)], fill=SAIL)
        d.polygon([(SHIP_X - 1, 8), (SHIP_X - 1, HORIZON - 4), (18, HORIZON - 4)], fill=SAIL_SHADE)
        d.rectangle([SHIP_X, 3, SHIP_X + 3, 4], fill=RED)  # the flag: the one red accent
        d.point((13, HORIZON - 3), fill=(255, 200, 90))  # a lantern at the stern
        layer = layer.rotate(angle, resample=Image.NEAREST, center=(SHIP_X, HORIZON))
        return layer, dy

    def _water(self, img, tick, level=HORIZON):
        """Dim everything under `level` with sea, so what is below reads as under the water."""
        d = ImageDraw.Draw(img)
        veil = Image.new("RGB", (W, H - level), SEA)
        img.paste(veil, (0, level), Image.new("L", veil.size, 175))
        for x in range(W):
            y = level + round(1.2 * math.sin(x * 0.45 + tick * 0.9))
            d.point((x, y), fill=SEA_HI)
            if (x + tick) % 5:
                d.point((x, y + 1), fill=SEA_LO)

    def _night(self, tick, angle=0.0, dy=0):
        """The sky and ship with no sea; _water goes over the top once the tentacles are drawn."""
        img = kit.canvas(SKY)
        d = ImageDraw.Draw(img)
        for i, (x, y) in enumerate([(4, 3), (11, 9), (33, 3), (46, 7), (53, 2), (60, 10), (21, 5)]):
            d.point((x, y), fill=(90, 100, 130) if (tick + i) % 7 else (230, 240, 255))
        d.rectangle([0, HORIZON, W - 1, H - 1], fill=SEA)
        layer, dy = self._ship(angle, dy)
        img.paste(layer, (0, dy), layer)
        return img

    def _frame(self, tick, poses, angle=0.0, dy=0, foam=0):
        """One frame: the ship, then each (pose, grow) tentacle, then the water over both."""
        img = self._night(tick, angle, dy)
        d = ImageDraw.Draw(img)
        for pts, grow, side in poses:
            if grow > 0:
                tentacle(d, pts, grow, 2.6, side)
        self._water(img, tick)
        d = ImageDraw.Draw(img)
        for k in range(foam):  # specks of foam where the ship went down
            d.point((14 + (k * 7) % 27 + self.rng.randrange(-1, 2), HORIZON - self.rng.randrange(0, 3)), fill=FOAM)
        return img

    def _foam(self, img, level, tick):
        """A wall of white foam from `level` down to the bottom, with a scalloped top edge."""
        d = ImageDraw.Draw(img)
        for x in range(-4, W + 8, 6):
            y = round(level + 3 * math.sin(x * 0.7 + tick * 1.3) + 4)
            d.ellipse([x - 7, y - 6, x + 6, y + 7], fill=ICE)
            d.ellipse([x - 7, y - 7, x + 6, y + 6], fill=FOAM)
        if level + 6 <= H - 1:
            d.rectangle([0, max(0, round(level + 6)), W - 1, H - 1], fill=FOAM)

    # --- Intros ----------------------------------------------------------------------------------

    def intro(self):
        """Ship and tentacles: two tentacles rise, wrap the ship and tilt it, then drag it under;
        a wall of foam covers the panel."""
        self.quick = False
        left_rise, right_rise = RISE, mirror(RISE)
        left_wrap, right_wrap = WRAP, mirror(WRAP)
        frames = []
        for i in range(6):  # a calm night; the ship bobs
            frames.append(self._frame(i, [], 0, round(math.sin(i * 0.9))))
        for i in range(6):  # tentacles rise either side
            g = (i + 1) / 6
            frames.append(self._frame(i + 6, [(left_rise, g, 1), (right_rise, g, -1)], 0, round(math.sin(i))))
        for i in range(8):  # they wrap the ship, which tilts
            t = smooth((i + 1) / 8)
            poses = [(lerp_pts(left_rise, left_wrap, t), 1.0, 1), (lerp_pts(right_rise, right_wrap, t), 1.0, -1)]
            if i > 3:
                poses.append((MIDDLE, min(1.0, (i - 3) / 3), 1))
            frames.append(self._frame(i + 12, poses, -30 * t, round(4 * t)))
        for i in range(8):  # the ship is dragged under
            t = (i + 1) / 8
            down = round(26 * t)
            poses = [([(x, y + down) for x, y in left_wrap], 1.0, 1), ([(x, y + down) for x, y in mirror(left_wrap)], 1.0, -1)]
            if i < 6:
                poses.append(([(x, y + down) for x, y in MIDDLE], 1.0, 1))
            frames.append(self._frame(i + 20, poses, -30 - 12 * t, 4 + down, foam=min(8, i * 2)))
        base = frames[-1]
        for i in range(7):  # a wall of foam covers it all
            f = base.copy()
            self._foam(f, H + 6 - (H + 16) * (i + 1) / 7, i)
            frames.append(f)
        return frames + [kit.canvas(FOAM)] * 2

    def _strips(self, tick, grows, under=None):
        """Six thick tentacles: slots 1..6 along the bottom, a different order along the top, so they cross."""
        img = under if under is not None else kit.canvas()
        d = ImageDraw.Draw(img)
        for k in range(6):
            if grows[k] <= 0:
                continue
            bx = 5.3 + 10.6 * k
            tx = 5.3 + 10.6 * TOP.index(k + 1)
            a = (6 if k % 2 else -6) + 1.2 * math.sin(tick * 0.9 + k * 1.7)
            pts = [(bx, H + 5), (bx + a, H * 0.65), (tx - a, H * 0.2), (tx, -2)]
            tentacle(d, pts, grows[k], 5.0, 1 if tx >= bx else -1)
        return img

    def quick_intro(self):
        """A red eye blinks in the dark, then six tentacles rise (in the order 1,4,6,3,5,2) and cover it."""
        self.quick = True
        frames = []
        for o in (0.5, 1.0, 0.0, 1.0):  # the eye opens, then blinks
            img = kit.canvas()
            eye(ImageDraw.Draw(img), 32, 16, o)
            frames.append(img)
        start = {t - 1: n for n, t in enumerate(ORDER)}
        for i in range(9):
            grows = [max(0.0, min(1.0, (i - start[k] + 1) / 4)) for k in range(6)]
            img = kit.canvas()
            if i < 5:  # the eye is still there until the tentacles reach it
                eye(ImageDraw.Draw(img), 32, 16, 1.0)
            frames.append(self._strips(i, grows, under=img))
        return frames + [kit.canvas(BACK)]

    # --- Uncovering the card -----------------------------------------------------------------------

    def uncover(self, card, progress):
        if self.quick:
            self._drag_down(card, progress)
        else:
            self._sink(card, progress)

    def _drag_down(self, card, progress):
        """The six tentacles from the intro, still rising from the bottom, hook the dark cover's top
        edge and pull it down off the bottom of the panel. They shorten as it goes."""
        edge = -2 + (H + 8) * progress**1.2
        top = max(0, round(edge))
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        if top <= H - 1:
            d.rectangle([0, top, W - 1, H - 1], fill=BACK)
            d.line([(0, top), (W - 1, top)], fill=SEA_HI)
        tip_y = edge - 2
        if tip_y < H + 2:
            for k in range(6):
                bx = 5.3 + 10.6 * k
                tx = 5.3 + 10.6 * TOP.index(k + 1)
                a = (6 if k % 2 else -6) + 1.2 * math.sin(progress * 9 + k * 1.7)
                rise = H + 5 - tip_y
                pts = [(bx, H + 5), (bx + a, H + 5 - rise * 0.35), (tx - a, H + 5 - rise * 0.75), (tx, tip_y)]
                tentacle(d, pts, 1.0, 4.4, 1 if tx >= bx else -1)
        card.paste(img, (0, 0), self._cover_mask(img))

    def _sink(self, card, progress):
        """The foam drains away down the panel as the tentacles sink back in the same shuffled order."""
        foam = kit.canvas()
        self._foam(foam, -8 + (H + 18) * progress, int(progress * 10))
        start = {t - 1: n for n, t in enumerate(ORDER)}
        grows = [max(0.0, min(1.0, 1 - (progress * 1.5 - start[k] * 0.1) / 0.7)) for k in range(6)]
        cover = self._strips(int(progress * 10), grows, under=foam)
        card.paste(cover, (0, 0), self._cover_mask(cover))

    @staticmethod
    def _cover_mask(cover):
        """Everything but pure black belongs to the cover."""
        return cover.convert("L").point(lambda v: 255 if v else 0)

    # --- Card styling ------------------------------------------------------------------------------

    def background(self, img, tick):
        """Bubbles drifting up behind the letters."""
        d = ImageDraw.Draw(img)
        for x, y, s in self.bubbles:
            d.point(((x + (tick // 3) % 2) % W, (y - tick * s) % H), fill=(40, 100, 130))

    def foreground(self, img, tick):
        """A wave strip along the bottom edge."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 3 + round(1.1 * math.sin(x * 0.6 + tick * 0.9))
            d.line([(x, top), (x, H - 1)], fill=SEA_HI)
            d.point((x, top), fill=ICE)
