"""Buffalo Sabres: a buffalo charge and a sabre duel, in blue and gold.

Long intro (goal, win): an original buffalo stands in side profile on a snowy plain, paws and
snorts with its head down, turns its head to us, charges and crashes through the panel; the pieces
fall away from the card.
Quick intro (power play, penalty kill): two curved sabres swing in from the lower corners, cross
with a clash and cut the panel along both diagonals; the four quarters slide away.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

BLUE, GOLD, WHITE = (28, 96, 228), (255, 184, 28), (246, 246, 250)
BROWN, DARK, MANE, HORN = (146, 90, 48), (82, 46, 26), (110, 66, 34), (244, 230, 190)
RIM, EYE, NOSE = (204, 142, 84), (255, 70, 30), (16, 8, 6)
SNOW, STEAM = (214, 232, 250), (232, 242, 252)
STEEL, STEEL_HI = (150, 172, 214), (255, 255, 255)
GRIP = (150, 74, 40)
GROUND = 29  # row the hooves stand on

# The buffalo in profile, facing right: a small rump, a huge hump over the shoulders.
BODY = """
...............RRRR.......
.............RRMMMMRR.....
...........RRMMMMMMMMR....
.........RRMMMMMMMMMMMR...
....RRRRRMMMMMMMMMMMMMMR..
..RRBBBBBBMMMMMMMMMMMMMM..
.RBBBBBBBBBMMMMMMMMMMMMM..
RBBBBBBBBBBBMMMMMMMMMMMM..
.BBBBBBBBBBBMMMMMMMMMMMM..
.BBBBBBBBBBBBMMMMMMMMMMM..
..BBBBBBBBBBBBMMMMMMMMM...
..DBBBBDDDDDDBBMMMMMMM....
""".strip().split("\n")
# Its head, carried low: curved horn, red eye, blunt muzzle and a beard.
HEAD = """
.........O...
........O....
.......OO....
...DDDDDOO...
..DDDDDDDDD..
.DDDDDDDeDDD.
DDDDDDDDDDDD.
DDDDDDDDDBBBB
DDDDDDDDBBBBn
.DDDDDDDBBBB.
..DDDDDD.....
...DDDD......
....DD.......
""".strip().split("\n")
PALETTE = {"R": RIM, "M": MANE, "B": BROWN, "D": DARK, "O": HORN, "e": EYE, "n": NOSE}


def paint(d, rows, x, y):
    """Draw rows of palette letters with the top left at (x, y); "." is clear."""
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                d.point((x + i, y + j), fill=PALETTE[c])


def side_buffalo(d, x, paw=0, dip=0, head=True):
    """The buffalo in profile, its left edge at x, about 34 px long and 19 px tall."""
    top = GROUND - 17
    d.line([(x + 1, top + 6), (x - 3, top + 9), (x - 3, top + 12)], fill=MANE)  # tail and tuft
    d.rectangle([x - 4, top + 12, x - 2, top + 14], fill=DARK)
    for lx, color in ((6, DARK), (19, DARK), (2, BROWN), (15, MANE)):  # far legs first
        lift = 3 if paw and lx == 19 else 0
        reach = 3 if lift else 0
        d.line([(x + lx, top + 11), (x + lx + reach, GROUND - lift)], fill=color, width=2)
        d.line([(x + lx + reach, GROUND - lift), (x + lx + reach + 1, GROUND - lift)], fill=HORN if lift else NOSE)
    d.rectangle([x + 14, top + 11, x + 18, top + 13], fill=MANE)  # shaggy front leg
    paint(d, BODY, x, top)
    if head:
        paint(d, HEAD, x + 19, top + 3 + dip)


def buffalo_head(d, cx, cy, r, snort=0):
    """A front-view buffalo head, half-width r: shaggy mane, curved horns, broad muzzle. snort 0..2 blows steam."""
    s = r / 12

    def at(*points):
        return [(cx + x * s, cy + y * s) for x, y in points]

    def oval(x, y, rx, ry, fill):
        d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)

    for side in (-1, 1):  # horns: out, then curling up
        d.polygon(at((side * 8, -6), (side * 14, -6), (side * 18, -13), (side * 15, -17), (side * 13, -11), (side * 8, -10)), fill=HORN)
    oval(0, -2.5, 13, 8.5, MANE)  # the shaggy mane
    for a in range(180, 361, 20):
        oval(13 * math.cos(math.radians(a)), -3 + 9 * math.sin(math.radians(a)), 2, 2, DARK)
    d.polygon(at((-9, -5), (9, -5), (7, 9), (-7, 9)), fill=BROWN)  # the long face
    d.polygon(at((-4, 8), (4, 8), (0, 17)), fill=DARK)  # beard
    oval(0, 9, 8, 5, RIM)  # broad muzzle
    for side in (-1, 1):
        oval(side * 3.5, 9, 1.7, 1.5, NOSE)
        oval(side * 5.5, -0.5, 1.8, 1.4, EYE)
        d.line(at((side * 8.5, -4), (side * 3, -2)), fill=DARK, width=max(1, round(1.4 * s)))  # angry brow
        for k in range(snort):
            oval(side * (9 + k * 5), 11 + k * 2, 2 + k, 1.5 + k, STEAM)


def puff(d, x, y, r):
    """A cloud of steam or snow."""
    d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=STEAM)


def scene(tick, storm=18):
    """A blue night sky over a snowy plain, with snow blowing across."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(20):
        t = y / 19
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((6, 14, 44), (36, 66, 132))))
    d.rectangle([0, 20, W - 1, H - 1], fill=(128, 160, 208))
    d.line([(0, 20), (W - 1, 20)], fill=SNOW)
    rng = random.Random(6)
    for _ in range(storm):
        x = (rng.randrange(W) - tick * 3) % W
        y = (rng.randrange(H) + tick * 2) % H
        d.point((x, y), fill=WHITE)
    return img, d


