"""Nashville Predators: a sabre-toothed cat in a block of ice and a catfish on the ice, in gold and navy.

Long intro (goal, win): the cat sleeps frozen in the ice, its eyes light up, the ice splits corner to corner,
it bursts out roaring, and the last frame breaks into pieces that fall away from the card.
Quick intro (power play, penalty kill): a big catfish flies onto the ice, splats, bounces, holds still and
slides off to the right, uncovering the card.
Card: gold letters with a navy outline. The navy is brighter than usual so it doesn't vanish on black.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

GOLD, GOLD_HI, GOLD_LO, NAVY, WHITE = (255, 184, 28), (255, 215, 110), (120, 80, 8), (40, 90, 200), (246, 246, 250)
FUR, FUR_HI, DARK, CREAM = (222, 150, 58), (248, 190, 92), (112, 66, 30), (250, 232, 196)
NOSE, MAW, TONGUE, EYE, FROST_EYE = (150, 56, 60), (96, 0, 14), (214, 66, 80), (255, 224, 30), (150, 232, 255)
NIGHT, ICE_DEEP, ICE, ICE_HI = (4, 10, 34), (30, 66, 122), (112, 176, 230), (220, 242, 255)
RINK, BODY, BACK, BELLY, LINE = (170, 206, 238), (66, 70, 82), (38, 40, 52), (220, 208, 170), (6, 8, 16)
WHISKER = (10, 12, 22)

BLOCK = (8, 0, 55, H - 1)  # the ice block


def sabre(d, cx, cy, r, roar=0.0, eye=1.0, eye_color=EYE):
    """An original front-on sabre-toothed cat head about 2r wide. `roar` 0..1 opens the jaws, `eye` 0..1 the eyes."""
    s = r / 12

    def pts(points):
        return [(cx + x * s, cy + y * s) for x, y in points]

    def oval(x0, y0, x1, y1, fill):
        d.ellipse([cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s], fill=fill)

    for side in (-1, 1):  # ears
        d.polygon(pts([(side * 12, -4), (side * 12.5, -13), (side * 5, -10)]), fill=FUR)
        d.polygon(pts([(side * 10.5, -7), (side * 11, -10.5), (side * 7.5, -9.5)]), fill=DARK)
    for side in (-1, 1):  # cheek ruff
        d.polygon(
            pts([(side * 8, -6), (side * 15, -2), (side * 12, 0), (side * 16, 4), (side * 11, 4), (side * 12, 8),
                 (side * 6, 7)]),
            fill=FUR,
        )
    oval(-11.5, -10.5, 11.5, 8, FUR)
    for side in (-1, 1):
        d.line(pts([(side * 1.8, -10), (side * 1.2, -6)]), fill=DARK)  # brow stripes
        d.line(pts([(side * 5.5, -9.5), (side * 3.5, -7)]), fill=DARK)
        d.line(pts([(side * 14, 1), (side * 10, 1.5)]), fill=DARK)
        d.line(pts([(side * 9.5, -6), (side * 2, -3)]), fill=DARK, width=max(1, round(s * 1.4)))  # frown
    d.line(pts([(0, -10), (0, -7)]), fill=DARK)
    d.polygon(pts([(-2, -4), (2, -4), (3, 1), (-3, 1)]), fill=FUR_HI)  # bridge of the nose

    drop = 6 * roar
    oval(-6, 1, 6, 10 + drop, DARK)  # lower jaw
    oval(-5, 3, 5, 9 + drop, MAW)
    if roar > 0.3:
        oval(-3, 6 + drop * 0.6, 3, 9 + drop, TONGUE)
        for side in (-1, 1):  # lower fangs
            d.polygon(pts([(side * 3.2, 8.6 + drop), (side * 2, 8.8 + drop), (side * 2.4, 6 + drop)]), fill=WHITE)
    for side in (-1, 1):  # muzzle
        oval(min(0, side * 7), 0, max(0, side * 7), 6, CREAM)
    d.polygon(pts([(-2.6, -0.5), (2.6, -0.5), (0, 2.6)]), fill=NOSE)
    d.line(pts([(0, 2.6), (0, 4.5)]), fill=DARK)
    for side in (-1, 1):  # the sabres
        d.polygon(pts([(side * 5.6, 4.5), (side * 3, 4.5), (side * 3.6, 14 + roar), (side * 4.6, 11)]), fill=WHITE)
        d.point(pts([(side * 1.4, 6)])[0], fill=WHITE)
    for side in (-1, 1):  # eyes, slanted
        x, y = cx + side * 5.2 * s, cy - 3 * s
        h = 2.0 * s * eye
        if h < 0.6:
            d.line([(x - 2.6 * s, y - 1 * s * side * -0.3), (x + 2.6 * s, y - 1 * s * side * 0.3)], fill=DARK)
            continue
        d.polygon(
            [(x - 3 * s, y - side * h * -0.6), (x, y - h), (x + 3 * s, y - side * h * 0.6), (x, y + h * 0.8)],
            fill=eye_color,
        )
        d.line([(x, y - h * 0.7), (x, y + h * 0.5)], fill=BLACK, width=max(1, round(s * 0.7)))


def split(a, b, seed, jag):
    """The points of one jagged crack from `a` to `b`, both corners of the block."""
    rng = random.Random(seed)
    points = [a]
    for i in range(1, 12):
        t = i / 12
        off = rng.uniform(0.4, 1) * jag * (1 if i % 2 else -1)
        points.append((a[0] + (b[0] - a[0]) * t + off, a[1] + (b[1] - a[1]) * t - off * 0.3))
    return points + [b]


def cracks(d, first, second):
    """Splits running corner to corner across the block; `first` and `second` are how far each has got, 0..1."""
    x0, y0, x1, y1 = BLOCK
    splits = (((x0, y0), (x1, y1), first, 11), ((x1, y0), (x0, y1), second, 23))
    for a, b, grow, seed in splits:
        if not grow:
            continue
        points = split(a, b, seed, 2.6)
        shown = points[: 1 + round((len(points) - 1) * grow)]
        d.line([(x, y + 1) for x, y in shown], fill=NIGHT, width=1)
        d.line([(x + 1, y) for x, y in shown], fill=ICE, width=1)
        d.line(shown, fill=WHITE, width=1)
        for i in (3, 9):  # short splinters off the sides
            if i < len(shown):
                x, y = shown[i]
                d.line([(x, y), (x + (4 if seed == 11 else -4), y - 3)], fill=ICE_HI)


def rink():
    """Bright ice under the stands: the gold rail, a red line and a blue line."""
    img = kit.canvas(RINK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, 2], fill=(8, 18, 54))
    d.line([(0, 3), (W - 1, 3)], fill=GOLD)
    d.line([(7, 4), (3, H - 1)], fill=(226, 60, 60))
    d.line([(58, 4), (62, H - 1)], fill=(60, 110, 224))
    return img


def catfish(d, cx, cy, squash=1.0, flick=0):
    """A big side-on catfish facing right, about 50 px long with its whiskers, centred at (cx, cy).

    `squash` under 1 flattens it; `flick` moves the tail and whiskers.
    """

    def pts(points):
        return [(cx + x, cy + y * squash) for x, y in points]

    d.polygon(pts([(-14, -1), (-25, -10 - flick), (-21, -1), (-25, 9 - flick), (-14, 3)]), fill=BACK, outline=LINE)
    d.polygon(pts([(-3, -6), (0, -13), (3, -7)]), fill=BACK, outline=LINE)  # the tall back fin
    d.polygon(pts([(-12, -3), (-9, -6), (-7, -3)]), fill=BACK, outline=LINE)  # the little one by the tail
    body = [(-16, -1), (-8, -4), (0, -7), (10, -8), (18, -7), (23, -3), (24, 2), (22, 6), (16, 9), (6, 9), (-4, 6),
            (-16, 2)]
    d.polygon(pts(body), fill=BODY, outline=LINE)
    d.line(pts([(-10, -2), (0, -5), (10, -6), (17, -5)]), fill=(104, 112, 132))  # wet shine
    d.polygon(pts([(-9, 2), (0, 2), (10, 4), (23, 3), (21, 6), (16, 8), (6, 8), (-3, 5)]), fill=BELLY)
    d.line(pts([(24, 1), (18, 3), (12, 2)]), fill=LINE, width=2)  # the wide mouth
    d.arc([cx + 5, cy - 6 * squash, cx + 13, cy + 6 * squash], 300, 60, fill=LINE)  # gill
    d.polygon(pts([(6, 3), (-2, 11), (9, 8)]), fill=BACK, outline=LINE)  # side fin
    d.ellipse([cx + 15, cy - 6 * squash, cx + 19, cy - 2 * squash], fill=WHITE)
    d.rectangle([cx + 17, cy - 5 * squash, cx + 18, cy - 3 * squash], fill=BLACK)
    for points in (
        [(21, -5), (24, -10), (28, -12 + flick), (31, -11 + flick), (32, -8 + flick)],  # long whiskers, curled
        [(24, -1), (28, -3), (31, -2 - flick), (31, 1 - flick), (29, 1 - flick)],
        [(21, 6), (26, 9), (29, 12 - flick), (32, 11 - flick), (32, 8 - flick)],
        [(16, 9), (18, 12), (16, 14 + flick), (13, 13 + flick)],
    ):
        d.line(pts(points), fill=WHISKER, width=1)


class Predators(Team):
    name = "predators"
    colors = Colors(primary=GOLD, secondary=GOLD_HI, outline=NAVY, highlight=WHITE)

    def two_line_colors(self, flash):
        """Gold letters on a navy drop shadow, swapping to navy letters while they flash.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(False) gives gold on navy.
        """
        return (NAVY, GOLD_LO) if flash else (GOLD, NAVY)

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k in range(8):
            d.point(((k * 17 + 2) % W, (k * 9 + tick // 2) % H), fill=(20, 60, 140))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            d.point((x, H - 1), fill=(60, 130, 220) if (x + tick) % 8 < 4 else (8, 18, 54))

    # --- long intro: the sabretooth in the ice -----------------------------------------------------------------

    def _frozen(self, tick, eye=0.0, lit=False, first=0.0, second=0.0, jolt=0):
        """The cat inside the block of ice, with `first` and `second` of the two cracks."""
        x0, y0, x1, y1 = BLOCK
        inside = kit.canvas(ICE_DEEP)
        sabre(ImageDraw.Draw(inside), 32, 15, 12, eye=eye, eye_color=FROST_EYE)
        inside = Image.blend(inside, kit.canvas((60, 122, 196)), 0.2 if lit else 0.4)  # seen through the ice
        if eye:
            d = ImageDraw.Draw(inside)
            for side in (-1, 1):  # the eyes shine through, slanted
                x, out = 32 + side * 5, 32 + side * 7
                color = EYE if lit else FROST_EYE
                d.line([(x - side * 2, 13), (out, 11)], fill=color)
                if eye > 0.5:
                    d.line([(x - side, 12), (x + side, 12)], fill=color)
                    d.line([(x, 11), (x, 13)], fill=BLACK)
                    d.point((x - side, 12), fill=WHITE)
        img = kit.canvas(NIGHT)
        img.paste(inside.crop((x0, y0, x1 + 1, y1 + 1)), (x0 + jolt, y0))
        d = ImageDraw.Draw(img)
        d.rectangle([x0 + jolt, y0, x1 + jolt, y1], outline=ICE)
        d.line([(x0 + 3, 2), (x0 + 13, 2)], fill=ICE_HI)
        d.line([(x0 + 2, 3), (x0 + 2, 12)], fill=ICE_HI)
        d.line([(x1 - 9, y1 - 2), (x1 - 3, y1 - 2)], fill=ICE_HI)
        d.line([(x1 - 2, y1 - 8), (x1 - 2, y1 - 3)], fill=ICE_HI)
        cracks(d, first, second)
        for k in range(4):  # frost glints around the block
            d.point(((k * 3) % 7 + (k % 2) * 56, (k * 11 + tick) % H), fill=ICE_HI)
        return img

    def _burst(self, step):
        """The cat out and roaring at the screen, with the ice flying apart."""
        radius, cy, roar = ((13, 15, 0.4), (15, 15, 0.8), (17, 15, 1.0), (18, 15, 1.0), (17, 15, 0.8))[step]
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        rng = random.Random(31)
        for k in range(30):  # pieces of the block, thrown outwards
            a, speed = rng.uniform(0, math.tau), rng.uniform(5, 9)
            far = 8 + speed * (step + 1)
            x, y = 32 + math.cos(a) * far, 16 + math.sin(a) * far * 0.6
            size = rng.uniform(1.5, 3.5)
            d.polygon(
                [(x, y - size), (x + size, y + size * 0.4), (x - size * 0.6, y + size)], fill=ICE_HI if k % 2 else ICE
            )
        sabre(d, 32, cy, radius, roar=roar)
        return Image.blend(img, kit.canvas(WHITE), 0.6) if step == 0 else img

    def intro(self):
        self.mode = "ice"
        frames = [self._frozen(i) for i in range(5)]  # asleep
        frames += [self._frozen(5 + i, eye=eye, lit=True) for i, eye in enumerate((0.4, 1.0, 1.0, 0.0, 1.0, 1.0))]
        for i, (first, second) in enumerate(((0.5, 0), (1, 0), (1, 0.5), (1, 1))):  # one diagonal, then the other
            frames.append(self._frozen(11 + i, eye=1.0, lit=True, first=first, second=second, jolt=(i % 2) * 2 - 1))
        frames += [self._burst(i) for i in range(5)]
        self.src = frames[-1]  # the pieces that fall away
        return frames

    def _shards(self, card, progress):
        """The last frame breaks into tiles that turn and fall off the card, the middle ones first."""
        rng = random.Random(8)
        size = 8
        for i in range(W // size):
            for j in range(H // size):
                x, y = i * size, j * size
                delay = math.hypot(x + 4 - 32, y + 4 - 16) / 80 + rng.random() * 0.1
                turn = rng.uniform(-70, 70)
                u = max(0.0, (progress - delay) / max(0.05, 1 - delay))
                tile = self.src.crop((x, y, x + size, y + size)).convert("RGBA")
                if u <= 0:
                    card.paste(tile, (x, y))
                elif u < 0.95:
                    tile = tile.rotate(turn * u, resample=Image.NEAREST, expand=True)
                    dx, dy = (x + 4 - 32) * u * 1.2, (y + 4 - 16) * u + 24 * u * u
                    card.paste(tile, (round(x + dx), round(y + dy)), tile)

    # --- quick intro: the catfish ------------------------------------------------------------------------------

    def quick_intro(self):
        self.mode = "fish"
        frames = []
        for i, (x, y) in enumerate(((-18, 2), (2, 9), (20, 15))):  # it flies in
            img = rink()
            d = ImageDraw.Draw(img)
            for k in range(3):  # speed lines
                d.line([(x - 42 + k * 3, y - 6 + k * 6), (x - 28, y - 6 + k * 6)], fill=WHITE)
            catfish(d, x, y, flick=i % 2 * 2)
            frames.append(img)
        for i, (y, squash) in enumerate(((22, 0.65), (14, 1.1), (19, 0.85), (18, 1.0))):  # SPLAT and bounce
            img = rink()
            d = ImageDraw.Draw(img)
            if i == 0:
                for a in range(180, 361, 30):
                    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
                    d.line([(30 + 26 * ux, 26 + 15 * uy), (30 + 34 * ux, 26 + 22 * uy)], fill=WHITE, width=2)
                d.ellipse([4, 24, 58, 31], fill=WHITE)
            catfish(d, 29, y, squash, flick=(-1) ** i * 2)
            frames.append(img)
        for flick in (0, 0, 0, 1, 1):  # it holds still so it can be read
            img = rink()
            catfish(ImageDraw.Draw(img), 29, 17, flick=flick)
            frames.append(img)
        return frames

    def _slide(self, card, progress):
        """The catfish slides off to the right, and the ice goes with it."""
        x = 29 + 74 * progress**1.3
        left = max(0, round(x - 29 - 8 * progress))
        if left < W:
            card.paste(rink().crop((left, 0, W, H)), (left, 0))
        d = ImageDraw.Draw(card)
        for k in range(8):  # the wet streak behind it
            d.line([(x - 34 - k * 3, 23 + (k * 5) % 7), (x - 31 - k * 3, 23 + (k * 5) % 7)], fill=ICE)
        catfish(d, x, 17, flick=2 if int(progress * 8) % 2 else -1)

    # --- reveal ------------------------------------------------------------------------------------------------

    def uncover(self, card, progress):
        if self.mode == "fish":
            self._slide(card, progress)
        else:
            self._shards(card, progress)
