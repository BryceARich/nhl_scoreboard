"""Edmonton Oilers: an oil gusher and an oil splash, in orange and blue.

Long intro (goal, win): a pumpjack on the prairie at sunset pumps faster and faster, the ground shakes, the
well under the derrick blows, oil geysers up and floods the panel, then drains away downwards.
Quick intro (power play, penalty kill): a glob of oil flies at the screen, splats across it and runs off.
Card: orange letters with a blue outline, embers rising behind, a blue and orange wave along the bottom.
Black oil would vanish on a black panel, so it only ever shows against a warm sky and has a blue sheen.
"""

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kit
from kit import H, W
from teams.base import Colors, Team

ORANGE, ORANGE_HI, ORANGE_LO = (255, 100, 16), (255, 168, 60), (130, 42, 0)
BLUE, BLUE_HI, BLUE_LO, WHITE = (32, 92, 224), (110, 164, 255), (16, 44, 116), (246, 246, 250)
OIL, SHEEN, GLOSS, STEEL = (8, 8, 20), (58, 84, 164), (150, 184, 255), (170, 176, 196)
GROUND, SUN = (48, 22, 12), (255, 204, 80)
# Sky colors at these rows: dusk purple, red, orange, then gold at the horizon.
SKY = ((0, (62, 30, 92)), (9, (150, 46, 72)), (18, (232, 92, 28)), (26, (255, 156, 40)))

HORIZON = 26
WELL = 48  # the derrick and the well


def gradient(stops):
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(H):
        (y0, c0), (y1, c1) = next(((a, b) for a, b in zip(stops, stops[1:]) if y <= b[0]), stops[-2:])
        t = min(1, (y - y0) / (y1 - y0))
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(c0, c1)))
    return img


def prairie(shake=0):
    """The sunset, the low sun, the ground and a fence, jolted `shake` pixels sideways."""
    img = gradient(SKY)
    d = ImageDraw.Draw(img)
    d.ellipse([27 + shake, 18, 41 + shake, 32], fill=SUN)
    d.rectangle([0, HORIZON, W - 1, H - 1], fill=GROUND)
    d.line([(0, HORIZON), (W - 1, HORIZON)], fill=(120, 54, 16))
    for x in range(3, W, 8):
        d.line([(x + shake, 30), (x + shake, 27)], fill=(96, 46, 20))
    d.line([(0, 28), (W - 1, 28)], fill=(78, 36, 16))
    return img


def derrick(d, x, lift=0):
    """A braced steel tower over the well. `lift` throws its crown block into the air."""
    top = 3

    def half(y):
        return 1.5 + (y - top) * 6.5 / (HORIZON - top)

    for side in (-1, 1):
        d.line([(x + side * half(HORIZON), HORIZON), (x + side * half(top), top)], fill=OIL)
    levels = (HORIZON - 3, HORIZON - 10, HORIZON - 16, top + 3)
    for low, high in zip(levels, levels[1:]):
        d.line([(x - half(low), low), (x + half(high), high)], fill=OIL)
        d.line([(x + half(low), low), (x - half(high), high)], fill=OIL)
        d.line([(x - half(low), low), (x + half(low), low)], fill=OIL)
    d.rectangle([x - 2, top - 2 - lift, x + 2, top - lift], fill=OIL)


