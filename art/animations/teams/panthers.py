"""Florida Panthers: eyes in the swamp and a pounce, or a sitting panther's swipe, in red and gold.

Long intro (goal, win): two gold eyes open deep in a dense swamp forest and blink, the panther's head fades out of
the dark, then it lunges at the screen with its jaws opening and sails past below, its body and tail
following.
Quick intro (power play, penalty kill): a panther sits in the distance at dusk, raises a paw and
swipes; three claw marks run from the top right to the bottom left and tear open onto the card.
Card: red letters with a gold outline, faint blue dots and sawgrass.

The panther is an original character. It is drawn oversized and scaled down, so its edges stay smooth.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

RED, RED_HI, GOLD, WHITE = (210, 20, 46), (255, 80, 90), (235, 185, 80), (246, 246, 250)
FUR, FUR_HI, FUR_LO = (206, 146, 76), (232, 180, 108), (132, 86, 44)
CREAM, DARK, NOSE = (244, 226, 190), (44, 24, 12), (188, 84, 84)
MAW, TONGUE, EYE = (84, 0, 16), (200, 60, 80), (255, 206, 30)
DOT, GRASS, GRASS_HI = (28, 52, 110), (112, 84, 24), (168, 128, 40)

SS = 4  # panther layers are drawn this many times oversize

# Where each claw mark crosses the top of the panel; each runs down and to the left by CLAW_RUN.
CLAW_X = (34, 47, 60)
CLAW_RUN = 28


def layer():
    """A clear oversize layer to draw a panther on."""
    return Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))


def stamp(img, big, light=1.0):
    """Scale a layer down onto `img`; `light` under 1 leaves it partly in the dark."""
    small = big.resize((W, H), Image.BOX)
    mask = small.getchannel("A").point(lambda v: int(v * light))
    img.paste(small.convert("RGB"), (0, 0), mask)
    return img


class Pen:
    """Draws in panel coordinates relative to an origin, at a scale, onto an oversize layer."""

    def __init__(self, big, cx, cy, s):
        self.d, self.cx, self.cy, self.s = ImageDraw.Draw(big), cx, cy, s

    def at(self, x, y):
        return ((self.cx + x * self.s) * SS, (self.cy + y * self.s) * SS)

    def width(self, w):
        return max(1, round(w * self.s * SS))

    def poly(self, points, fill):
        self.d.polygon([self.at(x, y) for x, y in points], fill=fill)

    def oval(self, x0, y0, x1, y1, fill):
        self.d.ellipse([self.at(x0, y0), self.at(x1, y1)], fill=fill)

    def line(self, points, fill, w):
        """A thick line with round ends and joints."""
        self.d.line([self.at(x, y) for x, y in points], fill=fill, width=self.width(w), joint="curve")
        for x, y in (points[0], points[-1]):
            self.oval(x - w / 2, y - w / 2, x + w / 2, y + w / 2, fill)


def eyes(pen, open_=1.0):
    """Two slit-pupilled gold eyes, slanting up to the outside."""
    for side in (-1, 1):
        h = max(0.25, open_)
        almond = [(1.6, -1.2), (3.6, -3.6 * h - 0.6 * (1 - h)), (6.8, -3.6), (5.6, -1.4 * (1 - h) - 0.6 * h), (3.2, -0.8)]
        pen.poly([(side * x, y) for x, y in almond], EYE)
        if open_ > 0.5:
            pen.line([(side * 4.1, -3.0), (side * 4.1, -1.4)], DARK, 0.9)


def face(big, cx, cy, r, mouth=0.0):
    """The panther's head from the front, of half-width r at (cx, cy); mouth 0 to 1 opens the jaws."""
    pen = Pen(big, cx, cy, r / 10)
    drop = mouth * 5.5  # how far the chin falls
    for side in (-1, 1):  # round ears, dark behind the rims
        x = side * 7.2
        pen.oval(x - 3.6, -11.6, x + 3.6, -4.4, FUR_LO)
        pen.oval(x - 2.6, -10.6, x + 2.6, -5.4, FUR)
        pen.oval(x - 1.6, -9.8, x + 1.6, -5.8, DARK)
    pen.oval(-9, -8.6, 9, 7, FUR)
    pen.poly([(-9, -1), (-11, 4), (-7.6, 4.4), (-8.6, 7), (-4, 6.6), (4, 6.6), (8.6, 7), (7.6, 4.4), (11, 4), (9, -1)], FUR)
    pen.oval(-5.6, 3 + drop, 5.6, 9.4 + drop, FUR)  # lower jaw
    pen.poly([(-1.6, -8.4), (1.6, -8.4), (1.2, 1), (-1.2, 1)], FUR_HI)  # bridge of the nose
    for side in (-1, 1):  # brows, and the dark lines down from the eyes
        pen.line([(side * 1.6, -3.0), (side * 3.6, -4.6), (side * 7, -4.4)], FUR_LO, 1.0)
        pen.line([(side * 1.9, -1.0), (side * 2.2, 2.4)], FUR_LO, 1.0)
    eyes(pen)
    if mouth:
        pen.oval(-4.6, 2.6, 4.6, 7.4 + drop, MAW)
        pen.oval(-2.8, 4.8 + drop * 0.6, 2.8, 7.8 + drop, TONGUE)
        for side in (-1, 1):
            pen.poly([(side * 4.0, 3.6), (side * 2.2, 3.8), (side * 2.8, 4.4 + 4.6 * mouth)], WHITE)
            pen.poly([(side * 3.4, 7 + drop), (side * 1.8, 7.2 + drop), (side * 2.4, 3.8 + drop)], WHITE)
    pen.oval(-5.0, 6.0 + drop, 5.0, 9.0 + drop, CREAM)  # chin
    for side in (-1, 1):  # whisker pads
        pen.oval(side * 2.3 - 3.0, 0.6, side * 2.3 + 3.0, 5.0, CREAM)
    pen.poly([(-2.3, 0.2), (2.3, 0.2), (0.6, 2.6), (-0.6, 2.6)], NOSE)
    pen.line([(0, 2.4), (0, 4.2)], DARK, 0.6)
    for side in (-1, 1):
        for y0, y1 in ((2.4, 1.4), (3.4, 4.2)):
            pen.line([(side * 4.2, y0), (side * 11.5, y1)], CREAM, 0.3)
        pen.oval(side * 3.0 - 0.4, 2.6, side * 3.0 + 0.4, 3.4, FUR_LO)


