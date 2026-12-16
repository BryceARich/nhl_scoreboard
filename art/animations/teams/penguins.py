"""Pittsburgh Penguins: a belly-sliding penguin and an ice wipe, in black and gold.

Long intro (goal, win): an original penguin belly-slides left to right across a dark rink, slides
back larger and closer, then comes head-on at us until its spray of ice swallows the panel.
Quick intro (power play, penalty kill): a small penguin zips across on a gold wake, then the ice
sweeps over. Both reveal the card as the ice slides off behind a gold edge.
"""

import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import H, W
from teams.base import Colors, Team

GOLD, GOLD_DK = (252, 181, 20), (150, 100, 0)
WHITE, SHADE = (240, 248, 255), (150, 175, 210)
# The body is a touch above black, with a cool rim, so it reads against the dark arena.
BODY, FLIPPER, RIM = (12, 12, 18), (58, 60, 84), (112, 122, 165)
ARENA, BOARDS = (8, 8, 14), (20, 20, 32)
ICE_FAR, ICE, ICE_LINE = (60, 88, 124), (132, 170, 204), (205, 230, 248)
# The full-panel ice stays under kit.POWER_LIMIT, so the cap never dims it.
COVER, COVER_DK, CRACK, FROST = (34, 104, 184), (24, 82, 156), (110, 188, 240), (225, 245, 255)
RINK_Y = 19  # top edge of the ice

# The tiny penguin that slides along the bottom of the card, facing right.
TINY = """
.........rrr....
.....rrrrKKKr...
..rrrKKKKKKWKrr.
.rKKKKFFKKWWKGGG
rKWWWWWWWWWWWr..
GG.WWWWWWWWW....
""".strip().split("\n")
TINY_COLORS = {"K": BODY, "F": FLIPPER, "W": WHITE, "G": GOLD, "r": RIM}


def _sprite(rows):
    """An RGBA image from rows of letters; "." is clear."""
    img = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel((x, y), TINY_COLORS[c] + (255,))
    return img


def _rimmed(img):
    """The sprite with a one-pixel rim of light around it."""
    pad = Image.new("RGBA", (img.width + 2, img.height + 2), (0, 0, 0, 0))
    pad.paste(img, (1, 1))
    alpha = pad.getchannel("A")
    out = Image.new("RGBA", pad.size, (0, 0, 0, 0))
    out.paste(RIM + (255,), (0, 0), alpha.filter(ImageFilter.MaxFilter(3)))
    out.paste(pad, (0, 0), alpha)
    return out


def side_penguin(scale, left=False):
    """A penguin sliding on its belly, drawn at `scale` (1.0 is about 34x14) so big ones stay sharp."""
    w, h = round(36 * scale), round(15 * scale)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def at(*points):
        return [(x * scale, y * scale) for x, y in points]

    def oval(x0, y0, x1, y1, fill):
        d.ellipse(at((x0, y0), (x1, y1)), fill=fill)

    d.polygon(at((0, 9), (4, 9), (5, 12), (0, 14)), fill=GOLD)  # feet, kicked up behind
    d.polygon(at((1, 11), (7, 6), (15, 3), (24, 4), (28, 8), (26, 13), (8, 14), (3, 12)), fill=BODY)
    oval(21, 0, 32, 11, BODY)  # head, held up
    d.polygon(at((6, 11), (14, 9), (23, 9), (27, 7), (30, 9), (26, 13), (10, 14)), fill=WHITE)  # belly
    d.line(at((9, 14), (25, 14)), fill=SHADE)
    oval(25.5, 2.5, 29.5, 6, WHITE)  # eye patch
    d.rectangle(at((27.5, 3.5), (28.4, 4.6)), fill=BODY)
    d.polygon(at((31, 4), (35.5, 7), (31, 8)), fill=GOLD)  # beak
    d.line(at((31, 6.5), (34, 7)), fill=GOLD_DK)
    d.polygon(at((19, 6), (22, 8), (11, 11), (8, 10)), fill=FLIPPER)  # flipper, swept back
    img = _rimmed(img)
    return img.transpose(Image.FLIP_LEFT_RIGHT) if left else img


