"""Minnesota Wild: a wolf howling at the moon, or the northern lights over a frozen lake, in green and wheat.

Long intro (goal, win): a wolf sits on a ridge in profile against a big moon, lifts its head and howls; the howl
rings out, the northern lights wake, then sweep down the panel and leave the card behind.
Quick intro (power play, penalty kill): green and red ribbons sweep in from the left over a frozen lake, whirl into a
spiral, and a ring opens from the middle onto the card.
Card: green letters with a wheat outline, dark pines behind, a red and green stripe along the bottom.

The wolf is an original drawing. It is drawn oversized and scaled down, so its edges stay smooth.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

GREEN, GREEN_HI, GREEN_LO = (24, 150, 86), (110, 240, 160), (8, 66, 40)
WHEAT, RED, WHITE = (238, 212, 150), (180, 32, 44), (246, 246, 250)
NIGHT, RIDGE, PINE, CARD_PINE = (4, 8, 26), (8, 10, 20), (6, 30, 22), (6, 38, 26)
FUR, FUR_HI, ICE = (16, 18, 30), (84, 92, 120), (20, 34, 66)
MOON, CRATER = (196, 194, 170), (168, 164, 148)

SS = 4  # the wolf is drawn this many times oversize
# Ribbons of northern lights: (height, color, phase, ray length, speed).
RIBBONS = ((5, GREEN_HI, 0.0, 9, 0.7), (10, GREEN, 2.1, 8, -0.5), (15, RED, 4.0, 6, 0.6))


def mix(a, b, t):
    """The color a fraction `t` of the way from `a` to `b`."""
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def sky(tick):
    """A night sky with a few stars, some twinkling."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    rng = random.Random(6)
    for k in range(28):
        d.point((rng.randrange(W), rng.randrange(20)), fill=WHITE if (k + tick) % 9 == 0 else (110, 120, 160))
    return img


