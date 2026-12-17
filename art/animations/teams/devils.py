"""New Jersey Devils: a horned devil's pitchfork strike, and the same devil cracking its tail like a whip.

Long intro (goal, win): the floor catches fire, the devil rises out of it, raises a pitchfork and slams it down, the
ground splits, and a wall of flame swallows the panel, then burns away upwards to the card.
Quick intro (power play, penalty kill): the whole devil winds up and cracks its tail, then a close-up of the same tail
crosses the panel with the card appearing behind it.
The tail is always a thin line with a flat barbed arrowhead, never thick or rounded.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO, DEEP = (214, 16, 28), (255, 72, 60), (110, 2, 10), (50, 0, 8)
WHITE, ORANGE, YELLOW, HORN = (246, 246, 250), (255, 120, 16), (255, 220, 80), (232, 220, 196)
NIGHT, WOOD = (14, 0, 4), (196, 120, 48)

DEVIL_X, FEET = 28, 31  # where the devil stands in the long intro
# The pitchfork in each pose, from the devil's feet: the hand on it, its butt end and the foot of its tines.
FORK = {
    "rest": ((12, -11), (12, 0), (12, -19)),
    "high": ((12, -20), (12, -9), (12, -27)),
    "down": ((12, -7), (12, 1), (12, -12)),
}
# The quick intro's tail, four control points a pose, with how far the devil leans into it.
POSES = (
    (((21, 22), (34, 30), (43, 24), (41, 15)), 0),  # at ease
    (((21, 22), (6, 31), (-1, 17), (7, 8)), -1),  # draws it back
    (((21, 22), (4, 26), (-3, 4), (13, 3)), -2),  # coiled high behind
    (((23, 22), (10, 30), (24, -2), (42, 5)), 1),  # over the top
    (((25, 22), (33, 34), (41, 3), (59, 13)), 3),  # crack
)
TIP = (61, 13)  # where the crack bursts
LASH_X = 50  # how far the close-up's arrowhead has come when the card starts to show


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append(
            tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * e for a, b, c, e in zip(p0, p1, p2, p3))
        )
    return out


def barb(d, x, y, angle, size):
    """A flat, sharp arrowhead with swept-back barbs, pointing along `angle`."""

    def point(along, across):
        return (
            x + math.cos(angle) * along - math.sin(angle) * across,
            y + math.sin(angle) * along + math.cos(angle) * across,
        )

    outline = [(1.7, 0), (-0.8, 1.2), (-0.1, 0.3), (-0.1, -0.3), (-0.8, -1.2)]
    d.polygon([point(a * size, c * size) for a, c in outline], fill=RED, outline=RED_HI)


def tail(d, ctrl):
    """The devil's thin tail along four control points, ending in its arrowhead."""
    points = bezier(*ctrl)
    d.line(points, fill=RED, width=1)
    (x, y), (px, py) = points[-1], points[-5]
    barb(d, x, y, math.atan2(y - py, x - px), 2.2)


def flames(d, tick, height, seed=0):
    """A row of pointed flames along the bottom, red around orange around yellow."""
    rng = random.Random(tick + seed)
    for x in range(0, W + 3, 4):
        h = height * (0.5 + 0.5 * rng.random())
        for color, k, half in ((RED, 1.0, 4), (ORANGE, 0.65, 3), (YELLOW, 0.32, 1.5)):
            d.polygon([(x - half, H), (x + math.sin(tick + x) * 2, H - h * k), (x + half, H)], fill=color)