def pumpjack(d, x, turn, shake=0):
    """A pumpjack with its post at x. `turn` is the crank's angle, which nods the walking beam."""
    x += shake
    py = 13
    tilt = math.sin(turn) * 0.34
    ex, ey = math.cos(tilt), math.sin(tilt)
    head = (x + 12 * ex, py + 12 * ey)
    tail = (x - 10 * ex, py - 10 * ey)
    crank = (x - 10, 21)
    pin = (crank[0] + 3 * math.cos(turn), crank[1] + 3 * math.sin(turn))

    d.rectangle([x - 15, HORIZON - 1, x + 7, HORIZON], fill=OIL)  # skid
    d.rectangle([x - 16, 21, x - 13, HORIZON], fill=OIL)  # motor
    d.line([(x - 5, HORIZON), (x, py), (x + 5, HORIZON)], fill=OIL, width=2)  # post
    d.line([(x - 3, 20), (x + 3, 20)], fill=OIL)
    d.line([tail, head], fill=OIL, width=3)  # walking beam
    d.line([tail, pin], fill=OIL)  # pitman arm
    d.ellipse([crank[0] - 3, crank[1] - 3, crank[0] + 3, crank[1] + 3], fill=OIL)
    d.line([crank, pin], fill=STEEL)
    d.ellipse([pin[0] - 1.5, pin[1] - 1.5, pin[0] + 1.5, pin[1] + 1.5], fill=OIL)
    d.point((x, py), fill=STEEL)
    # The horse head: a curved face on the end of the beam, with the rod hanging to the well.
    hx, hy = head
    d.polygon(
        [(hx - 1, hy - 3), (hx + 2, hy - 2), (hx + 3, hy + 1), (hx + 3, hy + 5), (hx + 1, hy + 6), (hx, hy + 1)],
        fill=OIL,
    )
    d.line([(x + 15, hy + 6), (x + 15, HORIZON)], fill=STEEL)
    d.rectangle([x + 14, HORIZON - 2, x + 16, HORIZON], fill=OIL)  # wellhead


def blank_mask():
    return Image.new("L", (W, H), 0)


def paint_oil(img, mask, tick=0, gleams=True):
    """Oil wherever `mask` is set: glossy black, rimmed in blue, with gleams that slide down it."""
    layer = kit.canvas(OIL)
    d = ImageDraw.Draw(layer)
    if gleams:
        rng = random.Random(3)
        for k in range(17):
            x, y, r = rng.randrange(W), (rng.randrange(H + 8) + tick) % (H + 8) - 4, rng.randrange(3, 7)
            d.arc([x - r, y - r, x + r, y + r], 195, 255, fill=SHEEN)
            if k % 3 == 0:
                d.point((round(x - r * 0.7), round(y - r * 0.7)), fill=GLOSS)
    img.paste(layer, (0, 0), mask)
    # The sheen catches the edges that face up and left. Specks too small to have a middle stay black.
    lit = blank_mask()
    for offset in ((1, 0), (0, 1)):
        beside = mask.copy()
        beside.paste(mask.crop((0, 0, W - offset[0], H - offset[1])), offset)
        lit = ImageChops.lighter(lit, ImageChops.subtract(mask, beside))
    middle = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
    img.paste(SHEEN, (0, 0), ImageChops.multiply(lit, middle))


def droplet(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=255)


def gusher(img, height, tick):
    """The column from the well, its boiling crown and the spray falling off it."""
    mask = blank_mask()
    d = ImageDraw.Draw(mask)
    rng = random.Random(20 + tick)
    top = HORIZON - height
    half = 2 + min(tick, 4)
    left = [(WELL - half * (0.55 if k else 1) - rng.random() * 1.5, HORIZON - height * k / 5) for k in range(6)]
    right = [(WELL + half * (0.55 if k else 1) + rng.random() * 1.5, HORIZON - height * k / 5) for k in range(6)]
    d.polygon(left + right[::-1], fill=255)
    for k in range(3 + tick):  # the crown
        droplet(d, WELL + (rng.random() - 0.5) * (6 + tick * 3), top + rng.random() * 3, 2 + rng.random() * 2)
    for _ in range(6 + tick * 4):  # falling spray
        t = rng.random()
        side = rng.choice((-1, 1))
        x = WELL + side * (3 + t * (6 + tick * 3))
        droplet(d, x, max(1, top) + t * t * 22 - 2 + rng.random() * 4, 0.5 + rng.random() * (1.8 - t))
    paint_oil(img, mask, tick * 2, gleams=False)
    d = ImageDraw.Draw(img)
    for y in range(max(1, int(top) + 3), HORIZON, 2):  # light running up the column
        d.point((WELL - 2 + (y + tick * 3) % 4, y), fill=SHEEN)


