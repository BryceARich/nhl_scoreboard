"""Toronto Maple Leafs: blue and white maple leaves on the wind.

Long intro (goal, win): leaves blow past, the wind winds them into a vortex, and one big leaf bursts out of the
middle before the panel breaks apart into the card. Quick intro (power play, penalty kill): a gust of big leaves
blows across and its tail drags the card in. The card has blue letters with a white outline, faint leaves drifting
behind and a blue and white stripe along the bottom.

The leaves are natural maple leaves, hand-drawn as pixels and leaned by shearing, never rotated, so they stay crisp.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

BLUE, BLUE_HI, BLUE_LO = (20, 82, 216), (110, 170, 255), (8, 30, 92)
WHITE, NIGHT = (246, 246, 250), (4, 8, 28)
LEAF_COLORS = (BLUE, WHITE, BLUE_HI)
WIND, FAINT = (60, 84, 140), (46, 56, 86)

# Hand-drawn maple leaves: '#' blade, '|' vein or stem.
BIG = [
    "........#........",
    ".......###.......",
    "....#..#|#..#....",
    "....##.#|#.##....",
    "....####|####....",
    "#....###|###....#",
    "##.#.###|###.#.##",
    ".###|##.|.##|###.",
    "#####|##|##|#####",
    ".######|||######.",
    "...#####|#####...",
    ".....###|###.....",
    "....###.|.###....",
    "........|........",
    "........|........",
]
MID = [
    ".....#.....",
    "....###....",
    ".#..#|#..#.",
    ".##.#|#.##.",
    "..###|###..",
    "#.|##|##|.#",
    "###||||####",
    ".####|####.",
    "...##|##...",
    "..#..|..#..",
    ".....|.....",
]
TINY = [
    "...#...",
    ".#.#.#.",
    ".#####.",
    "#######",
    ".#####.",
    "..#|#..",
    "...|...",
]
# The finale leaf, filling the height of the panel.
HUGE = [
    "...............#...............",
    "..............###..............",
    "..............#|#..............",
    "...........#.##|##.#...........",
    "...........####|####...........",
    "............###|###............",
    "....#........##|##........#....",
    "....##........#|#........##....",
    "....####......#|#......####....",
    ".....#|##.....#|#.....##|#.....",
    "#.....#|##...##|##...##|#.....#",
    "##.....##|#..##|##..#|##.....##",
    ".###....##|.###|###.|##....###.",
    "..##|#...##|###|###|##...#|##..",
    ".####||#####|##|##|#####||####.",
    "#######|||###|#|#|###|||#######",
    "..##########|||#|||##########..",
    "......########|||########......",
    "........#####.#|#.#####........",
    "......####.....|.....####......",
    "......#........|........#......",
    "...............|...............",
    "...............|...............",
    "...............|...............",
]
VEIN = {BLUE: BLUE_HI, WHITE: (140, 166, 220), BLUE_HI: BLUE}


def sprite(d, cx, cy, art, fill, lean=0.0, rim=True, veins=True):
    """Draw a leaf centered at (cx, cy). `lean` shears it left or right, which keeps every pixel crisp."""
    h, w = len(art), len(art[0])
    cells = {
        (round(cx) - w // 2 + x + round((h // 2 - y) * lean), round(cy) - h // 2 + y): c
        for y, row in enumerate(art)
        for x, c in enumerate(row)
        if c != "."
    }
    if rim:  # a dark edge keeps overlapping leaves apart
        for x, y in cells:
            d.point([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], fill=NIGHT)
    vein = VEIN.get(fill, fill) if veins else fill
    for xy, c in cells.items():
        d.point(xy, fill=vein if c == "|" else fill)


def streak(d, x, y, length):
    """A wind streak ending at x, brighter at its near end."""
    d.line([(x - length, y), (x - length // 2, y)], fill=BLUE_LO)
    d.line([(x - length // 2 + 1, y), (x, y)], fill=WIND)


def blow_past(i):
    """Frame i of the opening: a few leaves cross the panel."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    for k, (start, y) in enumerate(((-6, 8), (-26, 23), (-48, 12))):
        x = start + i * 14
        y = y + 3 * math.sin(i * 0.8 + k * 2)
        streak(d, round(x) - 8, round(y), 10)
        sprite(d, x, y, MID, LEAF_COLORS[k], 0.35 * math.sin(i * 0.7 + k * 2))
    return img


