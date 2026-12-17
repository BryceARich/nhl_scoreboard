"""St. Louis Blues: a sax solo under the Arch, in blue and gold.

Long intro (goal, win): a saxophone player in a blue jacket and hat plays with the Gateway Arch behind; blue and gold
notes stream from the bell, swell and flood the panel blue, and the card bursts out of the middle in a ring of gold notes.
Quick intro (power play, penalty kill): blue and gold notes pour down the panel, then fall away to show the card.
Card: blue letters with a gold outline, faint notes drifting up behind and a blue wave along the bottom.
The player, saxophone, Arch, notes and lettering are original drawings.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

BLUE, BLUE_HI, BLUE_LO, NAVY = (24, 90, 224), (96, 166, 255), (14, 44, 122), (8, 18, 60)
GOLD, GOLD_HI, GOLD_LO, WHITE = (255, 184, 24), (255, 236, 150), (156, 96, 8), (246, 246, 250)
SKIN, SKIN_LO, NIGHT, STAGE = (198, 136, 98), (140, 88, 62), (4, 6, 22), (58, 34, 20)
STEEL, STEEL_HI = (112, 132, 176), (200, 214, 242)

# The saxophone, pixel by pixel, facing right: mouthpiece and curved neck at the top left, a body that widens going
# down, the U-shaped bow, and the flared bell turned up. G gold, H bright edge, L shade, M mouthpiece, K keys.
SAX = (
    "...GGG..............",
    "MMHG.GG.............",
    "M.....HG............",
    "......HG............",
    "......HGK...........",
    "......HGG...........",
    ".......HGK..........",
    ".......HGG..........",
    ".......HGGK..HHHHHHH",
    "........HGG..HLLLLLG",
    "........HGGK..HLLLG.",
    "........HGGG..HGGGL.",
    ".........HGGK.HGGL..",
    ".........HGGG.HGGL..",
    ".........HGGGKHGGL..",
    "..........HGGGGGGL..",
    "..........HGGGGGL...",
    "...........LGGGL....",
    "............LLL.....",
)
SAX_INKS = {"G": GOLD, "H": GOLD_HI, "L": GOLD_LO, "M": (216, 218, 228), "K": WHITE}
SAX_AT = (16, 10)  # where the sprite's top left goes; the mouthpiece meets the player's lips
BELL = (SAX_AT[0] + 16, SAX_AT[1] + 8)  # the mouth of the bell, where the notes come out

# Note shapes by size: (head's half width, half height, stem height).
NOTE_SIZES = {1: (1, 1, 5), 2: (2, 1, 8), 3: (3, 2, 11)}


def note(d, x, y, color, size=1, double=False):
    """A music note with its head centred at (x, y): one with a flag, or two joined by a beam."""
    rx, ry, stem = NOTE_SIZES[min(size, 3)]
    x, y = round(x), round(y)
    heads = ((x, y), (x + 2 * rx + 3, y - 1)) if double else ((x, y),)
    for hx, hy in heads:
        d.ellipse([hx - rx - (size > 1), hy - ry, hx + rx, hy + ry], fill=color)
        d.line([(hx + rx, hy), (hx + rx, hy - stem)], fill=color)
    if double:
        (ax, ay), (bx, by) = heads
        for dy in range(min(size + 1, 3)):
            d.line([(ax + rx, ay - stem + dy), (bx + rx, by - stem + dy)], fill=color)
    else:
        top = y - stem
        d.line([(x + rx, top), (x + rx + rx + 1, top + rx + 1), (x + rx + rx, top + 2 * rx + 1)], fill=color)


def arch(d):
    """The Gateway Arch: a tall tapering steel curve, lit along its left side."""
    points = []
    for i in range(61):
        t = i / 30 - 1
        rise = 1 - (math.cosh(3 * t) - 1) / (math.cosh(3) - 1)
        points.append((44 + 17 * t, 28 - 27 * rise))
    for i in range(60):
        half = 0.5 + 1.1 * abs((i + 0.5) / 30 - 1)  # thick at the feet, thin at the top
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        d.line([(x0, y0), (x1, y1)], fill=STEEL, width=max(1, round(2 * half)))
    d.line([(round(x), round(y)) for x, y in points[:31]], fill=STEEL_HI)


def saxophone(img, x, y):
    """The sprite with a dark edge round it, so it stands clear of the jacket and the Arch."""
    d = ImageDraw.Draw(img)
    inks = [(x + cx, y + cy, SAX_INKS[ch]) for cy, row in enumerate(SAX) for cx, ch in enumerate(row) if ch != "."]
    for px, py, _ in inks:
        d.rectangle([px - 1, py - 1, px + 1, py + 1], fill=NIGHT)
    for px, py, color in inks:
        d.point((px, py), fill=color)


def player(img, tick):
    """The player in profile: hat with a gold band, shades, blue jacket, and both hands on the keys."""
    d = ImageDraw.Draw(img)
    tap = tick % 4 // 2  # a tapping foot
    d.line([(9, 23), (7, 29)], fill=(44, 46, 74), width=3)
    d.line([(14, 23), (17, 29 - tap)], fill=(44, 46, 74), width=3)
    d.line([(5, 30), (8, 30)], fill=(120, 120, 140))
    d.line([(16, 30 - tap), (20, 30 - 2 * tap)], fill=(120, 120, 140))
    d.polygon([(7, 13), (13, 12), (16, 23), (7, 24)], fill=BLUE)  # jacket
    d.line([(7, 14), (7, 23)], fill=BLUE_HI)
    d.line([(13, 13), (13, 17)], fill=WHITE)  # shirt
    d.rectangle([11, 10, 12, 12], fill=SKIN_LO)  # neck
    d.rectangle([10, 6, 15, 11], fill=SKIN)  # face
    d.point((16, 8), fill=SKIN)  # nose
    d.point((10, 11), fill=(0, 0, 0))
    d.line([(12, 7), (15, 7)], fill=(16, 16, 24))  # shades
    d.rectangle([9, 2, 14, 4], fill=BLUE)  # hat
    d.line([(10, 1), (13, 1)], fill=BLUE_HI)
    d.line([(9, 4), (14, 4)], fill=GOLD)
    d.line([(8, 5), (17, 5)], fill=BLUE_HI)  # brim


def hands(img, tick):
    """The arms reach round in front of the saxophone; the fingers move with the tune."""
    d = ImageDraw.Draw(img)
    finger = (tick // 2) % 2
    near, far = (21, 16 + finger), (23, 22 - finger)
    d.line([(9, 15), (12, 20), near], fill=BLUE_HI, width=2)  # near arm: shoulder, elbow, hand
    d.line([(13, 22), (17, 25), far], fill=BLUE, width=2)  # far arm, coming round from behind
    for x, y in (near, far):
        d.rectangle([x, y - 1, x + 2, y + 1], fill=SKIN)
        d.point((x + 2, y), fill=SKIN_LO)  # the gap between the fingers


class Blues(Team):
    name = "blues"
    colors = Colors(primary=BLUE, secondary=BLUE_HI, outline=GOLD, highlight=WHITE)
    mode = "sax"

    def two_line_colors(self, flash):
        """Lighter blue letters with a blue shadow, alternating with gold."""
        return (GOLD if flash else BLUE_HI), BLUE_LO if flash else BLUE

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k, (x, y) in enumerate(((2, 8), (57, 12), (12, 29), (50, 31), (31, 4), (60, 26))):
            note(d, x, (y - tick // 2) % (H + 8), (18, 44, 116) if k % 2 else (86, 60, 8), double=k == 2)

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            top = H - 2 + round(math.sin((x + tick * 2) * 0.35))
            d.line([(x, top), (x, H - 1)], fill=BLUE_LO)
            d.point((x, top), fill=BLUE)

    # --- long intro: sax solo -----------------------------------------------------------------------------------

    def _stage(self, tick):
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        arch(d)
        d.rectangle([0, 30, W - 1, H - 1], fill=STAGE)
        player(img, tick)
        saxophone(img, *SAX_AT)
        hands(img, tick)
        return img

    def _stream(self, img, tick):
        """The notes in the air: one leaves the bell every third frame, weaving up and to the right."""
        d = ImageDraw.Draw(img)
        for k, born in enumerate(range(3, tick + 1, 3)):
            age = tick - born
            x = BELL[0] + 2 + age * 2.4
            y = BELL[1] - 2 - age * 0.5 + 3.5 * math.sin(age * 0.6 + k * 2.1)
            note(d, x, y, GOLD if k % 2 else BLUE_HI, 2 if age > 7 else 1, double=k % 3 == 2)

    def intro(self):
        self.mode = "sax"
        frames = []
        for i in range(22):
            img = self._stage(i)
            self._stream(img, i)
            frames.append(img)
        rng = random.Random(11)
        spots = [(rng.randrange(-4, W), rng.randrange(8, H + 8)) for _ in range(60)]
        last = frames[-1]
        for i in range(7):  # the notes swell until they flood the panel blue
            img = last.copy()
            d = ImageDraw.Draw(img)
            for k, (x, y) in enumerate(spots[: 5 + i * 9]):
                note(d, x, y - i, GOLD if k % 3 == 0 else (BLUE_HI if k % 3 == 1 else BLUE), 2 + (i > 2), k % 4 == 0)
            if i >= 4:
                img = Image.blend(img, kit.canvas(BLUE), (0.45, 0.75, 1.0)[i - 4])
            frames.append(img)
        return frames

    def _burst(self, card, progress):
        """Blue with a hole opening from the middle, a ring of gold notes on its edge."""
        r = progress * 42
        mask = Image.new("L", (W, H), 255)
        ImageDraw.Draw(mask).ellipse([31.5 - r, 16 - r * 0.7, 31.5 + r, 16 + r * 0.7], fill=0)
        card.paste(kit.canvas(BLUE), (0, 0), mask)
        d = ImageDraw.Draw(card)
        for k in range(10):
            a = math.radians(k * 36 + progress * 40)
            note(d, 31 + math.cos(a) * r, 18 + math.sin(a) * r * 0.7, GOLD_HI if k % 2 else GOLD, 1)

    # --- quick intro: note cascade ------------------------------------------------------------------------------

    def _rain(self, fall):
        """A full panel of notes on navy, `fall` pixels further down than at the start."""
        img = kit.canvas(NAVY)
        d = ImageDraw.Draw(img)
        rng = random.Random(21)
        rows = 4  # a staggered grid, so falling notes never run into each other
        for col in range(6):
            for row in range(rows):
                k = col * rows + row
                x = col * 11 + 2 + rng.randrange(3)
                y = (row * 12 + col * 5 + fall) % (rows * 12) - 3
                note(d, x, y, GOLD if (col + row) % 2 else BLUE_HI, 1, double=k % 5 == 1)
        return img

    def quick_intro(self):
        self.mode = "cascade"
        frames = []
        for i, front in enumerate((6, 12, 19, 26, 32, 32, 32, 32)):  # the cascade's leading edge
            sheet = self._rain(i * 4)
            img = kit.canvas()
            img.paste(sheet.crop((0, 0, W, front)), (0, 0))
            d = ImageDraw.Draw(img)
            if front < H:
                for k in range(7):  # notes running ahead of the rest
                    note(d, (k * 19 + 4) % W - 1, front + 2 + (k * 5) % 9, GOLD if k % 2 else BLUE_HI, 1)
            frames.append(img)
        return frames

    def _fall(self, card, progress):
        """The cascade drops off the bottom, showing the card from the top down."""
        top = round(progress * (H + 6))
        if top < H:
            card.paste(self._rain(28 + round(progress * 16)).crop((0, top, W, H)), (0, top))
        d = ImageDraw.Draw(card)
        for k in range(9):  # the last notes fall past
            note(d, (k * 7 + 3) % W, top + (k * 5) % 9, GOLD if k % 2 else BLUE_HI, 1)

    def uncover(self, card, progress):
        if self.mode == "cascade":
            self._fall(card, progress)
        else:
            self._burst(card, progress)
