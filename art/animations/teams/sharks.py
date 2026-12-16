"""San Jose Sharks: swim and bite as if we are the bait, and a 45-degree fin slice."""
import math
import random
from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

SKY, SEA, SEA_FAR = (2, 10, 18), (8, 44, 58), (4, 24, 34)
TEAL, ORANGE, FOAM, GUM = (0, 150, 160), (240, 120, 10), (225, 246, 246), (110, 24, 36)
WATER_DEEP, SHAFT, FLOOR = (12, 78, 94), (22, 112, 130), (8, 40, 48)
FOAM_DIM, WAKE_DIM = (120, 190, 195), (84, 176, 184)
HORIZON = 8
SURFACE = 19  # the row the fin cuts, in the quick intro


def make_shark(body, belly, rim):
    """A generic shark in side view, nose to the right, on a 36x16 transparent sprite."""
    img = Image.new("RGBA", (36, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(35, 8), (30, 5), (22, 4), (10, 5), (4, 3), (0, 0), (3, 8), (0, 15), (4, 13), (12, 11), (22, 12), (30, 11)], fill=body)
    d.polygon([(22, 4), (17, 0), (13, 5)], fill=body)  # the dorsal fin
    d.polygon([(22, 11), (17, 15), (18, 11)], fill=body)  # a pectoral fin
    d.polygon([(33, 9), (30, 11), (22, 12), (10, 11), (5, 9), (24, 9)], fill=belly)
    d.line([(13, 5), (17, 0), (22, 4), (30, 5), (35, 8)], fill=rim)  # a bright rim along the back and fin
    d.line([(0, 0), (3, 8), (0, 15)], fill=rim)  # and the tail
    d.point((29, 7), fill=(255, 255, 255))  # an eye
    for x in (24, 25, 26):
        d.line([(x, 6), (x, 8)], fill=rim)  # gill slits
    return img


SHARK_DARK = make_shark((8, 18, 26), (220, 236, 238), (110, 200, 210))  # a silhouette against the bright water
SHARK_GHOST = make_shark((20, 70, 82), (70, 150, 158), (90, 170, 178))  # seen through the surface