def front_penguin(scale):
    """The same penguin head-on: flippers spread, belly on the ice, beak coming at us."""
    size = round(34 * scale), round(24 * scale)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def at(*points):
        return [(x * scale, y * scale) for x, y in points]

    def oval(x0, y0, x1, y1, fill):
        d.ellipse(at((x0, y0), (x1, y1)), fill=fill)

    for side in (lambda x: x, lambda x: 33 - x):
        d.polygon(at((side(10), 12), (side(1), 19), (side(0), 22), (side(5), 21), (side(12), 17)), fill=FLIPPER)
    oval(7, 8, 26, 25, BODY)  # body
    oval(9, 0, 24, 15, BODY)  # head
    oval(10, 14, 23, 26, WHITE)  # belly
    for side in (lambda x: x, lambda x: 33 - x):
        x0, x1 = sorted((side(10.5), side(15)))
        oval(x0, 4, x1, 10, WHITE)  # eye patch
        x0, x1 = sorted((side(12.5), side(14.5)))
        oval(x0, 6, x1, 8.5, BODY)  # eye
        x0, x1 = sorted((side(6), side(11)))
        oval(x0, 21, x1, 24, GOLD)  # foot
    d.polygon(at((13.5, 9.5), (19.5, 9.5), (16.5, 14.5)), fill=GOLD)  # beak
    d.line(at((14, 11), (19, 11)), fill=GOLD_DK)
    return _rimmed(img)


def place(img, sprite, cx, cy):
    """Paste a sprite centred on (cx, cy)."""
    img.paste(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)), sprite)


def rink(tick):
    """The dark arena: a few lights, the boards with a gold rail, and the ice."""
    img = kit.canvas(ARENA)
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    for n in range(10):  # crowd camera flashes
        point = (rng.randrange(W), rng.randrange(0, 9))
        d.point(point, fill=WHITE if (tick + n * 3) % 17 == 0 else (48, 48, 70))
    d.rectangle([0, 12, W - 1, RINK_Y - 1], fill=BOARDS)
    d.line([(0, RINK_Y - 1), (W - 1, RINK_Y - 1)], fill=GOLD_DK)
    for y in range(RINK_Y, H):
        k = (y - RINK_Y) / (H - 1 - RINK_Y)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * k) for a, b in zip(ICE_FAR, ICE)))
    for x in range(-16 + (tick * 3) % 16, W, 16):  # skate scratches drift past
        d.line([(x, RINK_Y + 3), (x + 4, RINK_Y + 3)], fill=ICE_LINE)
        d.line([(x + 8, RINK_Y + 9), (x + 11, RINK_Y + 9)], fill=ICE_LINE)
    return img, d


