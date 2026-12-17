"""Washington Capitals: a bald eagle, in red, white and blue.

Long intro (goal, win): a bald eagle soars past the Washington Monument and the Capitol above the reflecting pool, turns
head-on and dives at the screen, talons out; a flash, then the talons rip three gashes that widen onto the card.
Quick intro (power play, penalty kill): a big eagle flaps across from the left and drags the card in behind its tail.
Card: red letters with a blue outline, faint red, white and blue stars drifting behind and a striped line along the bottom.
The eagle, buildings, talons and gashes are original drawings, not any team's or anyone's logo or mascot.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO = (212, 22, 46), (255, 80, 90), (112, 6, 24)
BLUE, BLUE_HI, NAVY = (52, 100, 230), (130, 170, 255), (4, 10, 40)
WHITE, SHADE, GREY = (246, 246, 250), (168, 178, 206), (110, 116, 150)
YELLOW, ORANGE = (255, 200, 30), (214, 116, 8)
BROWN, BROWN_HI, BROWN_LO = (96, 52, 26), (164, 100, 46), (52, 26, 14)
STONE, STONE_HI, STONE_LO = (168, 174, 196), (218, 222, 236), (92, 98, 128)


def skyline(tick):
    """The Mall at dusk: the Monument, the Capitol and both in the reflecting pool."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(27):
        t = y / 26
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((4, 8, 34), (92, 34, 62))))
    rng = random.Random(5)
    for k in range(16):
        d.point((rng.randrange(W), rng.randrange(14)), fill=WHITE if (k + tick) % 8 == 0 else (100, 110, 160))
    # The Monument: a tapering shaft with a pointed cap, lit from the left.
    d.polygon([(8, 26), (10, 6), (11, 6), (11, 26)], fill=STONE_HI)
    d.polygon([(11, 26), (11, 6), (12, 6), (14, 26)], fill=STONE)
    d.polygon([(10, 5), (11, 3), (12, 5)], fill=STONE_HI)
    d.point((11, 7), fill=RED_HI if tick % 4 < 2 else RED_LO)
    # The Capitol: two wings, a columned middle, a drum, a ribbed dome and a lantern.
    d.rectangle([33, 22, 63, 26], fill=STONE)
    d.line([(33, 21), (63, 21)], fill=STONE_HI)
    d.rectangle([42, 19, 54, 26], fill=STONE)
    d.polygon([(42, 19), (48, 16), (54, 19)], fill=STONE_HI)
    for x in range(34, 63, 2):
        d.line([(x, 23), (x, 25)], fill=STONE_LO)
    d.rectangle([43, 13, 53, 16], fill=STONE)
    for x in range(44, 54, 2):
        d.line([(x, 14), (x, 15)], fill=STONE_LO)
    d.pieslice([43, 6, 53, 19], 180, 360, fill=STONE_HI)
    d.line([(46, 8), (45, 12)], fill=STONE)
    d.line([(50, 8), (51, 12)], fill=STONE)
    d.rectangle([47, 3, 49, 6], fill=STONE_HI)
    d.point((48, 2), fill=STONE_HI)
    d.line([(48, 0), (48, 1)], fill=GREY)
    # The pool, with the buildings' broken reflections.
    d.rectangle([0, 27, W - 1, H - 1], fill=(10, 20, 58))
    d.line([(0, 27), (W - 1, 27)], fill=(26, 34, 70))
    for y in range(28, H):
        wobble = (y + tick // 2) % 2
        d.line([(10 + wobble, y), (12 + wobble, y)], fill=STONE_LO)
        half = max(1, 6 - (y - 28) * 2)
        d.line([(48 - half + wobble, y), (48 + half + wobble, y)], fill=STONE_LO)
    for x in range(tick % 7, W, 7):
        d.point((x, 29 + x % 3), fill=(70, 100, 180))
    return img, d


def _turn(origin, angle, dist):
    """A point `dist` away from `origin` at `angle` degrees, 0 to the right and 90 straight up."""
    a = math.radians(angle)
    return origin[0] + dist * math.cos(a), origin[1] - dist * math.sin(a)


def _wing(d, root, angle, length, s, color, edge):
    """One wing seen side on: a broad blade of feathers ending in short spread primaries."""
    side = 1 if angle >= 0 else -1
    wrist = _turn(root, angle, length * 0.55)
    front = _turn(root, angle - 40 * side, 3.5 * s)
    tips = []
    for fan, reach in ((-4, 0.55), (13, 0.52), (30, 0.46), (47, 0.39)):                    # fingers, with notches between
        tips += [_turn(wrist, angle + fan * side, length * reach), _turn(wrist, angle + (fan + 9) * side, length * reach * 0.6)]
    d.polygon([front, wrist, *tips, _turn(root, angle + 66 * side, 9 * s), root], fill=color)
    d.line([front, wrist, tips[0]], fill=edge, width=max(1, round(s)))


def eagle_side(d, cx, cy, flap, s=1.0):
    """A bald eagle in profile, flying right. flap -1 (wings down) .. 1 (wings up); s 1.0 is about 32 px long."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    angle = 112 - 8 * flap if flap >= 0 else -154 - 14 * flap
    if abs(flap) < 0.2:
        angle = 168
    span = 1 if angle > 0 else 0.85                                                        # the down stroke sweeps back
    _wing(d, (cx + 3 * s, cy - 1 * s), angle - 26 if angle > 0 else angle + 26, 13 * s * span, s, BROWN_LO, BROWN)
    for end in ((-18, -3), (-19, 0), (-18, 3), (-16, 5)):                                  # the fanned white tail
        d.polygon(P([(-7, -1), end, (end[0] + 1, end[1] + 2), (-7, 3)]), fill=WHITE if end[1] < 5 else SHADE)
    d.ellipse([cx - 10 * s, cy - 3 * s, cx + 7 * s, cy + 4 * s], fill=BROWN)
    d.polygon(P([(3, -3), (7, -5), (10, -5), (12, -3), (11, 1), (7, 3), (5, 1), (5, -1)]), fill=WHITE)  # head and ruff
    d.polygon(P([(11, -3), (14, -3), (16, -1), (15, 2), (14, 0), (11, 0)]), fill=YELLOW)   # hooked beak
    d.line(P([(11, 0), (13, 0)]), fill=ORANGE)
    d.line(P([(8, -4), (10, -3)]), fill=SHADE)                                             # brow
    d.point((round(cx + 9 * s), round(cy - 2 * s)), fill=BLACK)
    d.line(P([(-3, 4), (-1, 6), (2, 6)]), fill=YELLOW, width=max(1, round(s)))             # tucked talons
    _wing(d, (cx - 1 * s, cy - 1 * s), angle, 18 * s * span, s, BROWN_HI if angle > 0 else BROWN, BROWN if angle > 0 else BROWN_HI)


def _talon(d, x, y, s):
    """A foot reaching at us: a yellow pad, three spread toes and dark hooked claws."""
    width = max(1, round(1.4 * s))
    for dx, dy in ((-4.5, 2), (0, 4), (4.5, 2)):
        knee, end = (x + dx * s * 0.8, y + dy * s * 0.4), (x + dx * s, y + dy * s)
        d.line([(x, y), knee, end], fill=YELLOW, width=width)
        hook = (end[0] - dx * s * 0.15, end[1] + 2.6 * s)
        d.line([end, (end[0] + dx * s * 0.1, end[1] + 1.2 * s), hook], fill=BLACK, width=max(1, round(0.8 * s)))
    d.ellipse([x - 1.6 * s, y - 1.4 * s, x + 1.6 * s, y + 1.4 * s], fill=YELLOW)


def eagle_front(d, cx, cy, s, flap=0.0, reach=0.0):
    """The eagle head-on, wings spread, talons out. s 1.0 spans about 54 px; `reach` 0..1 thrusts the feet at us."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    up = -6 * flap
    width = max(1, round(1.5 * s))
    for side in (-1, 1):
        shoulder, wrist = (side * 3, -2), (side * 14, -9 + up * 0.6)
        d.polygon(P([shoulder, (side * 8, -9 + up * 0.3), wrist, (side * 18, -4 + up * 0.7), (side * 14, 0 + up * 0.3),
                     (side * 11, 4), (side * 7, 3), (side * 4, 7)]), fill=BROWN)
        d.polygon(P([(side * x, y + up * k) for x, y, k in (
            (12, -10, 0.55), (27, -14, 1.2), (20, -9, 0.9), (27, -8, 1.1), (19, -5, 0.85), (25, -2, 1.0),
            (17, -1, 0.7), (21, 3, 0.7), (12, 1, 0.3))]), fill=BROWN)
        d.line(P([shoulder, (side * 8, -8 + up * 0.3), wrist, (side * 27, -13 + up * 1.2)]), fill=BROWN_HI, width=width)
        for k in range(3):                                                                  # the trailing feathers
            d.line(P([(side * (6 + k * 3), -2 + up * 0.15 * k), (side * (7 + k * 3), 3 - k)]), fill=BROWN_LO)
    for x in (-5, 0, 5):                                                                    # white tail fan
        d.polygon(P([(x * 0.5 - 2, 7), (x * 0.5 + 2, 7), (x + 2, 13), (x, 15), (x - 2, 13)]), fill=WHITE if x == 0 else SHADE)
    d.ellipse([cx - 6 * s, cy - 4 * s, cx + 6 * s, cy + 9 * s], fill=BROWN)
    d.polygon(P([(-5, -5), (-3.5, -9), (0, -10.5), (3.5, -9), (5, -5), (6, 0), (3, -1), (2, 2), (0, 0), (-2, 2), (-3, -1),
                 (-6, 0)]), fill=WHITE)                                                    # head and ragged ruff
    for side in (-1, 1):
        d.line(P([(side * 4.4, -8), (side * 0.9, -5.6)]), fill=BROWN_LO, width=max(1, round(0.9 * s)))  # fierce brow
        ex, ey = cx + side * 2.5 * s, cy - 5.2 * s
        d.rectangle([ex - 0.8 * s, ey - 0.6 * s, ex + 0.8 * s, ey + 0.6 * s], fill=YELLOW)
        if s >= 0.9:
            d.point((round(ex), round(ey)), fill=BLACK)
    d.polygon(P([(-1.6, -5), (1.6, -5), (2, -2.6), (0.9, -0.8), (0, 1.2), (-0.9, -0.8), (-2, -2.6)]), fill=YELLOW)  # beak
    d.line(P([(-1.6, -2.4), (0, -1.6), (1.6, -2.4)]), fill=ORANGE, width=max(1, round(0.6 * s)))
    for side in (-1, 1):
        foot = (cx + side * (5 + 5 * reach) * s, cy + (9 - 3 * reach) * s)
        d.line([(cx + side * 3 * s, cy + 6 * s), foot], fill=YELLOW, width=max(1, round(2 * s)))
        _talon(d, *foot, s * (0.75 + 0.6 * reach))


GASHES = (-21, 1, 23)  # where each tear crosses the middle row, as an offset from the panel's middle


def _gash(k, width, length):
    """The outline of one ragged tear, running from the top right to the bottom left."""
    top, bottom = (32 + GASHES[k] + 15, -5), (32 + GASHES[k] - 15, 36)
    left, right = [], []
    for i in range(9):
        t = i / 8 * length
        x, y = top[0] + (bottom[0] - top[0]) * t, top[1] + (bottom[1] - top[1]) * t
        half = width / 2 * max(0.15, math.sin(math.pi * (i + 0.6) / 9.2)) + (i % 2) * 0.8
        left.append((x - half, y - half * 0.35))
        right.append((x + half, y + half * 0.35))
    return left + right[::-1]


class Capitals(Team):
    """The eagle dive (goal, win) and the eagle swoop (power play, penalty kill), in red, white and blue."""

    name = "capitals"
    colors = Colors(primary=RED, secondary=RED_HI, outline=BLUE, highlight=WHITE)

    def __init__(self):
        self.mode = "dive"

    def background(self, img, tick):
        """Faint red, white and blue stars drifting behind the words.

        Params: img - the card, changed in place; tick - frame number. Returns nothing. Raises nothing.
        Example: Capitals().background(kit.canvas(), 0).
        """
        d = ImageDraw.Draw(img)
        for k, (x, y) in enumerate(((3, 4), (60, 7), (9, 23), (54, 26), (31, 1), (18, 15), (46, 16), (33, 29))):
            xx = (x - tick // 2) % W
            c = (80, 18, 34) if k % 3 == 0 else (24, 44, 116) if k % 3 == 1 else (80, 86, 108)
            d.line([(xx - 2, y), (xx + 2, y)], fill=c)
            d.line([(xx, y - 2), (xx, y + 2)], fill=c)
            d.point((xx - 1, y + 2), fill=c)
            d.point((xx + 1, y + 2), fill=c)

    def two_line_colors(self, flash):
        """Light red letters, light blue while flashing, over a dark red shadow.

        Params: flash - true while the letters flash. Returns (fill, shadow). Raises nothing.
        Example: Capitals().two_line_colors(False).
        """
        return (BLUE_HI if flash else RED_HI), RED_LO

    def foreground(self, img, tick):
        """The striped line along the bottom.

        Params: img - the card, changed in place; tick - frame number. Returns nothing. Raises nothing.
        Example: Capitals().foreground(kit.canvas(), 0).
        """
        d = ImageDraw.Draw(img)
        for x in range(W):
            k = (x - tick * 2) % 12
            d.point((x, H - 1), fill=RED if k < 4 else WHITE if k < 8 else BLUE)

    # --- long intro: eagle dive ---------------------------------------------------------------------------------
    def intro(self):
        """The soar past the Mall, the turn, the dive and the flash.

        Params: none. Returns a list of frames. Raises nothing. Example: Capitals().intro().
        """
        self.mode = "dive"
        frames = []
        flaps = (1, 0.6, 0, -0.6, -1, -0.5, 0, 0.6, 1, 0.6, 0)
        for i, flap in enumerate(flaps):                                                        # soaring past
            img, d = skyline(i)
            eagle_side(d, 1 + i * 3.6, 15 - 3 * math.sin(i / 10 * math.pi), flap)
            frames.append(img)
        dive = ((0.35, 36, 11, 1.0, 0.0), (0.42, 34, 11, -0.3, 0.0), (0.55, 32, 12, 0.9, 0.0), (0.72, 32, 13, 0.1, 0.1),
                (0.92, 32, 13, -0.6, 0.3), (1.12, 32, 14, 0.7, 0.55), (1.35, 32, 14, 1.0, 0.8), (1.55, 32, 13, 0.6, 1.0))
        for i, (s, x, y, flap, reach) in enumerate(dive):                                       # head-on, and at us
            img, d = skyline(len(flaps) + i)
            eagle_front(d, x, y, s, flap, reach)
            frames.append(img)
        frames.append(frames[-1])
        self._src = frames[-1]
        frames.append(Image.blend(self._src, kit.canvas(WHITE), 0.6))
        return frames

    def _rip(self, card, progress):
        if progress >= 1:
            return
        length = min(1, progress / 0.33)                                                        # the claws run down the panel
        width = 3 + max(0, progress - 0.33) / 0.67 * 34                                         # then the gashes widen
        cover = Image.new("L", (W, H), 255)
        m = ImageDraw.Draw(cover)
        for k in range(3):
            m.polygon(_gash(k, width, length), fill=0)
        card.paste(self._src, (0, 0), cover)
        hole = cover.point(lambda v: 255 if v == 0 else 0)
        for dx, color in ((-1, WHITE), (1, RED)):                                               # torn edges
            moved = Image.new("L", (W, H), 0)
            moved.paste(hole, (dx, 0))
            rim = Image.composite(moved, Image.new("L", (W, H), 0), cover)
            card.paste(kit.canvas(color), (0, 0), rim)
        if progress < 0.45:                                                                     # the claws themselves
            d = ImageDraw.Draw(card)
            for k in range(3):
                x = 32 + GASHES[k] + 15 - 30 * length
                y = -5 + 41 * length
                d.line([(x + 4, y - 6), (x + 1, y - 2), (x - 2, y)], fill=YELLOW, width=3)
                d.line([(x - 2, y), (x - 4, y + 1)], fill=WHITE, width=2)

    # --- quick intro: eagle swoop -------------------------------------------------------------------------------
    def _swoop(self, x, tick, flap):
        img = kit.canvas(NAVY)
        d = ImageDraw.Draw(img)
        rng = random.Random(9)
        for k in range(12):
            lx, ly = (rng.randrange(W) - tick * 9) % W, rng.randrange(H)
            d.line([(lx, ly), (lx + 7, ly)], fill=(RED_LO, (40, 70, 160), GREY)[k % 3])
        eagle_side(d, x, 17 + round(2 * flap), flap, 1.45)
        return img

    def quick_intro(self):
        """The big eagle flapping across from the left.

        Params: none. Returns a list of frames. Raises nothing. Example: Capitals().quick_intro().
        """
        self.mode = "swoop"
        xs = (-12, -2, 8, 17, 25, 33, 41, 50)
        flaps = (1, 0.5, -0.4, -1, -0.5, 0, 0.6, 1)
        return [self._swoop(x, i, f) for i, (x, f) in enumerate(zip(xs, flaps))]

    def _drag(self, card, progress):
        if progress >= 1:
            return
        x = 50 + progress * 74                                                                   # its tail drags the card in
        edge = max(0, round(x - 26))
        behind = self._swoop(x, 8 + int(progress * 4), (0.3, -0.6, -1, 0)[min(3, int(progress * 4))])
        if edge < W:
            card.paste(behind.crop((edge, 0, W, H)), (edge, 0))
            d = ImageDraw.Draw(card)
            for y, c in zip(range(3, H, 5), (RED, WHITE, BLUE) * 3):
                d.line([(max(0, edge - 5), y), (edge, y)], fill=c)

    def uncover(self, card, progress):
        """Draw what is left of the gashes' or the eagle's cover over the card.

        Params: card - the card frame, changed in place; progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 1.0) leaves the card as it is.
        """
        if self.mode == "swoop":
            self._drag(card, progress)
        else:
            self._rip(card, progress)
