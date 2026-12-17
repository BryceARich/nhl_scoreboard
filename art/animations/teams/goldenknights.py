"""Vegas Golden Knights: a knight's charge past a neon LAS VEGAS sign, and a visor slamming shut.

Long intro (goal, win): a desert night; an armored knight gallops past the sign, turns to face us, and drives the lance
point into the screen, which cracks and falls away onto the card.
Quick intro (power play, penalty kill): two gold helmet plates slam shut, the eye slit glows red, and they part.
Card: gold letters with a red outline, gold specks behind and chasing gold and red dots along the bottom.
The knight, horse, sign (a simplified take on the public landmark) and lettering are original drawings.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

GOLD, GOLD_HI, GOLD_LO = (232, 184, 66), (255, 232, 150), (140, 100, 34)
PLATE, PLATE_LO = (168, 128, 44), (92, 66, 22)
RED, RED_HI, RED_LO = (210, 24, 50), (255, 70, 56), (110, 10, 28)
STEEL, STEEL_HI, STEEL_LO = (150, 160, 178), (222, 230, 244), (80, 88, 108)
HORSE, HORSE_LO, MANE, WHITE = (176, 100, 52), (116, 62, 34), (60, 30, 22), (246, 246, 250)
EDGE = (10, 4, 14)  # the dark line that lifts the rider off the sign

FONT = {"L": ("100", "100", "100", "100", "111"), "V": ("101", "101", "101", "101", "010"),
        "E": ("111", "100", "110", "100", "111"), "G": ("111", "100", "101", "101", "111"),
        "A": ("010", "101", "111", "101", "101"), "S": ("111", "100", "111", "001", "111")}

# Two beats of a gallop: (hip x, hip y, knee x, knee y, hoof x, hoof y), from the horse's middle and the ground.
GAIT = (
    ((8, -8, 13, -6, 15, -3), (6, -8, 9, -5, 12, -1), (-9, -8, -14, -5, -17, -2), (-7, -8, -10, -4, -13, 0)),  # stretched
    ((8, -8, 11, -4, 10, 0), (6, -8, 10, -6, 8, -3), (-9, -8, -10, -4, -14, -2), (-7, -8, -5, -4, -8, 0)),  # landing
    ((8, -8, 8, -4, 4, -3), (6, -8, 6, -4, 7, 0), (-9, -8, -5, -5, -5, -1), (-7, -8, -3, -5, -2, -3)),  # gathered
    ((8, -8, 13, -8, 11, -4), (6, -8, 9, -4, 5, -2), (-9, -8, -8, -4, -11, 0), (-7, -8, -5, -4, -2, -2)),  # push off
)

IMPACT = (26, 14)
ALONG = (-0.76, 0.65)  # from the lance's tip back down the shaft


def sky(d, tick):
    for y in range(24):
        t = y / 23
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip((6, 4, 30), (88, 26, 66))))
    rng = random.Random(4)
    for k in range(14):
        x, y = rng.randrange(W), rng.randrange(12)
        d.point((x, y), fill=WHITE if (k + tick) % 6 else (130, 120, 160))


def cactus(d, x, y):
    green = (20, 64, 46)
    d.line([(x, y), (x, y - 9)], fill=green, width=2)
    d.line([(x - 3, y - 7), (x - 3, y - 4), (x, y - 4)], fill=green)
    d.line([(x + 4, y - 9), (x + 4, y - 6), (x + 1, y - 6)], fill=green)


def desert(tick):
    """Night sky, far mesas, sand and the neon sign."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    sky(d, tick)
    d.polygon([(0, 24), (0, 19), (5, 18), (8, 21), (12, 16), (19, 16), (23, 24)], fill=(46, 16, 46))
    d.polygon([(19, 24), (24, 21), (29, 21), (34, 24)], fill=(46, 16, 46))
    d.rectangle([0, 24, W - 1, H - 1], fill=(74, 46, 34))
    d.line([(0, 24), (W - 1, 24)], fill=(128, 82, 52))
    cactus(d, 6, 26)
    sign(d, tick)
    return img, d