def spray(d, x, y, rng, count, direction, reach=14, rise=6):
    """Chips of ice and gold thrown from (x, y) toward `direction` (-1 left, 1 right)."""
    for _ in range(count):
        dist = rng.randrange(0, reach)
        px = x + direction * dist
        py = y - rng.randrange(0, max(1, rise * (dist + 3) // reach))
        chip = WHITE if rng.random() < 0.7 else GOLD
        d.point((px, py), fill=chip)
        if rng.random() < 0.3:
            d.point((px + direction, py), fill=chip)


def jag(y):
    """How far the ice edge juts at row y."""
    return (0, 1, 2, 3, 1, 0, 2, 1)[y % 8]


def ice_cover(img, edge):
    """Ice over everything right of a slanted, jagged line at `edge`, with a gold lip."""
    px = img.load()
    for y in range(H):
        for x in range(W):
            depth = x + 0.5 * y + jag(y) - edge
            if depth > 2:
                if (x - y) % 23 == 0 or (x + 2 * y) % 37 == 0:
                    px[x, y] = CRACK
                elif (x * 7 + y * 13) % 97 == 0:
                    px[x, y] = FROST
                else:
                    px[x, y] = COVER if (x + 3 * y) % 29 < 19 else COVER_DK
            elif depth > 0:
                px[x, y] = GOLD
            elif depth > -1:
                px[x, y] = FROST


class Penguins(Team):
    """The Penguins' art; see the module docstring."""

    name = "penguins"
    colors = Colors(primary=GOLD, secondary=WHITE, outline=GOLD_DK, highlight=WHITE)

    def __init__(self):
        """Seed the spray so every run draws the same frames."""
        self.rng = random.Random(61)

    def intro(self):
        """Slide across, slide back closer, then head-on until the ice swallows the panel."""
        frames = []
        for i in range(8):  # left to right, far side of the rink
            f, d = rink(i)
            x = -14 + 94 * i / 7
            d.line([(0, 26), (x - 14, 26)], fill=ICE_LINE)
            spray(d, round(x) - 14, 26, self.rng, 14, -1)
            place(f, side_penguin(0.85), x, 20 + i % 2 * 0.5)
            frames.append(f)
        for i in range(7):  # back again, closer
            f, d = rink(i + 8)
            x = 90 - 116 * i / 6
            d.line([(x + 18, 30), (W - 1, 30)], fill=ICE_LINE)
            spray(d, round(x) + 18, 30, self.rng, 26, 1, reach=20, rise=10)
            place(f, side_penguin(1.4, left=True), x, 20)
            frames.append(f)
        for i, (scale, cy) in enumerate(((0.3, 18), (0.45, 19), (0.65, 19), (0.85, 19), (1.05, 19), (1.35, 20))):
            f, d = rink(i + 15)  # straight at us
            for side in (-1, 1):
                spray(d, 32 + side * round(8 * scale), round(cy + 11 * scale), self.rng, 6 + i * 8, side, 10 + i * 5, 4 + i * 4)
            place(f, front_penguin(scale), 32, cy + i % 2 * 0.5)
            frames.append(f)
        for i, edge in enumerate((58, 36, 14)):  # its spray swallows the panel
            f = frames[-1].copy()
            d = ImageDraw.Draw(f)
            for side in (-1, 1):
                spray(d, 32, 28, self.rng, 120 + i * 60, side, 34, 24 + i * 4)
            ice_cover(f, edge)
            frames.append(f)
        return frames + [self._ice()] * 2

    def quick_intro(self):
        """A small penguin zips across on a gold wake; the ice sweeps in after it."""
        frames = []
        for i in range(6):
            f, d = rink(i * 2)
            x = -12 + 90 * i / 5
            d.polygon([(x - 46, 26), (x - 10, 22), (x - 10, 28)], fill=GOLD_DK)
            d.line([(x - 36, 26), (x - 10, 26)], fill=GOLD)
            spray(d, round(x) - 13, 28, self.rng, 12, -1)
            place(f, side_penguin(0.85), x, 22)
            frames.append(f)
        for edge in (56, 30, 6):
            f = frames[-1].copy()
            ice_cover(f, edge)
            frames.append(f)
        return frames + [self._ice()]

    def uncover(self, card, progress):
        """The ice slides off to the right behind its gold lip."""
        ice_cover(card, -6 + (W + 22) * progress)

    def background(self, img, tick):
        """Faint skate scratches drifting behind the words."""
        d = ImageDraw.Draw(img)
        for k in range(5):
            x = (k * 17 - tick * 2) % (W + 10) - 5
            d.line([(x, 3 + k * 6), (x + 5, 3 + k * 6)], fill=(30, 30, 46))

    def foreground(self, img, tick):
        """A tiny penguin sliding along the bottom edge."""
        d = ImageDraw.Draw(img)
        d.line([(0, H - 1), (W - 1, H - 1)], fill=(60, 84, 112))
        x = (tick * 3 + 12) % (W + 34) - 17
        d.line([(x - 8, H - 2), (x - 2, H - 2)], fill=ICE_LINE)
        sprite = _sprite(TINY)
        img.paste(sprite, (x, H - 1 - sprite.height), sprite)

    def _ice(self):
        """The panel fully iced over."""
        img = kit.canvas()
        ice_cover(img, -10)
        return img
