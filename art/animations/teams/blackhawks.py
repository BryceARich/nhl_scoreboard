"""Chicago Blackhawks: a black hawk over the city, and the stars of the Chicago flag, in red and white.

Long intro (goal, win): a hawk soars over the skyline under a red evening sky, turns head-on, tucks its
wings, drops at the screen, spreads its wings with talons out and rips three gashes onto the card.
Quick intro (power play, penalty kill): the Chicago flag waves, its four stars lift off and whirl into
one, and the card opens in a star-shaped window.
Card: red letters with a white outline, faint feathers falling behind, a red and white line along the bottom.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO = (214, 16, 42), (255, 84, 80), (104, 6, 20)
WHITE, INK = (246, 246, 250), (8, 6, 10)
EDGE = (188, 150, 140)  # the rim that lifts the black bird off the sky
FAR_WING, FEATHER = (86, 52, 68), (44, 28, 40)
AMBER, AMBER_HI = (255, 176, 24), (255, 224, 120)
# The flag's cloth is kept below full white, so the power cap does not dim its stars.
CLOTH, FLAG_BLUE = (128, 130, 142), (50, 140, 214)
SKY_TOP, SKY_LOW = (64, 8, 36), (222, 84, 26)
CITY, LAMP = (22, 8, 24), (255, 190, 90)
STARS = ((12, 16), (25, 16), (38, 16), (51, 16))
GASHES = (-20, 0, 20)  # where each talon tear crosses, from the middle of the panel


def _skyline(d):
    """The towers against the sky: a stepped black tower with two masts, a tapered one, and blocks."""
    d.rectangle([7, 15, 15, H], fill=CITY)
    d.rectangle([9, 11, 14, 14], fill=CITY)
    d.rectangle([11, 9, 13, 10], fill=CITY)
    d.line([(11, 4), (11, 9)], fill=CITY)
    d.line([(13, 6), (13, 9)], fill=CITY)
    d.polygon([(45, H), (48, 12), (52, 12), (55, H)], fill=CITY)
    d.line([(49, 7), (49, 12)], fill=CITY)
    d.line([(51, 7), (51, 12)], fill=CITY)
    rng = random.Random(4)
    for x0 in (0, 17, 23, 29, 35, 40, 56, 61):
        top = 30 - rng.randrange(6, 13)
        d.rectangle([x0, top, x0 + 4, H], fill=CITY)
    for x0, top in ((8, 16), (47, 16), (1, 24), (18, 22), (24, 24), (30, 22), (41, 24), (57, 22)):
        for y in range(top, 29, 3):
            for x in (x0, x0 + 2):
                if rng.random() < 0.3:
                    d.point((x, y), fill=LAMP)


def dusk(tick):
    """A red evening sky over the Chicago skyline and the lake, warm so a black bird stands out."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_LOW)))
    _skyline(d)
    d.rectangle([0, 29, W - 1, H - 1], fill=(36, 10, 34))
    for y, step, shift in ((30, 7, 0), (31, 5, 2)):
        for x in range((tick + shift) % step, W, step):
            d.line([(x, y), (x + 1, y)], fill=(214, 96, 46))
    return img, d


def hawk_side(d, cx, cy, flap):
    """A hawk in profile flying right; flap goes from -1 (wings down) to 1 (wings up), never flat."""

    def at(*points):
        return [(cx + x, cy + y) for x, y in points]

    def wing(dx, fill, edge=None):
        # A broad arm swept back to five fingered tips, mirrored up or down by the flap.
        points = (
            (4, 0), (2, 6), (-2, 11), (-4, 16), (-6, 13), (-8, 15), (-9, 11), (-12, 12), (-11, 9),
            (-14, 8), (-9, 3), (-5, 0),
        )  # fmt: skip
        d.polygon(at(*[(x + dx, -y * flap) for x, y in points]), fill=fill, outline=edge)

    wing(7, FAR_WING)
    d.polygon(at((-7, -1), (-18, -4), (-16, -1), (-19, 1), (-16, 2), (-18, 5), (-7, 2)), fill=INK)  # fanned tail
    d.line(at((-14, -2), (-14, 3)), fill=RED)
    d.ellipse(at((-10, -2), (8, 3)), fill=INK)  # body
    d.ellipse(at((5, -5), (12, 1)), fill=INK)  # head
    d.polygon(at((12, -3), (14, -2), (15, 0), (14, 2), (13, 0), (12, 0)), fill=AMBER)  # hooked beak
    d.point((cx + 10, cy - 3), fill=AMBER_HI)  # eye
    d.line(at((1, 4), (3, 5), (5, 5)), fill=AMBER)  # talons, drawn up
    wing(0, INK, FAR_WING)