def flood_mask(fall, rise):
    """Oil pouring down from the top to `fall`, with drips below it, and a pool `rise` rows deep."""
    mask = blank_mask()
    d = ImageDraw.Draw(mask)
    rng = random.Random(7)
    d.rectangle([0, 0, W - 1, fall], fill=255)
    for x in range(-1, W, 5):
        length, width = rng.randrange(2, 12), rng.randrange(2, 5)
        d.rectangle([x, fall - 1, x + width, fall + length], fill=255)
        d.ellipse([x - 0.5, fall + length - 1, x + width + 0.5, fall + length + 3], fill=255)
    if rise:
        surface = [(x, H - rise + round(2 * math.sin(x * 0.3 + rise))) for x in range(W)]
        d.polygon([(0, H)] + surface + [(W - 1, H)], fill=255)
    return mask


def sheet_mask(edge, seed, ragged):
    """What is left of a cover that has slid down until its top is around row `edge`."""
    mask = blank_mask()
    d = ImageDraw.Draw(mask)
    rng = random.Random(seed)
    for x in range(0, W, 4):
        y = edge - rng.randrange(0, ragged)
        if y < H:
            d.rectangle([x, max(0, y), x + 3, H], fill=255)
            d.ellipse([x, y - 2, x + 3, y + 2], fill=255)
    return mask


def splat_mask(r, run):
    """A splat `r` pixels across the middle, with drips that have run `run` pixels."""
    mask = blank_mask()
    d = ImageDraw.Draw(mask)
    rng = random.Random(4)
    d.ellipse([32 - r, 16 - r * 0.72, 32 + r, 16 + r * 0.72], fill=255)
    for k in range(15):
        a = k * math.tau / 15 + rng.random() * 0.3
        far = r * (1.2 + rng.random() * 0.7)
        x, y = 32 + far * math.cos(a), 16 + far * 0.65 * math.sin(a)
        size = max(1.0, r * 0.13 * (0.5 + rng.random()))
        d.line([(32, 16), (x, y)], fill=255, width=max(1, round(size)))
        droplet(d, x, y, size)
    if run:
        for x in range(8, 58, 7):
            length = 16 * min(1, r / 20) + run * (0.4 + rng.random())
            d.rectangle([x, 16, x + 2, 16 + length], fill=255)
            d.ellipse([x - 1, 15 + length, x + 3, 19 + length], fill=255)
    return mask