def cypress(d, x, base, h, color, trunk):
    """A bald cypress: flared trunk and flat tiers of foliage."""
    d.polygon([(x - 2, base), (x, base - 4), (x, base - h), (x + 1, base - h), (x + 1, base - 4), (x + 3, base)], fill=trunk)
    for k, half in enumerate((3, 5, 7)):
        y = base - h + k * 4
        d.ellipse([x - half, y - 1, x + half + 1, y + 2], fill=color)


def trunk(d, x, width, color, bark=None):
    """A trunk from the canopy to the ground, flared at the foot, with a lit edge if `bark` is given."""
    d.rectangle([x, 0, x + width - 1, H - 1], fill=color)
    d.polygon([(x - 2, H), (x, 24), (x + width - 1, 24), (x + width + 1, H)], fill=color)
    if bark:
        d.line([(x, 6), (x, 26)], fill=bark)


def leaves(d, rng, x0, x1, y0, y1, count, color):
    """A thicket: `count` small clumps scattered over a box."""
    for _ in range(count):
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        d.ellipse([x - 2, y - 1, x + rng.randrange(1, 4), y + rng.randrange(1, 3)], fill=color)


def swamp(tick):
    """Deep in a dense swamp forest at night: layers of trunks, a closed canopy, moss and undergrowth.

    A dim blue mist shows between the trees; the dark gap in the middle is where the eyes are.
    """
    img = kit.canvas((6, 14, 40))
    d = ImageDraw.Draw(img)
    for y in range(H):  # mist, brightest at middle height
        glow = max(0, 14 - abs(y - 18))
        d.line([(0, y), (W, y)], fill=(6, 14 + glow * 3, 40 + glow * 4))
    rng = random.Random(3)
    for x in (3, 11, 17, 23, 39, 45, 50, 56):  # the far trunks, faint in the mist
        d.line([(x, 0), (x + rng.randrange(-1, 2), 27)], fill=(4, 30, 46), width=rng.randrange(1, 3))
    leaves(d, rng, 0, W, 2, 10, 45, (4, 36, 34))
    d.ellipse([20, 10, 44, 25], fill=(2, 8, 20))  # the dark hollow
    for k in range(22):  # leaves break up its edge
        a = k * math.tau / 22
        x, y = 32 + 13 * math.cos(a) + rng.randrange(-1, 2), 17.5 + 8 * math.sin(a) + rng.randrange(-1, 2)
        d.ellipse([x - 2, y - 1, x + 2, y + rng.randrange(1, 3)], fill=(1, 15, 13) if k % 3 else (3, 30, 24))
    for x, width in ((8, 3), (19, 2), (43, 3), (54, 2)):  # nearer trunks
        trunk(d, x, width, (1, 9, 12), (10, 46, 46))
    for x, width in ((0, 4), (60, 4)):
        trunk(d, x, width, (0, 4, 6), (16, 40, 30))
    leaves(d, rng, 0, W, -1, 4, 60, (0, 18, 10))  # the canopy closing overhead
    leaves(d, rng, 0, W, 0, 6, 22, (8, 54, 26))
    for x0, x1 in ((0, 18), (47, W)):  # boughs crowding in from the sides
        leaves(d, rng, x0, x1, 5, 13, 9, (2, 26, 18))
    for x in range(3, W, 5):  # hanging moss, swaying
        sway = round(math.sin(tick * 0.35 + x))
        top, long = rng.randrange(3, 7), rng.randrange(3, 7)
        if 20 < x < 44:
            long = 2
        d.line([(x, top), (x + sway, top + long)], fill=(34, 70, 52))
    d.rectangle([0, 27, W - 1, H - 1], fill=(2, 20, 46))
    for k in range(10):  # glints drifting on the water
        x, y = rng.randrange(W), rng.randrange(27, H)
        x = (x + (tick // 2) * (1 if k % 2 else -1)) % W
        d.line([(x, y), (x + 1, y)], fill=(40, 86, 140))
    for x in range(0, W, 2):  # ferns and reeds in front, lowest under the eyes
        h = rng.randrange(2, 4) if 20 < x < 44 else rng.randrange(4, 9)
        for lean in (-2, 0, 2):
            d.line([(x, H), (x + lean, H - h + abs(lean) // 2)], fill=(0, 30, 16) if lean else (10, 58, 28))
    return img


def dusk(tick):
    """The swipe's backdrop: a low sun, a far treeline and sawgrass prairie."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    top, low = (6, 12, 44), (128, 48, 58)
    for y in range(22):
        t = (y / 21) ** 1.6
        d.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, low)))
    d.ellipse([4, 15, 16, 27], fill=(214, 96, 40))
    for x, h in ((19, 6), (55, 9), (61, 6)):
        cypress(d, x, 22, h, (16, 14, 32), (16, 14, 32))
    d.rectangle([0, 22, W - 1, H - 1], fill=(14, 22, 30))
    d.line([(0, 22), (W, 22)], fill=(44, 34, 40))
    sawgrass(d, tick, (58, 52, 24), (92, 76, 30))
    return img


def sawgrass(d, tick, color, tip):
    """Blades along the bottom edge, swaying."""
    rng = random.Random(4)
    for x in range(0, W, 2):
        h = rng.randrange(2, 6)
        sway = round(math.sin(tick * 0.45 + x * 0.3))
        d.line([(x, H), (x + rng.randrange(-1, 2), H - h + 1)], fill=color)
        d.point((x + sway, H - h), fill=tip)


def sitting(big, tail=0, paw_up=True, crouch=0):
    """The whole panther sitting and facing us; paw_up False lifts the leg that swipes."""
    pen = Pen(big, 30, 0, 1)
    pen.line([(6, 28), (13, 27.5), (16, 24), (15.5 + tail, 20 - abs(tail))], FUR, 2.6)  # tail
    pen.line([(15.5 + tail, 20 - abs(tail)), (14.5 + tail * 1.5, 18.5)], DARK, 2.4)
    pen.oval(-9, 19, 1, 30, FUR)  # haunches
    pen.oval(-1, 19, 9, 30, FUR)
    pen.oval(-10, 27.5, -4, 30.5, FUR_HI)  # hind paws
    pen.oval(4, 27.5, 10, 30.5, FUR_HI)
    pen.poly([(-5, 15), (5, 15), (6, 27), (-6, 27)], FUR)  # chest
    pen.oval(-2.6, 17, 2.6, 25, CREAM)
    for side in (-1, 1) if paw_up else (-1,):  # front legs
        pen.line([(side * 3.6, 20), (side * 3.4, 28.6)], FUR_LO, 3.4)
        pen.line([(side * 3.6, 20), (side * 3.4, 28.6)], FUR_HI, 2.2)
        pen.oval(side * 3.4 - 2.4, 27.4, side * 3.4 + 2.4, 30.8, FUR_HI)
    pen.oval(-6.8, 5.8 + crouch, 6.8, 18.4 + crouch, FUR_LO)  # sets the head off from the chest
    face(big, 30, 11.5 + crouch, 6.6)


def features(img, crouch=0):
    """The far panther's eyes, muzzle and nose, set pixel by pixel so they stay crisp."""
    d = ImageDraw.Draw(img)
    y = 10 + crouch
    for x in (27, 32):
        d.line([(x, y), (x + 1, y)], fill=EYE)
    d.rectangle([28, y + 3, 31, y + 4], fill=CREAM)
    d.line([(29, y + 2), (30, y + 2)], fill=NOSE)
    d.line([(29, y + 4), (30, y + 4)], fill=DARK)


def paw(big, x, y, r):
    """The swiping foreleg from the shoulder to a paw of radius r at (x, y), claws out."""
    pen = Pen(big, 0, 0, 1)
    elbow = ((34 + x) / 2 + 3, (20 + y) / 2 + 2)
    for color, w in ((FUR_LO, r * 1.3 + 1.2), (FUR, r * 1.3)):
        pen.line([(34, 20), elbow, (x, y)], color, w)
    pen.oval(x - r - 0.7, y - r - 0.7, x + r + 0.7, y + r + 0.7, FUR_LO)
    pen.oval(x - r, y - r, x + r, y + r, FUR_HI)
    for k in (-1, 0, 1):  # toes, each with a claw hooking down and left
        tx, ty = x + k * r * 0.66 - 0.2 * r, y + r * (0.55 if k == 0 else 0.3) + k * r * 0.22
        pen.oval(tx - r * 0.34, ty - r * 0.34, tx + r * 0.34, ty + r * 0.34, FUR_HI)
        pen.line([(tx - r * 0.1, ty + r * 0.3), (tx - r * 0.5, ty + r * 0.8)], WHITE, max(0.6, r * 0.18))
    pen.oval(x - r * 0.45, y - r * 0.35, x + r * 0.35, y + r * 0.25, NOSE)  # pad


def claw_x(top, y):
    """Where the claw mark that starts at `top` is on row y, bowed a little."""
    t = y / H
    return top - CLAW_RUN * t + 3 * math.sin(math.pi * t)


def claw_mark(d, top, to, half, fill):
    """One tapered mark from the top edge down to row `to`, at most `half` wide on each side."""
    if to <= 0:
        return
    rows = [to * i / 16 for i in range(17)]
    wide = [0.35 + half * math.sin(math.pi * min(1, max(0.08, y / H * 0.86 + 0.07))) for y in rows]
    left = [(claw_x(top, y) - w, y) for y, w in zip(rows, wide)]
    right = [(claw_x(top, y) + w, y) for y, w in zip(rows, wide)]
    d.polygon(left + right[::-1], fill=fill)


def scratches(img, reach, half=1.0):
    """The three marks, drawn `reach` (0 to 1) of the way from the top right to the bottom left."""
    d = ImageDraw.Draw(img)
    for i, top in enumerate(reversed(CLAW_X)):  # the right-hand claw leads
        to = H * min(1.0, max(0.0, reach * 1.2 - i * 0.1))
        claw_mark(d, top, to, half + 1.0, RED)
        claw_mark(d, top, to, half * 0.3, WHITE)


class Panthers(Team):
    name = "panthers"
    colors = Colors(primary=RED, secondary=RED_HI, outline=GOLD, highlight=WHITE)
    mode = "pounce"

    def two_line_colors(self, flash):
        """Red letters over a gold shadow, swapping as they flash."""
        return (GOLD, RED) if flash else (RED, GOLD)

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(11)
        for k in range(16):  # faint blue dots drifting up
            x, y = rng.randrange(W), rng.randrange(H - 5)
            d.point((x, (y - tick // 4) % (H - 5)), fill=DOT)
        sawgrass(d, tick, GRASS, GRASS_HI)

    # --- long intro: eyes in the dark, then the pounce ------------------------------------------------

    def intro(self):
        self.mode = "pounce"
        frames = []
        for i, open_ in enumerate((0.0, 0.25, 0.7, 1.0, 1.0, 1.0, 0.1, 1.0)):  # open, hold, blink
            big = layer()
            if open_:
                eyes(Pen(big, 32, 17, 1.1), open_)
            frames.append(stamp(swamp(i), big))
        for i in range(5):  # the head comes out of the dark
            big, bright = layer(), layer()
            face(big, 32, 17, 11)
            eyes(Pen(bright, 32, 17, 1.1))
            img = stamp(swamp(i + 8), big, light=0.18 + 0.2 * i)
            frames.append(stamp(img, bright))
        lunge = ((10, 19, 0.0), (12.5, 18, 0.15), (17, 15, 0.45), (23, 11, 0.75), (30, 3, 1.0), (38, -8, 1.0))
        for i, (r, y, mouth) in enumerate(lunge):
            big = layer()
            if r < 20:  # forelegs reaching out, while there is room to see them
                pen = Pen(big, 32, y, r / 10)
                for side in (-1, 1):
                    pen.line([(side * 8, 4), (side * (11 + i * 2), 9 + i)], FUR_LO, 4.4)
                    pen.oval(side * (11 + i * 2) - 3, 7 + i, side * (11 + i * 2) + 3, 12 + i, FUR_HI)
            face(big, 32, y, r, mouth)
            frames.append(stamp(swamp(i + 13), big))
        return frames

    def _leap_past(self, card, progress):
        """The head drops out of the bottom, and the body and tail follow it over our heads."""
        if progress >= 1:
            return
        big = layer()
        cy, r = -8 + 88 * progress**1.1, 38 - 20 * progress
        pen = Pen(big, 32, cy - 0.8 * r, 1)  # everything behind the head hangs from its top
        pen.line([(0, -8), (7, -17), (3, -27)], FUR, 5)  # tail
        pen.line([(4, -24), (3, -27)], DARK, 5.4)
        for side in (-1, 1):  # hind legs
            pen.line([(side * 14, -2), (side * 24, -9), (side * 22, -14)], FUR_LO, 9)
            pen.oval(side * 22 - 6, -20, side * 22 + 6, -11, FUR_HI)
        pen.oval(-24, -12, 24, 20, FUR)  # body
        pen.oval(-12, -7, 12, 20, CREAM)  # belly
        face(big, 32, cy, r, mouth=1.0)
        stamp(card, big)

    # --- quick intro: the sitting panther's swipe -----------------------------------------------------

    def _pose(self, tick, tail=0, hand=None, reach=0.0, half=1.0, crouch=0):
        """The dusk scene with the panther, its swiping paw at `hand` (x, y, radius), and any marks."""
        big = layer()
        sitting(big, tail=tail, paw_up=hand is None, crouch=crouch)
        img = stamp(dusk(tick), big)
        features(img, crouch)
        if reach:
            scratches(img, reach, half)
        if hand:  # the paw is nearest, in front of its own marks
            front = layer()
            paw(front, *hand)
            stamp(img, front)
        return img

    def quick_intro(self):
        self.mode = "swipe"
        frames = [self._pose(0), self._pose(1, tail=1)]  # watching
        frames.append(self._pose(2, tail=0, hand=(42, 18, 3.0)))  # the paw goes up
        frames.append(self._pose(3, tail=-1, hand=(47, 7, 4.2), crouch=1))
        self._swiped = []
        for tick, tail, hand, reach in (  # the swipe, the marks chasing the paw
            (4, 0, (43, 8, 6.5), 0.3),
            (5, 1, (29, 18, 8.0), 0.72),
            (6, 1, (14, 26, 7.0), 1.0),
        ):
            frames.append(self._pose(tick, tail=tail, hand=hand, reach=reach))
        for i, half in enumerate((1.7, 2.5)):  # the marks widen
            frames.append(self._pose(7 + i, hand=(13, 28, 5.5), reach=1.0, half=half))
        self._last = frames[-1]
        return frames

    def _tear(self, card, progress):
        """The three marks rip wider until the whole scene is gone."""
        cover = Image.new("L", (W, H), 255)
        d = ImageDraw.Draw(cover)
        half = 2.5 + progress**1.3 * 22
        for top in CLAW_X:
            rows = range(-2, H + 3, 2)
            jag = [half + (1.2 if (y // 2) % 2 else -0.6) for y in rows]
            left = [(claw_x(top, y) - w, y) for y, w in zip(rows, jag)]
            right = [(claw_x(top, y) + w, y) for y, w in zip(rows, jag)]
            d.polygon(left + right[::-1], fill=0)
        if progress >= 1:
            return
        edge = cover.point(lambda v: 255 - v)
        rim = Image.new("L", (W, H), 0)
        for dx, dy in ((-1, 0), (1, 0)):
            rim.paste(255, (dx, dy), edge)
        card.paste(self._last, (0, 0), cover)
        torn = Image.new("L", (W, H), 0)
        torn.paste(rim, (0, 0), cover)
        card.paste(RED, (0, 0), torn)

    def uncover(self, card, progress):
        if self.mode == "swipe":
            self._tear(card, progress)
        else:
            self._leap_past(card, progress)