def draw_shark(img, cx, cy, scale, angle=0.0, flip=False, sprite=SHARK_DARK):
    """Paste the shark centered at (cx, cy), scaled and rotated (degrees, counter-clockwise)."""
    sp = sprite.transpose(Image.FLIP_LEFT_RIGHT) if flip else sprite
    sp = sp.resize((round(36 * scale), round(16 * scale)), Image.NEAREST)
    if angle:
        sp = sp.rotate(-angle if flip else angle, resample=Image.NEAREST, expand=True)
    img.paste(sp, (cx - sp.width // 2, cy - sp.height // 2), sp)


def waves(d, tick, y0, y1=H):
    """Short waves rolling right to left, in rows that move faster toward us."""
    for r, y in enumerate(range(y0, y1)):
        speed = 0.5 + 0.25 * r
        for k in range(5 if r < 3 else 4):
            spacing = 14 + (r * 5) % 7
            x = round((k * spacing + (r * r * 5 + r * 11) % 17 - tick * speed) % (W + 8)) - 4
            crest = (40, 120, 130) if r % 2 else (28, 90, 102)
            d.line([(x, y), (x + 2 + r % 2, y)], fill=crest)
            d.point((x - 1, y - 1), fill=crest)


def foam_wall(img, level, tick):
    """A wall of white water whose top edge is at `level`."""
    d = ImageDraw.Draw(img)
    for x in range(-4, W + 8, 6):
        y = round(level + 3 * math.sin(x * 0.7 + tick * 1.1) + 4)
        d.ellipse([x - 7, y - 6, x + 6, y + 7], fill=(150, 200, 205))
        d.ellipse([x - 7, y - 7, x + 6, y + 6], fill=FOAM)
    if round(level + 6) <= H - 1:
        d.rectangle([0, max(0, round(level + 6)), W - 1, H - 1], fill=FOAM)


def jaws(img, t, shake=0):
    """Teeth closing from the top and bottom edges; t runs 0 (open, off the panel) to 1 (shut)."""
    d = ImageDraw.Draw(img)
    yt = round(-12 + 26 * t) + shake
    yb = round(H + 12 - 26 * t) - shake
    if yt >= 0:
        d.rectangle([0, 0, W - 1, yt], fill=GUM)
    if yb <= H - 1:
        d.rectangle([0, yb, W - 1, H - 1], fill=GUM)
    for x in range(-3, W, 6):
        d.polygon([(x, yt), (x + 6, yt), (x + 3, yt + 6)], fill=FOAM)  # top teeth point down
        d.polygon([(x + 3, yb), (x + 9, yb), (x + 6, yb - 6)], fill=FOAM)  # bottom teeth point up, offset to interlock


class Sharks(Team):
    """The Sharks' art. intro() and quick_intro() note which cover they drew, so uncover() can clear it."""

    name = "sharks"
    colors = Colors(primary=TEAL, secondary=(120, 230, 235), outline=ORANGE, highlight=(240, 255, 255))

    def __init__(self):
        self.rng = random.Random(41)
        self.bubbles = [(self.rng.randrange(W), self.rng.randrange(H), self.rng.choice([1, 1, 2])) for _ in range(14)]
        self.cover = "jaws"

    # --- the long intro: swim and bite --------------------------------------------------------
    def _deep(self, tick):
        """Bright deep water with light shafts, rising bubbles and a sea floor."""
        img = kit.canvas(WATER_DEEP)
        d = ImageDraw.Draw(img)
        for k in range(4):
            x = 8 + k * 16
            d.polygon([(x, 0), (x + 5, 0), (x + 14, H), (x + 8, H)], fill=SHAFT)
        for x, y, s in self.bubbles:
            d.point(((x + tick // 3) % W, (y - tick * s) % H), fill=(40, 130, 140))
        d.rectangle([0, H - 3, W - 1, H - 1], fill=FLOOR)
        return img

    def intro(self):
        """A shark swims across, turns back closer and larger, then turns toward us and bites."""
        self.cover = "jaws"
        frames = []
        for i in range(6):  # swims left to right
            f = self._deep(i)
            draw_shark(f, round(-12 + 88 * (i + 1) / 6), 11, 1.0)
            frames.append(f)
        for i in range(6):  # turns, swims back, closer and larger
            f = self._deep(i + 6)
            draw_shark(f, round(78 - 94 * (i + 1) / 6), 17, 1.5, flip=True)
            frames.append(f)
        for i in range(3):  # turns toward us
            f = self._deep(i + 12)
            draw_shark(f, 24 + 10 * i, 15, 2.2 + 0.4 * i, angle=-6 * (i + 1))
            frames.append(f)
        for n, t in enumerate((0.25, 0.5, 0.75, 0.95, 1.0, 0.8, 1.0)):  # the bite: shut, rebound, shut
            f = self._deep(n + 15)
            jaws(f, t, shake=(1 if n % 2 else -1) if t >= 0.95 else 0)
            frames.append(f)
        return frames + [kit.canvas(GUM)] * 2

    # --- the quick intro: a fin slice ---------------------------------------------------------
    def _sea(self, tick):
        """A sea sloping away from us, lighter toward the bottom of the panel."""
        f = kit.canvas(SKY)
        d = ImageDraw.Draw(f)
        for y in range(HORIZON, H):
            d.line([(0, y), (W - 1, y)], fill=(8 + (y - HORIZON) // 2, 44 + (y - HORIZON), 58 + (y - HORIZON)))
        waves(d, tick * 2, HORIZON + 1)
        return f, d

    def quick_intro(self):
        """A tall fin cuts a sloping sea, a shark ghosts under it, and white water covers the panel."""
        self.cover = "foam"
        frames = []
        steps = 9
        for i in range(steps):
            f, d = self._sea(i)
            fx = round(-4 + 76 * (i + 1) / steps)
            draw_shark(f, fx - 16, 26, 1.6, sprite=SHARK_GHOST)
            for k in range(26):  # a flattened wake: a filled band that widens behind the fin
                bx = fx - 2 - k
                spread = 1 + k * 0.35
                d.line([(bx, round(SURFACE - spread * 0.6)), (bx, round(SURFACE + spread))], fill=WAKE_DIM)
                d.point((bx, round(SURFACE - spread * 0.6)), fill=FOAM)
                d.point((bx, round(SURFACE + spread)), fill=FOAM)
            tip, front, back = (fx, SURFACE - 11), (fx + 5, SURFACE + 1), (fx - 7, SURFACE + 1)
            d.polygon([tip, front, back], fill=(6, 16, 22))
            d.line([tip, front], fill=(235, 250, 250))
            d.line([tip, back], fill=(140, 200, 208))
            for _ in range(5):  # spray off the leading edge
                d.point((fx + 5 + self.rng.randrange(-2, 3), 14 + self.rng.randrange(0, 6)), fill=FOAM)
            frames.append(f)
        base = frames[-1]
        for i in range(4):
            f = base.copy()
            foam_wall(f, H + 6 - (H + 16) * (i + 1) / 4, i)
            frames.append(f)
        return frames + [kit.canvas(FOAM)]

    def uncover(self, card, progress):
        """Open the jaws onto the card, or drain the white water down off it."""
        if self.cover == "jaws":
            jaws(card, 1.0 - progress)
            return
        edge = -6 + (H + 12) * progress**1.4
        d = ImageDraw.Draw(card)
        for x in range(-4, W + 8, 6):
            y = round(edge + 3 * math.sin(x * 0.5) + 5)
            d.ellipse([x - 7, y - 7, x + 6, y + 6], fill=FOAM)
        if round(edge + 6) <= H - 1:
            d.rectangle([0, round(edge + 6), W - 1, H - 1], fill=FOAM)

    # --- the card -----------------------------------------------------------------------------
    def background(self, img, tick):
        """Bubbles rising behind the letters."""
        d = ImageDraw.Draw(img)
        for x, y, s in self.bubbles:
            d.point(((x + (tick // 3) % 2) % W, (y - tick * s) % H), fill=(20, 90, 100))

    def foreground(self, img, tick):
        """A small fin patrolling the bottom edge."""
        d = ImageDraw.Draw(img)
        d.line([(0, H - 1), (W - 1, H - 1)], fill=(14, 60, 70))
        fx = (tick * 2) % (W + 20) - 10
        d.polygon([(fx, H - 5), (fx + 2, H - 1), (fx - 3, H - 1)], fill=(10, 24, 30))
        for k in range(1, 6):
            d.point((fx - 3 - k, H - 1), fill=FOAM_DIM)