def sabre(d, hilt, tip, curve):
    """A curved sabre from hilt to tip: steel blade with a bright edge, gold guard and pommel, leather grip."""
    (hx, hy), (tx, ty) = hilt, tip
    length = math.hypot(tx - hx, ty - hy) or 1
    ux, uy = (tx - hx) / length, (ty - hy) / length
    nx, ny = -uy, ux
    points = []
    for i in range(13):
        t = i / 12
        bow = curve * math.sin(math.pi * t)
        points.append((hx + (tx - hx) * t + nx * bow, hy + (ty - hy) * t + ny * bow))
    d.line(points, fill=STEEL, width=3)
    d.line(points, fill=STEEL_HI, width=1)
    d.line([(hx + nx * 3.5, hy + ny * 3.5), (hx - nx * 3.5, hy - ny * 3.5)], fill=GOLD)  # crossguard
    end = (hx - ux * 5, hy - uy * 5)
    d.line([(hx - ux, hy - uy), end], fill=GRIP, width=2)
    d.rectangle([end[0] - 1, end[1] - 1, end[0], end[1]], fill=GOLD)  # pommel


CROSS_A, CROSS_B = ((12, 25), (52, 3)), ((52, 25), (12, 3))


def duel(a=CROSS_A, b=CROSS_B):
    """Two sabres, crossed unless told otherwise, on a deep blue field."""
    img = kit.canvas((8, 20, 62))
    d = ImageDraw.Draw(img)
    rng = random.Random(2)
    for _ in range(22):
        d.point((rng.randrange(W), rng.randrange(H)), fill=(60, 90, 160))
    sabre(d, *a, curve=4.5)
    sabre(d, *b, curve=-4.5)
    return img, d


def cuts(img, both=True):
    """Slash the panel along one diagonal, or both: a gold glow with a white core."""
    d = ImageDraw.Draw(img)
    for line in ([(0, 0), (W - 1, H - 1)], [(W - 1, 0), (0, H - 1)])[: 2 if both else 1]:
        d.line(line, fill=GOLD, width=3)
        d.line(line, fill=WHITE, width=1)


def crash(stage):
    """The buffalo fills the panel and hits the glass: stage 0 flashes, stage 1 shows the cracks."""
    img, d = scene(15, storm=30)
    buffalo_head(d, 32, 12, 28)
    if stage == 0:
        img = Image.blend(img, kit.canvas(WHITE), 0.75)
    d = ImageDraw.Draw(img)
    rng = random.Random(14)
    for a in range(0, 360, 40):
        x, y = 32.0, 18.0
        for _ in range(4):
            angle = math.radians(a + rng.randrange(-22, 22))
            nx, ny = x + 10 * math.cos(angle), y + 6.5 * math.sin(angle)
            d.line([(x, y), (nx, ny)], fill=WHITE)
            x, y = nx, ny
    return img