def hawk_front(d, cx, cy, s, flap=0.0, fold=0.0):
    """The hawk head-on at scale `s`; `fold` 1 tucks the wings for the dive, 0 spreads them, talons out."""

    def at(*points):
        return [(cx + x * s, cy + y * s) for x, y in points]

    up = -6 * flap
    spread = [
        (3, -3), (10, -9 + up * 0.5), (24, -13 + up), (20, -9 + up), (26, -8 + up), (20, -5 + up * 0.8),
        (25, -3 + up * 0.8), (18, -1 + up * 0.6), (21, 2 + up * 0.5), (12, 2), (4, 6),
    ]  # fmt: skip
    tuck = [(3, -3), (6, -10), (9, -15), (9, -11), (11, -13), (9, -7), (11, -8), (8, -2), (9, 0), (6, 3), (4, 6)]
    for side in (-1, 1):
        points = [(side * (a[0] + (b[0] - a[0]) * fold), a[1] + (b[1] - a[1]) * fold) for a, b in zip(spread, tuck)]
        d.polygon(at(*points), fill=INK)
        # A few feather lines, so the big wings are not one flat shape.
        for tip in (points[3], points[5], points[7]):
            d.line(at((side * 6, -1), ((tip[0] + side * 6) / 2, (tip[1] - 1) / 2)), fill=FEATHER)
    d.polygon(at((-4, 6), (4, 6), (7, 13), (2, 12), (0, 14), (-2, 12), (-7, 13)), fill=INK)  # tail
    d.line(at((-4, 11), (4, 11)), fill=RED, width=max(1, round(s * 0.8)))
    d.ellipse(at((-5, -4), (5, 9)), fill=INK)  # body
    d.ellipse(at((-4.5, -9), (4.5, 0)), fill=INK)  # head
    for side in (-1, 1):
        d.line(at((side * 3.8, -7), (side * 0.8, -5.2)), fill=RED_HI, width=max(1, round(0.8 * s)))  # brow
        x0, x1 = sorted((side * 1.4, side * 2.8))
        d.rectangle(at((x0, -5), (x1, -3.8)), fill=AMBER_HI)  # eye
    d.polygon(at((-1.5, -3.6), (1.5, -3.6), (1.3, -2), (0.6, -1.4), (0, 0.6), (-0.6, -1.4), (-1.3, -2)), fill=AMBER)  # beak
    d.line(at((-1.1, -2), (1.1, -2)), fill=(170, 100, 10))
    if fold < 0.5:
        for side in (-1, 1):
            d.line(at((side * 3, 6), (side * 5, 9)), fill=AMBER, width=max(1, round(1.8 * s)))
            for toe in (-2.6, 0, 2.6):
                d.line(at((side * 5, 9), (side * 5 + toe, 13)), fill=AMBER, width=max(1, round(0.9 * s)))