def sign(d, tick):
    """The diamond-shaped neon sign on two poles, its bulbs chasing and a star on top."""
    for x in (42, 54):
        d.line([(x, 19), (x, 26)], fill=(150, 150, 170))
    shape = [(32, 13), (40, 6), (56, 6), (63, 13), (56, 20), (40, 20)]
    d.polygon(shape, fill=(236, 240, 252))
    d.line(shape + [shape[0]], fill=RED)
    bulbs = ((34, 11), (37, 9), (40, 6), (44, 6), (48, 6), (52, 6), (56, 6), (59, 9), (62, 12),
             (61, 15), (58, 18), (54, 20), (50, 20), (46, 20), (42, 20), (38, 18), (35, 15), (32, 13))
    for i, (x, y) in enumerate(bulbs):
        d.point((x, y), fill=GOLD_HI if (i + tick) % 3 else (255, 110, 20))
    for word, x, y in (("LAS", 43, 8), ("VEGAS", 39, 14)):
        for ch in word:
            for r, row in enumerate(FONT[ch]):
                for c, bit in enumerate(row):
                    if bit == "1":
                        d.point((x + c, y + r), fill=(200, 10, 40) if word == "VEGAS" else (20, 24, 110))
            x += 4
    for k in range(8):
        a = math.radians(k * 45)
        reach = 3 if k % 2 == 0 else 2
        d.line([(48, 3), (48 + reach * math.cos(a), 3 + reach * math.sin(a))], fill=RED_HI if (k + tick) % 2 else GOLD_HI)
    d.point((48, 3), fill=WHITE)


def rider(d, x, y, step):
    """An armored knight on a galloping horse, side profile facing right, hooves on y, middle at x."""
    legs = GAIT[step % 4]
    y += (-2, 0, 0, -1)[step % 4]  # the horse rises out of each stride
    for n, (hx, hy, kx, ky, fx, fy) in enumerate(legs):
        shade = HORSE_LO if n % 2 else HORSE
        d.line([(x + hx, y + hy), (x + kx, y + ky), (x + fx, y + fy)], fill=shade)
        d.point((x + fx, y + fy), fill=GOLD_LO)
    flick = (0, 1, 2, 1)[step % 4]
    d.line([(x - 11, y - 12), (x - 15, y - 13), (x - 18, y - 10 + flick)], fill=MANE, width=2)  # tail
    d.ellipse([x - 12, y - 14, x - 3, y - 6], fill=HORSE)  # haunch
    d.ellipse([x + 2, y - 14, x + 11, y - 6], fill=HORSE)  # chest
    d.rectangle([x - 8, y - 13, x + 6, y - 7], fill=HORSE)
    d.polygon([(x + 4, y - 12), (x + 10, y - 20), (x + 14, y - 18), (x + 11, y - 10)], fill=HORSE)  # neck
    d.polygon([(x + 10, y - 21), (x + 14, y - 20), (x + 19, y - 14), (x + 17, y - 13), (x + 12, y - 16)], fill=HORSE)  # head
    d.point((x + 11, y - 22), fill=HORSE)  # ear
    d.line([(x + 14, y - 19), (x + 18, y - 14)], fill=STEEL_LO)  # chanfron
    d.point((x + 13, y - 18), fill=BLACK)
    d.line([(x + 4, y - 14), (x + 10, y - 21)], fill=MANE, width=2)
    d.polygon([(x - 7, y - 13), (x + 3, y - 13), (x + 4, y - 7), (x - 8, y - 6 - flick % 2)], fill=RED)  # caparison
    d.line([(x - 8, y - 6 - flick % 2), (x + 4, y - 7)], fill=GOLD)
    d.rectangle([x - 4, y - 21, x + 1, y - 14], fill=STEEL)  # body armor
    d.line([(x - 4, y - 21), (x - 4, y - 14)], fill=STEEL_LO)
    d.line([(x - 1, y - 14), (x + 3, y - 12), (x + 3, y - 8)], fill=STEEL_HI)  # leg
    d.rectangle([x - 3, y - 27, x + 2, y - 22], fill=GOLD)  # helmet
    d.line([(x - 2, y - 27), (x + 1, y - 27)], fill=GOLD_HI)
    d.line([(x, y - 25), (x + 2, y - 25)], fill=BLACK)
    d.line([(x - 2, y - 28), (x - 5, y - 29), (x - 8, y - 27 + flick)], fill=RED_HI, width=2)  # plume
    d.line([(x - 6, y - 17), (x + 21, y - 19)], fill=GOLD_HI)  # lance
    d.polygon([(x + 21, y - 21), (x + 25, y - 19), (x + 21, y - 17)], fill=STEEL_HI)
    d.line([(x + 3, y - 20), (x + 3, y - 16)], fill=GOLD)  # vamplate
    d.line([(x - 2, y - 19), (x + 2, y - 18)], fill=STEEL_HI, width=2)  # arm