def shards(card, progress):
    """The broken panel falls off the card in tumbling tiles, the middle ones first."""
    source = crash(1)
    rng = random.Random(5)
    size = 8
    for i in range(W // size):
        for j in range(H // size):
            delay = math.hypot(i * size + 4 - 32, j * size + 4 - 16) / 75 + rng.random() * 0.1
            turn = rng.uniform(-60, 60)
            u = max(0.0, (progress - delay) / (1 - delay))
            if u >= 0.95:
                continue
            tile = source.crop((i * size, j * size, i * size + size, j * size + size)).convert("RGBA")
            tile = tile.rotate(turn * u, resample=Image.NEAREST, expand=True)
            x = i * size + (i * size - 28) * u * 0.7
            card.paste(tile, (round(x), round(j * size + 30 * u * u)), tile)


def quarters(card, progress):
    """The cut panel's four quarters slide apart."""
    img = duel()[0]
    cuts(img)
    middle = (32, 16)
    for corners, (dx, dy) in (
        (((0, 0), (64, 0)), (0, -1)),
        (((64, 0), (64, 32)), (1, 0)),
        (((64, 32), (0, 32)), (0, 1)),
        (((0, 32), (0, 0)), (-1, 0)),
    ):
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon((*corners, middle), fill=255)
        offset = (round(dx * progress * 44), round(dy * progress * 24))
        piece = Image.new("L", (W, H), 0)
        piece.paste(mask, offset)
        moved = kit.canvas()
        moved.paste(img, offset)
        card.paste(moved, (0, 0), piece)


class Sabres(Team):
    """The Sabres' art; see the module docstring."""

    name = "sabres"
    colors = Colors(primary=BLUE, secondary=(90, 160, 255), outline=GOLD, highlight=WHITE)

    def __init__(self):
        """Start with the charge; quick_intro switches the reveal to the duel's quarters."""
        self.dueling = False

    def intro(self):
        """Stand, paw and snort in profile, turn to face us, charge, and hit the glass."""
        frames = []
        for i in range(4):  # standing in the snow
            img, d = scene(i)
            side_buffalo(d, 14)
            frames.append(img)
        for i, (paw, dip, steam) in enumerate(((1, 1, 0), (0, 2, 0), (1, 3, 1), (0, 3, 2), (1, 4, 1), (0, 4, 2))):
            img, d = scene(i + 4)
            side_buffalo(d, 14, paw, dip)
            for k in range(steam):
                puff(d, 48 + k * 5, 25 + dip // 2 + k, 2 + k)
            if paw:  # snow thrown back by the hoof
                for k in range(8):
                    d.point((31 - k * 2, GROUND - (k % 4)), fill=WHITE)
            frames.append(img)
        img, d = scene(10, storm=22)  # still side on, its head swings round to us
        side_buffalo(d, 14, head=False)
        buffalo_head(d, 42, 19, 8)
        frames.append(img)
        rng = random.Random(9)
        for i, (r, cy) in enumerate(((12, 17), (14, 17), (16, 17), (19, 16), (22, 15), (26, 13))):  # CHARGE
            img, d = scene(i + 11, storm=30)
            for _ in range(8 + i * 6):  # snow kicked up around it
                x = 32 + rng.choice((-1, 1)) * (r + rng.randrange(0, 12))
                puff(d, x, 29 - rng.randrange(0, 4 + i * 2), 1.5)
            buffalo_head(d, 32 + (1 if i % 2 else -1), cy - i % 2, r, snort=1 if i < 3 else 0)
            frames.append(img)
        return frames + [crash(0), crash(1)]

    def quick_intro(self):
        """The sabres swing in, clash, and cut both diagonals."""
        self.dueling = True
        frames = [
            duel(((-6, 34), (12, 20)), ((70, 34), (52, 20)))[0],
            duel(((2, 31), (34, 10)), ((62, 31), (30, 10)))[0],
            duel()[0],
        ]
        for k, r in enumerate((11, 13)):  # CLASH: a flash, then flying sparks
            img, d = duel()
            for a in range(0, 360, 30):
                angle = math.radians(a + k * 15)
                start = (32 + k * 7 * math.cos(angle), 15 + k * 5 * math.sin(angle))
                end = (32 + (r + k * 6) * math.cos(angle), 15 + (r + k * 6) * math.sin(angle) * 0.7)
                d.line([start, end], fill=GOLD if a % 60 else WHITE)
            frames.append(Image.blend(img, kit.canvas(WHITE), 0.5) if k == 0 else img)
        for both in (False, True):
            img = duel()[0]
            cuts(img, both)
            frames.append(img)
        return frames

    def uncover(self, card, progress):
        """Quarters after the duel, shards after the charge."""
        (quarters if self.dueling else shards)(card, progress)

    def background(self, img, tick):
        """Faint blue snow drifting down, and a snow line along the bottom edge.

        All of it is here, not in front, so the two-line card gets it too.
        """
        d = ImageDraw.Draw(img)
        for k in range(10):
            d.point(((k * 13 + 3 - tick) % W, (k * 7 + tick) % (H - 2)), fill=(52, 76, 132))
        d.line([(0, H - 1), (W - 1, H - 1)], fill=(120, 150, 196))
        for x in range(2, W, 7):
            d.point((x, H - 2), fill=(170, 195, 232))

    def two_line_colors(self, flash):
        """Blue letters over a gold shadow: a full outline would fill the gaps between these small ones."""
        colors = self.colors
        if flash:
            return colors.secondary, colors.highlight
        return colors.primary, colors.outline