def rimmed(img, draw, *args):
    """Draw a bird on its own layer, then give the whole silhouette one outer rim, with no seams."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw(ImageDraw.Draw(layer), *args)
    solid = layer.getchannel("A").point(lambda v: 255 if v else 0)
    grown = Image.new("L", (W, H), 0)
    for offset in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        shifted = Image.new("L", (W, H), 0)
        shifted.paste(solid, offset)
        grown.paste(255, (0, 0), shifted)
    grown.paste(0, (0, 0), solid)
    img.paste(EDGE, (0, 0), grown)
    img.paste(layer, (0, 0), layer)


def star6(d, cx, cy, r, turn=0.0, fill=RED, edge=None):
    """A six-pointed star of radius `r`, as on the Chicago flag; `turn` is in degrees."""
    points = []
    for k in range(12):
        a = math.radians(turn - 90 + k * 30)
        reach = r if k % 2 == 0 else r * 0.5
        points.append((cx + reach * math.cos(a), cy + reach * math.sin(a)))
    d.polygon(points, fill=fill, outline=edge)


def flag(tick, stars=True):
    """The Chicago flag, waving: two blue stripes and, unless they have left, its four red stars."""
    flat = Image.new("RGB", (W, H + 4), CLOTH)  # two spare rows above and below, so the wave leaves no gap
    d = ImageDraw.Draw(flat)
    d.rectangle([0, 6, W, 10], fill=FLAG_BLUE)
    d.rectangle([0, 25, W, 29], fill=FLAG_BLUE)
    if stars:
        for x, y in STARS:
            star6(d, x, y + 2, 5)
    out = kit.canvas()
    for x in range(W):
        phase = x / 8 - tick * 0.9
        column = flat.crop((x, 0, x + 1, H + 4))
        slope = math.cos(phase)
        if slope < -0.5:  # the far side of each fold falls into shade
            column = Image.blend(column, Image.new("RGB", column.size), 0.18)
        out.paste(column, (x, round(math.sin(phase) * 2) - 2))
    return out


def gashes(card, src, progress):
    """Three talon tears in `src` that widen onto `card`, edged in white."""
    width = progress * 46
    widths = [max(1.5, width * (1 if off == 0 else 0.75)) for off in GASHES]
    mask = Image.new("L", (W, H), 255)
    m = ImageDraw.Draw(mask)
    for off, w in zip(GASHES, widths):
        x = 32 + off
        m.polygon(
            [(x + 10, -6), (x + 10 + w / 2, 4), (x - 10 + w / 2, 30), (x - 10, 38), (x - 10 - w / 2, 28), (x + 10 - w / 2, 2)],
            fill=0,
        )
    card.paste(src, (0, 0), mask)
    if progress < 0.9:
        d = ImageDraw.Draw(card)
        for off, w in zip(GASHES, widths):
            for side in (-1, 1):
                d.line([(32 + off + 10 + side * w / 2, 3), (32 + off - 10 + side * w / 2, 29)], fill=WHITE)


class Blackhawks(Team):
    """The Blackhawks' art; see the module docstring."""

    name = "blackhawks"
    colors = Colors(primary=RED, secondary=RED_HI, outline=WHITE, highlight=WHITE)

    def __init__(self):
        """Start with the dive; quick_intro switches the reveal to the flag stars."""
        self.stars = False
        self.cover = None

    def intro(self):
        """Soar over the city, turn head-on, drop at the screen, spread the talons and flash."""
        self.stars = False
        frames = []
        for i in range(11):  # it soars over the city
            img, _ = dusk(i)
            y = 17 - 3 * math.sin(i / 10 * math.pi)
            rimmed(img, hawk_side, -6 + i * 7.8, y, (1, 0.7, -0.6, -0.9, 0.7)[i % 5])
            frames.append(img)
        dive = (  # scale, height, flap, wings folded
            (0.5, 9, 0.6, 0), (0.45, 7, 0, 0), (0.4, 5, 0, 0.6), (0.4, 6, 0, 1), (0.55, 8, 0, 1),
            (0.75, 11, 0, 1), (1.0, 14, 0, 1), (1.2, 15, 1, 0), (1.55, 17, 0.4, 0), (2.0, 17, 0, 0),
            (2.7, 19, 0, 0),
        )  # fmt: skip
        for i, (s, y, flap, fold) in enumerate(dive):
            img, _ = dusk(11 + i)
            rimmed(img, hawk_front, 32, y, s, flap, fold)
            frames.append(img)
        self.cover = frames[-1]
        frames.append(Image.blend(self.cover, kit.canvas(WHITE), 0.55))
        return frames

    def quick_intro(self):
        """The flag waves, its stars lift off and whirl into one big star."""
        self.stars = True
        frames = [flag(i * 2) for i in range(3)]
        for i, (lift, dim, radius, spin) in enumerate(((0.5, 0.35, 18, 0.9), (1, 0.8, 17, 2.1), (1, 1, 11, 3.5), (1, 1, 4, 4.9))):
            img = Image.blend(flag(6 + i, stars=False), kit.canvas(INK), dim)
            d = ImageDraw.Draw(img)
            for k, (x0, y0) in enumerate(STARS):
                a = math.pi + k * math.pi / 2 + spin
                x = x0 + (32 + radius * math.cos(a) - x0) * lift
                y = y0 + (16 + radius * 0.65 * math.sin(a) - y0) * lift
                star6(d, x, y, 6 if i < 3 else 4)
            frames.append(img)
        for r, turn in ((10, 0), (15, 0), (15, 0)):  # one big star, held a beat
            img = kit.canvas(INK)
            star6(ImageDraw.Draw(img), 32, 16, r + 2, turn, fill=WHITE)
            star6(ImageDraw.Draw(img), 32, 16, r, turn)
            frames.append(img)
        self.cover = frames[-1]
        return frames

    def uncover(self, card, progress):
        """The star opens as a window, or the talons tear the last dive frame apart."""
        if not self.stars:
            gashes(card, self.cover, progress)
            return
        mask = Image.new("L", (W, H), 255)
        star6(ImageDraw.Draw(mask), 32, 16, 6 + progress * 76, progress * 30, fill=0)
        card.paste(self.cover, (0, 0), mask)

    def two_line_colors(self, flash):
        """Light red letters, white while they flash, on a dark red drop shadow.

        Args: flash (bool). Returns: (fill, shadow) colors. Raises: nothing.
        Example: Blackhawks().two_line_colors(False) -> (RED_HI, RED_LO)
        """
        return (WHITE if flash else RED_HI), RED_LO

    def background(self, img, tick):
        """Faint feathers falling behind the words."""
        d = ImageDraw.Draw(img)
        for k, (x, y) in enumerate(((3, 4), (60, 7), (9, 23), (54, 26), (31, 1), (18, 15), (46, 16), (33, 29))):
            yy = (y + tick // 2) % (H + 6) - 3
            xx = x + round(2 * math.sin((tick + k * 5) * 0.25))
            color = (84, 14, 26) if k % 2 else (52, 46, 60)
            d.line([(xx - 2, yy + 2), (xx + 2, yy - 2)], fill=color)
            d.line([(xx - 1, yy), (xx, yy + 1)], fill=color)
            d.line([(xx, yy - 1), (xx + 1, yy)], fill=color)

    def foreground(self, img, tick):
        """A red and white line running along the bottom."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            k = (x - tick * 2) % 12
            d.point((x, H - 1), fill=RED if k < 6 else WHITE if k < 9 else RED_LO)