class Oilers(Team):
    name = "oilers"
    colors = Colors(primary=ORANGE, secondary=ORANGE_HI, outline=BLUE, highlight=WHITE)

    def two_line_colors(self, flash):
        """Orange and light blue letters in turn, over dark orange.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(True) gives light blue on dark orange.
        """
        return (BLUE_HI if flash else ORANGE), ORANGE_LO

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(5)
        for k in range(16):  # embers
            x, y0 = rng.randrange(W), rng.randrange(H)
            y = (y0 - tick * (2 + k % 3) // 2) % H
            x = (x + round(math.sin((tick + k * 3) * 0.3))) % W
            d.point((x, y), fill=BLUE_LO if k % 3 == 0 else ORANGE_LO if k % 3 == 1 else (190, 74, 8))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            y = H - 2 + round(math.sin((x + tick * 2) * 0.35))
            color = BLUE if (x + tick) % 20 < 13 else ORANGE
            d.line([(x, y), (x, H - 1)], fill=BLUE_LO if color == BLUE else ORANGE_LO)
            d.point((x, y), fill=color)

    # --- long intro: oil gusher --------------------------------------------------------------------------------

    def intro(self):
        self.mode = "gusher"
        frames = []

        def scene(turn, shake=0, lift=0):
            img = prairie(shake)
            d = ImageDraw.Draw(img)
            derrick(d, WELL + shake, lift)
            pumpjack(d, 19, turn, shake)
            return img, d

        turn = math.pi  # the beam starts level
        for i in range(16):  # it pumps, faster and faster
            frames.append(scene(turn)[0])
            turn += 0.35 + i * 0.07
        for i in range(5):  # the ground shakes and oil spits from the well
            img, d = scene(turn + i * 1.5, shake=(1, -1, 1, -1, 1)[i])
            rng = random.Random(40 + i)
            d.ellipse([WELL - 3 - i, HORIZON - 2, WELL + 3 + i, HORIZON + 1], fill=OIL)  # it wells up
            d.line([(WELL - 2 - i, HORIZON - 1), (WELL - 1, HORIZON - 1)], fill=SHEEN)
            for _ in range(3 + i * 2):
                x, y = WELL + rng.randrange(-5 - i, 5 + i), HORIZON - 3 - rng.randrange(0, 3 + i * 3)
                d.rectangle([x, y, x + 1, y + 1], fill=OIL)
            frames.append(img)
        for i, height in enumerate((8, 16, 23, 25, 25, 25, 25)):  # she blows
            img = scene(turn, shake=(1, -1)[i % 2] if i < 4 else 0, lift=0 if i < 2 else (i - 1) * 2)[0]
            gusher(img, height, i)
            frames.append(img)
        top = frames[-1]
        for i, (fall, rise) in enumerate(((0, 2), (4, 6), (9, 10), (15, 15), (22, 20), (34, 34))):  # the flood
            img = top.copy()
            paint_oil(img, flood_mask(fall, rise), i * 2)
            frames.append(img)
        return frames

    def _drain(self, card, progress):
        """The flood sinks away, gleams and all, with blobs left dripping behind it."""
        paint_oil(card, sheet_mask(2 + round(progress * (H + 10)), 11, 12), 12 + round(progress * 18))

    # --- quick intro: oil splash -------------------------------------------------------------------------------

    def quick_intro(self):
        self.mode = "splash"
        sky = gradient(((0, (226, 104, 22)), (H - 1, (140, 40, 30))))
        frames = []
        for i, (x, y, r) in enumerate(((8, 26, 2), (15, 21, 3), (22, 17, 6), (29, 16, 10))):  # a glob flies at us
            mask = blank_mask()
            d = ImageDraw.Draw(mask)
            droplet(d, x, y, r)
            for k in range(1, 4):  # what trails behind it
                droplet(d, x - k * (r * 0.7 + 2), y + k * (r * 0.3 + 1) + (k % 2) * 2, max(0.7, r * 0.45 - k * 0.6))
            img = sky.copy()
            paint_oil(img, mask, gleams=False)
            ImageDraw.Draw(img).arc([x - r + 2, y - r + 2, x + r - 2, y + r - 2], 190, 260, fill=GLOSS)
            frames.append(img)
        for i, (r, run) in enumerate(((19, 0), (23, 1), (24, 4), (27, 7), (33, 10), (48, 14))):  # SPLAT, and it runs
            img = sky.copy()
            paint_oil(img, splat_mask(r, run), i)
            frames.append(img)
        return frames

    def _run_off(self, card, progress):
        paint_oil(card, sheet_mask(3 + round(progress * (H + 7)), 9, 10), 6 + round(progress * 18))

    # --- reveal ------------------------------------------------------------------------------------------------

    def uncover_frames(self, event):
        """Frames for the oil to clear: a little longer than usual for the quick splash.

        Params: event - the events.Event being drawn. Returns an int. Raises nothing.
        Example: uncover_frames(events.EVENTS["power_play"]) is 6.
        """
        return 6 if event.quick else event.uncover

    def uncover(self, card, progress):
        if self.mode == "splash":
            self._run_off(card, progress)
        else:
            self._drain(card, progress)