def devil(d, x, y, arms="rest", lean=0):
    """The devil seen head-on, feet at (x, y). `arms` is a FORK pose, or "whip" for both claws out."""

    def at(points, shift=0):
        return [(x + px + shift, y + py) for px, py in points]

    for side in (-1, 1):  # goat legs and hooves
        leg = [(side, -8), (side * 5, -7), (side * 3, -4), (side * 6, -1), (side * 3, -1), (side, -4)]
        d.polygon(at([(px, py) for px, py in leg]), fill=RED_LO, outline=RED)
        d.line(at([(side * 4, 0), (side * 6, 0)]), fill=HORN)
    # chest and waist, leaning from the hips
    d.polygon(at([(-6, -15), (6, -15), (3, -7), (-3, -7)], lean // 2), fill=RED, outline=RED_HI)
    d.line(at([(0, -13), (0, -9)], lean // 2), fill=RED_LO)

    d.ellipse([x + lean - 4, y - 23, x + lean + 4, y - 14], fill=RED, outline=RED_HI)
    for side in (-1, 1):
        horn = [(side * 2, -22), (side * 5, -23), (side * 6, -25), (side * 5, -28), (side * 8, -26), (side * 8, -23), (side * 4, -21)]
        d.polygon(at(horn, lean), fill=HORN)
        d.polygon(at([(side * 4, -20), (side * 6, -20), (side * 4, -18)], lean), fill=RED_HI)  # ears
        d.line(at([(side * 3, -20), (side * 1, -19)], lean), fill=YELLOW)  # slanted eyes
    d.line(at([(-2, -16), (2, -16)], lean), fill=BLACK)
    d.point(at([(-2, -16), (2, -16)], lean), fill=WHITE)  # fangs

    if arms == "whip":
        for side in (-1, 1):
            claw = (side * 10, -12 - (3 if lean > 0 else 0))
            d.line(at([(side * 5, -14), (side * 8, -10), claw], lean // 2), fill=RED_HI, width=1)
            for dx, dy in ((side * 2, -1), (side * 2, 1)):
                d.line(at([claw, (claw[0] + dx, claw[1] + dy)], lean // 2), fill=HORN)
        return
    hand, butt, neck = FORK[arms]
    d.line(at([(-5, -14), (-8, -10), (-7, -6)]), fill=RED_HI, width=1)
    d.line(at([butt, neck]), fill=WOOD)
    nx, ny = neck
    for dx in (-3, 0, 3):
        d.line(at([(nx + dx, ny), (nx + dx, ny - (5 if dx == 0 else 4))]), fill=WHITE)
    d.line(at([(nx - 3, ny), (nx + 3, ny)]), fill=WHITE)
    d.line(at([(5, -14), hand]), fill=RED_HI, width=2)
    d.rectangle(at([(hand[0] - 1, hand[1] - 1), (hand[0] + 1, hand[1])]), fill=RED_HI)


class Devils(Team):
    name = "devils"
    colors = Colors(primary=RED, secondary=RED_HI, outline=WHITE, highlight=WHITE)
    mode = "fork"

    # --- Card styling ----------------------------------------------------------------------------

    def two_line_colors(self, flash):
        """Light red and white letters on a dark red shadow."""
        return (WHITE if flash else RED_HI), RED_LO

    def background(self, img, tick):
        """Embers rising behind the letters."""
        d = ImageDraw.Draw(img)
        rng = random.Random(21)
        for k in range(16):
            x = (rng.randrange(W) + round(2 * math.sin((tick + k) * 0.4))) % W
            y = (rng.randrange(H) - tick) % H
            d.point((x, y), fill=(150, 50, 0) if k % 3 == 0 else RED_LO)

    def foreground(self, img, tick):
        """A low flame line along the bottom."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            h = 1 + round(abs(math.sin(x * 0.55 + tick * 0.9)) * 1.6)
            d.line([(x, H - h), (x, H - 1)], fill=RED if x % 3 else ORANGE)

    # --- Long intro: the pitchfork strike --------------------------------------------------------

    def intro(self):
        """The floor catches, the devil rises, slams the pitchfork, and fire swallows the panel."""
        self.mode = "fork"
        frames = [self._hell(i, h)[0] for i, h in enumerate((2, 4, 6, 9, 11))]  # the floor catches
        for i, y in enumerate((53, 47, 42, 37, 34, 32, FEET)):  # it rises out of the fire
            img, d = self._hell(5 + i, 11)
            devil(d, DEVIL_X, y)
            flames(d, 5 + i, 6, seed=9)
            frames.append(img)
        for i in range(4):
            frames.append(self._standing(12 + i, 7, "rest"))
        for i in range(6):  # pitchfork raised, glinting
            img = self._standing(16 + i, 6 - min(i, 2), "high")
            d = ImageDraw.Draw(img)
            x, y = DEVIL_X + 12, FEET - 32
            r = (0, 1, 2, 3, 2, 1)[i]
            d.line([(x - r - 1, y + 1), (x + r + 1, y + 1)], fill=YELLOW)
            d.line([(x, y - r + 1), (x, y + r + 1)], fill=WHITE)
            frames.append(img)
        for i, reach in enumerate((1, 2, 3, 4, 4, 4)):  # SLAM: the ground splits
            img = self._standing(22 + i, 5, "down")
            self._cracks(ImageDraw.Draw(img), reach, i)
            if i == 0:
                img = Image.blend(img, kit.canvas(ORANGE), 0.6)
            shaken = kit.canvas(NIGHT)
            shaken.paste(img, ((0, -2, 2, -1, 1, 0)[i], (2, -1, 1, 0, 0, 0)[i]))
            frames.append(shaken)
        for i, h in enumerate((14, 24, 34, 46)):  # and hellfire swallows it all
            img = frames[-1].copy()
            flames(ImageDraw.Draw(img), 28 + i, h, seed=2)
            frames.append(img)
        frames.append(self._wall(32))
        return frames

    def _hell(self, tick, height):
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        flames(d, tick, height, seed=4)
        return img, d

    def _standing(self, tick, height, arms):
        img, d = self._hell(tick, height)
        devil(d, DEVIL_X, FEET, arms)
        return img

    def _cracks(self, d, reach, tick):
        """Jagged splits running out from the pitchfork's butt, `reach` segments long."""
        rng = random.Random(3)
        hot = YELLOW if tick % 2 == 0 else WHITE
        for angle in (-178, -155, -46, -2, -27):
            px, py = DEVIL_X + 12, H - 2
            for step in range(4):
                turn = math.radians(angle + rng.randrange(-28, 28))
                nx, ny = px + 11 * math.cos(turn), py + 8 * math.sin(turn)
                if step < reach:
                    d.line([(px, py), (nx, ny)], fill=ORANGE, width=3 if step < 2 else 2)
                    d.line([(px, py), (nx, ny)], fill=hot)
                px, py = nx, ny

    def _wall(self, tick):
        """The panel full of fire."""
        wall = kit.canvas(RED)
        flames(ImageDraw.Draw(wall), tick, 40, seed=6)
        return wall

    def _burn_away(self, card, progress):
        """The wall of flame burns up and away, its ragged lower edge showing the card."""
        lift = progress * (H + 18)
        rng = random.Random(2)
        mask = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(mask)
        edges = []
        for x in range(0, W, 3):
            edge = H + 10 - lift - rng.randrange(0, 10)
            edges.append((x, edge))
            if edge > 0:
                d.rectangle([x, 0, x + 2, max(0, edge - 6)], fill=255)
                d.polygon([(x, edge - 6), (x + 2, edge - 6), (x + 1, edge)], fill=255)
        card.paste(self._wall(32 + int(progress * 10)), (0, 0), mask)
        d = ImageDraw.Draw(card)
        for x, edge in edges:  # the burning edge
            if 6 <= edge < H + 6:
                d.line([(x, edge - 6), (x + 1, edge)], fill=ORANGE)
                d.point((x + 1, edge), fill=YELLOW)

    # --- Quick intro: wind-up and tail whip ------------------------------------------------------

    def quick_intro(self):
        """The whole devil cracks its tail, then the same tail crosses up close."""
        self.mode = "whip"
        frames = [self._full(0, *POSES[0])]
        for i, pose in enumerate(POSES):
            frames.append(self._full(i + 1, *pose))
            if i == 2:  # hang a moment at the top of the wind-up
                frames.append(self._full(i + 2, *pose))
        for i in range(2):  # the crack
            img = self._full(6 + i, *POSES[-1])
            d = ImageDraw.Draw(img)
            x, y = TIP
            for a in range(0, 360, 45):
                r = math.radians(a)
                inner, outer = 4 + i * 2, 7 + i * 3
                d.line(
                    [(x + inner * math.cos(r), y + inner * math.sin(r)), (x + outer * math.cos(r), y + outer * math.sin(r))],
                    fill=WHITE if i == 0 else YELLOW,
                )
            frames.append(img)
        frames += [self._lash(x, i) for i, x in enumerate((2, 14, 26, 38, LASH_X))]
        return frames

    def _full(self, tick, ctrl, lean):
        img = kit.canvas(DEEP)
        d = ImageDraw.Draw(img)
        flames(d, tick, 5, seed=1)
        tail(d, ctrl)
        devil(d, 21, FEET, "whip", lean)
        return img

    def _lash(self, x, tick):
        """The tail up close: the same thin line and flat arrowhead, with its tip at `x`."""
        img = kit.canvas(DEEP)
        d = ImageDraw.Draw(img)
        rng = random.Random(4)
        for _ in range(10):
            lx, ly = (rng.randrange(W) - tick * 9) % W, rng.randrange(H)
            d.line([(lx, ly), (lx + 7, ly)], fill=RED_LO)
        points = []  # a thin S-wave, like a cracking whip
        for k in range(91):
            u = k / 90  # 0 at the far end, 1 at the arrowhead
            swing = math.sin(math.pi * (0.15 + 0.85 * u)) ** 0.8
            points.append((x - 90 + 90 * u, 16 + math.sin(u * 13 - tick * 1.3) * 10 * swing))
        d.line(points, fill=RED, width=2)
        (ex, ey), (bx, by) = points[-1], points[-6]
        barb(d, ex, ey, math.atan2(ey - by, ex - bx) * 0.6, 6.0)
        return img

    def _follow(self, card, progress):
        """The tail carries on off the right edge, and the card shows behind it."""
        x = LASH_X + progress * 66
        edge = x - 34
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(edge + 6, 0), (W + 90, 0), (W + 90, H), (edge - 10, H)], fill=255)
        card.paste(self._lash(x, 4 + round(progress * 6)), (0, 0), mask)

    def uncover_frames(self, event):
        """Give the tail longer than a usual quick reveal to cross."""
        return 6 if event.quick else event.uncover

    def uncover(self, card, progress):
        if self.mode == "whip":
            self._follow(card, progress)
        else:
            self._burn_away(card, progress)