def vortex(tick, count, pull):
    """Leaves orbiting the middle; `pull` 0..1 draws them from off the panel into the vortex."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    for arm in range(3):  # curved wind lines turning with the leaves
        for n in range(14):
            a = arm * 2.09 + tick * 0.5 - n * 0.13
            r = 8 + arm * 6 + n * 0.3 + (1 - pull) * 30
            d.point((32 + r * math.cos(a), 16 + r * 0.55 * math.sin(a)), fill=WIND if n < 6 else BLUE_LO)
    rng = random.Random(2)
    for k in range(count):
        a = k * 2.4 + tick * (0.35 + rng.random() * 0.2)  # golden-angle spacing keeps them apart
        home = 9 + 25 * ((k * 0.618) % 1)
        far = home + (1 - pull) * (30 + rng.random() * 20)
        x, y = 32 + far * math.cos(a), 16 + far * 0.55 * math.sin(a)
        art = BIG if k % 5 == 0 else MID
        sprite(d, x, y, art, LEAF_COLORS[k % 3], 0.35 * math.sin(tick * 0.6 + k * 2))
    return img


def burst(tick, art, lean):
    """The big leaf rising out of the middle of the vortex, ringed in white."""
    img = vortex(tick, 14, 1.0)
    img = Image.blend(img, kit.canvas(NIGHT), 0.65)  # push the vortex back so the leaf stands out
    d = ImageDraw.Draw(img)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):  # one pixel wide, so the points and notches survive
        sprite(d, 32 + dx, 16 + dy, art, WHITE, lean, rim=False, veins=False)
    sprite(d, 32, 16, art, BLUE, lean, rim=False)
    return img


class MapleLeafs(Team):
    name = "mapleleafs"
    colors = Colors(primary=BLUE, secondary=BLUE_HI, outline=WHITE, highlight=WHITE)

    def __init__(self):
        self.gust = False
        self._src = None

    def two_line_colors(self, flash):
        return (WHITE if flash else BLUE_HI), BLUE

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        spots = ((3, 3), (60, 9), (10, 23), (53, 27), (31, 0), (18, 14), (46, 17), (33, 29))
        for k, (x, y) in enumerate(spots):
            yy = (y + tick // 2) % (H + 8) - 4
            xx = x + round(2 * math.sin((tick + k * 5) * 0.2))
            sprite(d, xx, yy, TINY, BLUE_LO if k % 2 else FAINT, 0.3 * math.sin(tick * 0.3 + k), rim=False)

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            d.point((x, H - 1), fill=BLUE if (x - tick * 2) % 10 < 5 else WHITE)

    # --- long intro: leaf storm --------------------------------------------------------------------

    def intro(self):
        self.gust = False
        frames = [blow_past(i) for i in range(6)]
        frames += [vortex(i, 7 + i // 2, min(1.0, 0.5 + i * 0.05)) for i in range(13)]
        for i, (art, lean) in enumerate(((MID, -0.2), (BIG, 0.15), (HUGE, -0.08))):
            frames.append(burst(13 + i, art, lean))
        frames += [burst(16 + i, HUGE, 0.0) for i in range(6)]  # hold it long enough to see
        self._src = frames[-1]
        return frames

    def _shatter(self, card, progress):
        """The held frame breaks into tiles that spin outward off the card."""
        rng = random.Random(8)
        tile_size = 8
        for i in range(W // tile_size):
            for j in range(H // tile_size):
                x, y = i * tile_size, j * tile_size
                delay = math.hypot(x + 4 - 32, y + 4 - 16) / 75 + rng.random() * 0.1
                u = max(0.0, (progress - delay) / max(0.05, 1 - delay))
                tile = self._src.crop((x, y, x + tile_size, y + tile_size)).convert("RGBA")
                if u > 0:
                    tile = tile.rotate(rng.uniform(-90, 90) * u, resample=Image.NEAREST, expand=True)
                if u < 0.95:
                    card.paste(tile, (round(x + (x - 28) * u * 1.3), round(y + (y - 12) * u * 1.3)), tile)

    # --- quick intro: leaf gust --------------------------------------------------------------------

    def _leaves(self, img, head, tick):
        """Two staggered rows of big leaves, the leader at x = `head`."""
        d = ImageDraw.Draw(img)
        for k in range(7):
            x = round(head - k * 11)
            y = (8, 23)[k % 2] + round(2 * math.sin(tick * 0.9 + k))
            if -24 < x < W + 24:
                streak(d, x - 8, y - 2, 9)
                streak(d, x - 6, y + 4, 6)
                sprite(d, x, y, BIG, LEAF_COLORS[k % 3], 0.35 * math.sin(tick * 0.9 + k * 2))

    def quick_intro(self):
        self.gust = True
        frames = []
        for i in range(8):
            img = kit.canvas(NIGHT)
            self._leaves(img, 8 + i * 11, i)
            frames.append(img)
        return frames

    def uncover_frames(self, event):
        return 6 if event.quick else event.uncover

    def _drag(self, card, progress):
        """The tail of the gust drags the card in from the left."""
        head = 85 + progress * 72
        edge = max(0, round(head - 77))  # just behind the last leaf
        if edge < W:
            ImageDraw.Draw(card).rectangle([edge, 0, W, H], fill=NIGHT)
        self._leaves(card, head, 8 + round(progress * 5))

    def uncover(self, card, progress):
        if self.gust:
            self._drag(card, progress)
        else:
            self._shatter(card, progress)