def pine(d, x, base, h, color=PINE):
    """A pine `h` pixels tall standing at (x, base)."""
    for k in range(3):
        top = base - h + k * h // 4
        half = 2 + k * h // 9
        d.polygon([(x - half, top + h // 2), (x, top), (x + half, top + h // 2)], fill=color)
    d.line([(x, base - h // 3), (x, base)], fill=color)


def aurora(img, tick, strength=1.0, drop=0):
    """Curtains of northern lights, green with a red one underneath. `drop` pulls them down the panel."""
    px = img.load()
    for base_y, color, phase, length, speed in RIBBONS:
        for x in range(W):
            y = base_y + 3 * math.sin(x * 0.16 + phase + tick * speed) + 1.5 * math.sin(x * 0.37 - tick * 0.4) + drop
            ray = length * (0.6 + 0.4 * math.sin(x * 0.9 + tick * 0.8 + phase))
            for k in range(int(ray)):
                yy = round(y - k)
                if 0 <= yy < H:
                    px[x, yy] = mix(px[x, yy], color, min(1.0, (1 - k / ray) * strength))


# The wolf's outline from the nose round to the muzzle, as (resting, howling) pairs, so the two poses blend.
OUTLINE = (
    ((37, 11), (33, 2.5)),  # nose
    ((37, 13.5), (34.8, 4.5)),
    ((31.5, 14), (29, 9)),  # mouth corner
    ((34, 14), (34.5, 7.5)),  # lower jaw
    ((31, 17), (31.5, 11.5)),  # chin
    ((29.5, 18), (30, 14)),  # throat
    ((31, 20), (31, 18)),  # chest
    ((29.5, 22), (29.5, 22)),
    ((29.5, 27.5), (29.5, 27.5)),  # front leg and paw
    ((32, 28), (32, 28)),
    ((32, 30), (32, 30)),
    ((26, 30), (26, 30)),
    ((25.5, 23), (25.5, 23)),  # belly
    ((23.5, 25), (23.5, 25)),
    ((24.5, 28), (24.5, 28)),  # hind paw
    ((24.5, 30), (24.5, 30)),
    ((15, 30), (15, 30)),
    ((13.5, 26), (13.5, 26)),  # rump
    ((15, 21), (15, 21)),
    ((18.5, 17), (18, 17)),  # back
    ((22, 14), (20.5, 14)),
    ((23, 11), (21.5, 11.5)),  # nape
    ((23.5, 8), (22.5, 10)),
    ((23, 3.5), (17.5, 8.5)),  # ear, pricked at rest and laid back to howl
    ((26.5, 7.5), (23.5, 6.8)),
    ((28.5, 4.5), (23, 5)),  # the far ear
    ((29.5, 8), (25.5, 6.3)),
    ((30.5, 8.5), (27, 5.5)),  # brow
    ((32, 10), (28, 5.5)),
)
TAIL = ((18, 30.5), (11.5, 30.5), (8.5, 29), (7.5, 26.5), (9, 25.5), (11, 27), (13, 27), (15, 24.5))


def wolf(img, howl, jaw=1.0):
    """A sitting wolf in profile, facing right. `howl` 0..1 lifts its head; `jaw` 0..1 opens its howling mouth."""
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    points = [
        (rest[0] + (up[0] - rest[0]) * howl, rest[1] + (up[1] - rest[1]) * howl) for rest, up in OUTLINE
    ]
    # Shut the mouth by bringing the lower jaw up to the upper one.
    shut = howl * (1 - jaw)
    points[3] = (points[3][0] - 1.0 * shut, points[3][1] - 3.0 * shut)

    def big_points(pts):
        return [(x * SS, y * SS) for x, y in pts]

    d.polygon(big_points(TAIL), fill=FUR)
    d.polygon(big_points(points), fill=FUR)
    # Moonlight down the back, and a shadow line that sets the haunch apart.
    d.line(big_points(points[18:23]), fill=FUR_HI, width=3, joint="curve")
    d.line(big_points(TAIL[3:]), fill=FUR_HI, width=3, joint="curve")
    d.line(big_points([(20, 21.5), (23.5, 24.5), (23, 28.5)]), fill=FUR_HI, width=3, joint="curve")

    small = big.resize((W, H), Image.BOX)
    img.paste(small.convert("RGB"), (0, 0), small.getchannel("A").point(lambda v: 255 if v > 150 else v))
    eye = (31 + (27 - 31) * howl, 11 + (7.5 - 11) * howl)
    ImageDraw.Draw(img).point((round(eye[0]), round(eye[1])), fill=WHEAT)


def whirl(img, t):
    """Twist the middle of the panel into a spiral; `t` goes from 0 to 1."""
    out = img.copy()
    px, o = img.load(), out.load()
    for x in range(W):
        for y in range(H):
            dx, dy = x - 32, (y - 16) * 1.6
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) - t * t * max(0, 36 - r) * 0.16
            sx, sy = 32 + r * math.cos(a) * (1 + t * 0.3), 16 + r * math.sin(a) / 1.6 * (1 + t * 0.3)
            o[x, y] = px[max(0, min(W - 1, round(sx))), max(0, min(H - 1, round(sy)))]
    return out


def rows(top, bottom):
    """A mask of the rows from `top` to `bottom`, clipped to the panel."""
    mask = Image.new("L", (W, H), 0)
    top, bottom = max(0, top), min(H - 1, bottom)
    if top <= bottom:
        ImageDraw.Draw(mask).rectangle([0, top, W - 1, bottom], fill=255)
    return mask


class Wild(Team):
    """Art for the Minnesota Wild; see the module for what each animation shows."""

    name = "wild"
    colors = Colors(primary=GREEN, secondary=GREEN_HI, outline=WHEAT, highlight=WHITE)

    def two_line_colors(self, flash):
        """(fill, shadow) for two-line cards: green, flashing to wheat, on a dark green shadow."""
        return (WHEAT if flash else GREEN), GREEN_LO

    def background(self, img, tick):
        """Dark pines behind the words and a moving red and green stripe under them."""
        d = ImageDraw.Draw(img)
        for k, x in enumerate(range(-2, W + 4, 6)):
            pine(d, x, H - 2, 9 + (k * 5) % 6, CARD_PINE)
        for x in range(W):
            d.point((x, H - 1), fill=RED if (x - tick * 2) % 12 < 6 else GREEN)

    # --- long intro: the wolf howls ----------------------------------------------------------------

    def _ridge(self, tick, howl, lights=0.0, jaw=1.0, rings=0):
        """One frame of the ridge: sky, lights, moon, the howl's rings, pines and the wolf."""
        img = sky(tick)
        aurora(img, tick, lights * 0.85)
        d = ImageDraw.Draw(img)
        d.ellipse([5, -4, 42, 33], fill=MOON)  # behind the whole wolf, or its body disappears
        for x, y, r in ((12, 9, 3), (36, 18, 2), (15, 3, 2)):
            d.ellipse([x - r, y - r, x + r, y + r], fill=CRATER)
        for k in range(rings):  # the howl carries, from the nose out across the sky
            r = 5 + k * 5 + tick % 5
            d.arc([34 - r, 4 - r, 34 + r, 4 + r], -30, 60, fill=GREEN if k % 2 == 0 else GREEN_HI)
        d.polygon([(0, 31), (10, 29), (35, 29), (41, H - 1), (0, H - 1)], fill=RIDGE)
        for x, h in ((2, 11), (47, 12), (54, 18), (62, 14)):
            pine(d, x, H - 1, h)
        wolf(img, howl, jaw)
        return img

    def intro(self):
        """The wolf sits, lifts its head and howls while the northern lights wake."""
        self.mode = "fall"
        frames = [self._ridge(i, 0) for i in range(7)]  # it sits
        frames += [self._ridge(7 + i, h, jaw=h * 0.4) for i, h in enumerate((0.2, 0.5, 0.8, 1.0))]  # lifts its head
        for i in range(15):  # howls; the howl rings out, then the sky wakes
            lights = max(0.0, min(1.0, (i - 4) * 0.14))
            rings = min(3, i // 2 + 1) if i < 10 else 0
            frames.append(self._ridge(11 + i, 1, lights, 1.0 if i % 4 < 3 else 0.8, rings))
        self._cover = frames[-1]
        return frames

    def _fall(self, card, progress):
        """The lights sweep down the panel: the card shows above them, the ridge still below."""
        y = round(progress * (H + 12)) - 2
        card.paste(self._cover, (0, 0), rows(y, H - 1))
        band = card.copy()
        aurora(band, 25 + int(progress * 8), 1.0, y - 8)
        card.paste(band, (0, 0), rows(y - 9, y + 7))

    # --- quick intro: northern lights --------------------------------------------------------------

    def _lake(self, tick, strength):
        """The frozen lake under the lights, with their reflections and pines on the shore."""
        img = sky(tick)
        aurora(img, tick, strength)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 23, W - 1, H - 1], fill=ICE)
        for x in range(0, W, 3):
            y = 25 + (x * 7 + tick) % 6
            d.line([(x, y), (x + 1, y)], fill=mix(ICE, GREEN_HI if x % 9 else RED, strength * 0.7))
        for k, x in enumerate((1, 6, 11, 16, 46, 51, 57, 62)):
            pine(d, x, 24, 8 + (k * 7) % 7)
        return img

    def quick_intro(self):
        """The ribbons sweep in from the left over the lake, then whirl into a spiral."""
        self.mode = "ring"
        frames = []
        for i in range(6):
            img = self._lake(i * 2, 0.0)
            head = 4 + i * 13
            mask = Image.new("L", (W, H), 0)
            d = ImageDraw.Draw(mask)
            for y in range(H):
                d.line([(0, y), (head + 6 * math.sin(y * 0.25 + i), y)], fill=255)
            img.paste(self._lake(i * 2, 1.0), (0, 0), mask)
            frames.append(img)
        frames += [whirl(self._lake(12 + i, 1.0), t) for i, t in enumerate((0.3, 0.55, 0.8, 0.95))]
        self._cover = frames[-1]
        return frames

    def _ring(self, card, progress):
        """A ring of green and red opens from the middle onto the card."""
        r = progress * 46
        inner = [32 - r, 16 - r * 0.7, 32 + r, 16 + r * 0.7]
        mask = Image.new("L", (W, H), 255)
        ImageDraw.Draw(mask).ellipse(inner, fill=0)
        card.paste(self._cover, (0, 0), mask)
        d = ImageDraw.Draw(card)
        d.ellipse(inner, outline=GREEN_HI)
        d.ellipse([inner[0] - 2, inner[1] - 1.4, inner[2] + 2, inner[3] + 1.4], outline=RED)

    # --- reveal ------------------------------------------------------------------------------------

    def uncover_frames(self, event):
        """Six frames for the quick ring, so it can be seen opening; the event's own for the long one."""
        return 6 if event.quick else event.uncover

    def uncover(self, card, progress):
        """Clear whichever intro ran."""
        (self._ring if self.mode == "ring" else self._fall)(card, progress)