def outlined(img, draw):
    """Paint what `draw(d)` draws over img, with a dark one-pixel edge around it."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw(ImageDraw.Draw(layer))
    img.paste(EDGE, (0, 0), layer.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    img.paste(layer, (0, 0), layer)


def dust(d, x, y, tick):
    for k in range(5):
        px = x - 16 - k * 5 - (tick % 2)
        r = 1 + (k + tick) % 2 + (k < 2)
        d.ellipse([px - r, y - r - k % 3, px + r, y + r - k % 3], fill=(170 - k * 18, 120 - k * 14, 80 - k * 8))


def helmet(d, cx, cy, r, glow=1.0):
    """A front-view great helm, half-width r: gold dome, a slit with red eyes, a red plume."""
    s = r / 12

    def p(dx, dy):
        return (cx + dx * s, cy + dy * s)

    d.polygon([p(-2, -11), p(-8, -18), p(-1, -16), p(1, -21), p(4, -16), p(10, -18), p(3, -11)], fill=RED)
    d.ellipse([*p(-11, -13), *p(11, 5)], fill=GOLD)
    d.polygon([p(-11, -4), p(11, -4), p(9, 11), p(0, 15), p(-9, 11)], fill=GOLD)
    d.polygon([p(2, -4), p(11, -4), p(9, 11), p(0, 15)], fill=(196, 148, 50))  # the shaded side
    d.line([p(-8, -8), p(-5, -11), p(-1, -12)], fill=GOLD_HI, width=max(1, round(s)))
    d.rectangle([*p(-10, -3), *p(10, 1)], fill=BLACK)
    eye = tuple(round(v * glow) for v in (255, 80, 50))
    for side in (-1, 1):
        d.ellipse([cx + side * 4.5 * s - 2 * s, cy - 2.4 * s, cx + side * 4.5 * s + 2 * s, cy + 0.4 * s], fill=eye)
    d.line([p(0, -12), p(0, 14)], fill=GOLD_HI, width=max(1, round(1.4 * s)))
    for k in (-6, -3, 3, 6):
        d.line([p(k, 4), p(k, 8)], fill=GOLD_LO, width=max(1, round(s * 0.8)))


def charger(d, cx, cy, s, tick):
    """The knight and horse turned to face us, at scale s (1 is a helmet half-width of 12)."""

    def p(dx, dy):
        return (cx + dx * s, cy + dy * s)

    lift = tick % 2 * 2
    for side in (-1, 1):  # forelegs
        d.line([p(side * 7, 30), p(side * 10, 38 - lift * side), p(side * 7, 46)], fill=HORSE_LO, width=max(1, round(3 * s)))
    d.polygon([p(-22, 14), p(-12, 8), p(12, 8), p(22, 14), p(16, 24), p(-16, 24)], fill=STEEL)  # shoulders
    d.line([p(-22, 14), p(-12, 8), p(12, 8), p(22, 14)], fill=STEEL_HI)
    d.ellipse([*p(-12, 18), *p(12, 36)], fill=HORSE)  # horse's chest
    d.polygon([p(-12, 19), p(12, 19), p(9, 30), p(-9, 30)], fill=RED)
    d.line([p(-9, 30), p(9, 30)], fill=GOLD)
    for side in (-1, 1):  # ears
        d.polygon([p(side * 7, 19), p(side * 11, 12), p(side * 2, 16)], fill=HORSE, outline=EDGE)
    d.polygon([p(-8, 17), p(8, 17), p(4, 34), p(-4, 34)], fill=HORSE, outline=EDGE)  # horse's head
    d.polygon([p(-2, 18), p(2, 18), p(1, 29), p(-1, 29)], fill=STEEL_HI)  # its face plate
    for side in (-1, 1):
        eye = p(side * 5, 21)
        d.rectangle([eye, (eye[0] + 1, eye[1])], fill=BLACK)
        d.point(p(side * 2, 31), fill=EDGE)
    helmet(d, cx, cy, 12 * s)


def lance(d, length):
    """The lance coming at us, its tip on the impact: a steel head `length` long, a collar and a striped shaft."""
    ix, iy = IMPACT
    ux, uy = ALONG

    def p(along, across=0.0):
        return (ix + (ux * along - uy * across) * length, iy + (uy * along + ux * across) * length)

    width = max(2, round(length * 0.2))
    for k in range(8):  # gold and red stripes, running off the panel
        d.line([p(1.0 + k * 0.22), p(1.22 + k * 0.22)], fill=GOLD if k % 2 == 0 else RED, width=width)
    tip, neck = p(0), p(1.0)
    upper, lower = [p(0.52, 0.2), p(0.74, 0.21)], [p(0.52, -0.2), p(0.74, -0.21)]
    d.polygon([tip, *upper, neck], fill=STEEL_HI)
    d.polygon([tip, *lower, neck], fill=STEEL_LO)
    d.line([tip, *upper, neck], fill=WHITE)
    d.line([tip, *lower, neck], fill=STEEL)
    d.line([tip, neck], fill=WHITE)
    d.line([p(1.04, 0.2), p(1.04, -0.2)], fill=GOLD_HI, width=max(1, width // 3))


def cracks(d, reach, seed=14):
    """Jagged cracks out from the impact, `reach` 0..1 of the way, with a ring joining them."""
    rng = random.Random(seed)
    ix, iy = IMPACT
    ring = []
    for a in range(0, 360, 36):
        x, y = float(ix), float(iy)
        for step in range(max(1, round(5 * reach))):
            ang = math.radians(a + rng.randrange(-26, 26))
            nx, ny = x + 9 * math.cos(ang), y + 6.5 * math.sin(ang)
            d.line([(x, y), (nx, ny)], fill=WHITE)
            x, y = nx, ny
            if step == 0:
                ring.append((x, y))
    d.line(ring + [ring[0]], fill=STEEL_HI)
    d.ellipse([ix - 2, iy - 2, ix + 2, iy + 2], fill=BLACK, outline=WHITE)


class GoldenKnights(Team):
    """The Golden Knights' art. intro() and quick_intro() note which cover they drew for uncover()."""

    name = "goldenknights"
    colors = Colors(primary=GOLD, secondary=GOLD_HI, outline=RED, highlight=WHITE)
    mode = "charge"
    two_lines = False

    def intro_frames(self, event):
        """The charge for goal and win, the visor for the quick events.

        Params: event - the events.Event being drawn. Returns a list of frames. Raises nothing.
        Example: intro_frames(events.EVENTS["goal"]) is the charge.
        """
        self.two_lines = len(event.lines) > 1
        return super().intro_frames(event)

    def two_line_colors(self, flash):
        """Gold letters, paler while they flash, over a red shadow.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(False) gives gold on red.
        """
        return (GOLD_HI if flash else GOLD), RED

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(21)
        for k in range(12):
            x, y = rng.randrange(W), rng.randrange(H - 2)
            d.point((x, y), fill=(160, 124, 50) if (k * 3 + tick) % 11 < 2 else (72, 54, 14))
        if self.two_lines:  # the kit draws no foreground on these, so the dots go behind the words
            self._dots(d, tick)

    def foreground(self, img, tick):
        self._dots(ImageDraw.Draw(img), tick)

    def _dots(self, d, tick):
        for x in range(1, W, 4):
            d.point((x, H - 1), fill=GOLD if (x // 4 - tick // 2) % 2 else RED_HI)

    # --- long intro: the knight's charge -----------------------------------------------------------------------
    def intro(self):
        """The gallop past the sign, the turn, the lance point and the cracked screen.

        Params: none. Returns a list of frames. Raises nothing. Example: GoldenKnights().intro().
        """
        self.mode = "charge"
        frames = []
        for i in range(10):  # he gallops across the desert
            img, d = desert(i)
            x = -16 + round(i * 5.6)
            dust(d, x, 29, i)
            outlined(img, lambda d: rider(d, x, 30, i))
            frames.append(img)
        for i, (y, scale) in enumerate(((13, 0.38), (11, 0.52), (10, 0.68))):  # turns to face us
            img, d = desert(10 + i)
            outlined(img, lambda d: charger(d, 36, y, scale, i))
            d = ImageDraw.Draw(img)
            x = 36 - 13 * scale
            d.line([(x + 2, y + 15 * scale), (x - 3 - 2 * i, y + 15 * scale + 3 + i)], fill=GOLD, width=1 + i)
            d.polygon([(x, y + 15 * scale - 2 - i), (x + 3, y + 15 * scale), (x, y + 15 * scale + 2)], fill=STEEL_HI)
            frames.append(img)
        for i, length in enumerate((10, 15, 21, 27)):  # the lance point comes at us
            img, d = desert(13 + i)
            outlined(img, lambda d: charger(d, 40, 11, 0.76 + i * 0.07, i))
            outlined(img, lambda d: lance(d, length))
            frames.append(img)
        frames += [self._crash(0), self._crash(1)]
        return frames

    def _struck(self):
        img, d = desert(17)
        outlined(img, lambda d: charger(d, 40, 11, 1.0, 3))
        outlined(img, lambda d: lance(d, 27))
        return img

    def _crash(self, stage):
        img = self._struck()
        if stage == 0:
            img = Image.blend(img, kit.canvas(WHITE), 0.7)
        cracks(ImageDraw.Draw(img), 0.5 if stage == 0 else 1.0)
        return img

    def _shards(self, card, progress):
        """The cracked picture breaks up from the impact out and drops off the panel."""
        src = self._crash(1).convert("RGBA")
        rng = random.Random(5)
        size = 8
        for i in range(W // size):
            for j in range(H // size):
                x, y = i * size, j * size
                delay = math.hypot(x + 4 - IMPACT[0], y + 4 - IMPACT[1]) / 90 + rng.random() * 0.12
                turn = rng.uniform(-70, 70)
                u = max(0.0, (progress - delay) / max(0.05, 1 - delay))
                if u >= 0.95:
                    continue
                for upper in (True, False):  # two triangles to a square, so the pieces look broken
                    corners = [(0, 0), (size - 1, 0), (0, size - 1)] if upper else [(size - 1, 0), (size - 1, size - 1), (0, size - 1)]
                    mask = Image.new("L", (size, size), 0)
                    ImageDraw.Draw(mask).polygon(corners, fill=255)
                    tile = src.crop((x, y, x + size, y + size))
                    tile.putalpha(mask)
                    if u > 0:
                        tile = tile.rotate(turn * u * (1 if upper else -0.6), resample=Image.NEAREST, expand=True)
                    dx = (x + 4 - IMPACT[0]) * u * 0.6 + (-1 if upper else 1) * 2 * u
                    dy = 34 * u * u + (0 if upper else 3 * u)
                    off = (tile.width - size) // 2
                    card.paste(tile, (round(x + dx - off), round(y + dy - off)), tile)

    # --- quick intro: the visor slam ----------------------------------------------------------------------------
    def _plates(self, gap, glow=None):
        """The two plates, `gap` rows either side of the middle, and the mask of what they cover."""
        img = kit.canvas()
        mask = Image.new("L", (W, H), 0)
        d, m = ImageDraw.Draw(img), ImageDraw.Draw(mask)
        top, bot = 16 - gap, 16 + gap
        for y0, y1 in ((top - 20, top - 1), (bot, bot + 20)):
            d.rectangle([0, y0, W - 1, y1], fill=PLATE)
            m.rectangle([0, y0, W - 1, y1], fill=255)
        d.rectangle([29, top - 20, 34, top - 1], fill=GOLD)  # the crest ridge
        d.line([(29, top - 20), (29, top - 1)], fill=GOLD_HI)
        d.line([(34, top - 20), (34, top - 1)], fill=PLATE_LO)
        d.rectangle([30, bot, 33, bot + 20], fill=GOLD)  # the nose guard
        d.line([(33, bot), (33, bot + 20)], fill=PLATE_LO)
        for y, color in ((top - 2, PLATE_LO), (top - 1, GOLD_HI), (bot, GOLD_HI), (bot + 1, PLATE_LO)):
            d.line([(0, y), (W - 1, y)], fill=color)
        for x in range(4, W, 8):  # rivets
            for y in (top - 5, bot + 3):
                d.point((x, y), fill=GOLD_HI)
                d.point((x + 1, y + 1), fill=PLATE_LO)
        for x in (10, 16, 22, 41, 47, 53):  # breathing slots
            d.line([(x, bot + 6), (x, bot + 11)], fill=BLACK, width=2)
        if glow is not None:
            d.rectangle([4, top - 1, W - 5, bot], fill=BLACK)
            m.rectangle([4, top - 1, W - 5, bot], fill=255)
            for cx in (18, 45):
                for rx, ry, level in ((11, 3, 0.35), (7, 2, 0.75), (3, 1, 1.0)):
                    color = tuple(round(v * glow * level) for v in (255, 60, 40))
                    d.ellipse([cx - rx, 16 - ry, cx + rx, 15 + ry], fill=color)
                if glow >= 1:
                    d.line([(cx - 1, 15), (cx + 1, 15)], fill=(255, 200, 170))
        return img, mask

    def quick_intro(self):
        """Two plates slam shut with a jolt, and the eye slit glows.

        Params: none. Returns a list of frames. Raises nothing. Example: GoldenKnights().quick_intro().
        """
        self.mode = "visor"
        frames = []
        for gap, glow, shake in ((12, None, 0), (8, None, 0), (3, 0, 2), (3, 0, -1), (3, 0.3, 0), (3, 0.65, 0),
                                 (3, 1.0, 0), (3, 1.0, 0)):
            img, mask = self._plates(gap, glow)
            frame = kit.canvas()
            frame.paste(img, (0, shake), mask)
            if shake == 2:  # sparks where they meet
                d = ImageDraw.Draw(frame)
                for x, y in ((1, 17), (2, 14), (3, 20), (60, 17), (62, 13), (61, 21)):
                    d.point((x, y), fill=WHITE)
            frames.append(frame)
        return frames

    def _part(self, card, progress):
        img, mask = self._plates(3 + round(18 * progress))
        card.paste(img, (0, 0), mask)

    def uncover(self, card, progress):
        """Draw what is left of the broken screen or the visor over the card.

        Params: card - the card frame, changed in place; progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 0.5) leaves half the cover.
        """
        if self.mode == "visor":
            self._part(card, progress)
        else:
            self._shards(card, progress)
