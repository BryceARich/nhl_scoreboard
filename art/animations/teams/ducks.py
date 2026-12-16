"""Anaheim Ducks: a masked duck's slap shot and a flying V, in orange and gold.

Long intro (goal, win): an original tough duck on skates winds up and fires a puck at the screen; it
cracks the glass, and the pieces fall away onto the card.
Quick intro (power play, penalty kill): five white ducks cross a sunset in a V and the card shows in
their wake.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

ORANGE, GOLD, WHITE = (252, 80, 2), (255, 196, 40), (246, 246, 250)
SHADE, DEEP = (168, 176, 200), (112, 118, 146)
BILL, BILL_DK = (255, 140, 0), (205, 84, 0)
STICK, BLADE = (255, 190, 90), (255, 222, 150)
SKATE = (176, 196, 232)
RIM = (8, 4, 16)
SKY_TOP, SKY_BOT = (52, 16, 90), (240, 100, 16)
GLASS, GLASS_LIT, CRACK = (34, 62, 104), (60, 100, 150), (226, 244, 255)

# The duck's masked head, facing right: feather tuft, angry eye slot with a gold glint, jutting bill.
HEAD = """
...W..W...........
....W.W...........
....WWWWWW........
..WWWWWWWWWW......
.WWWWWWWWWWWW.....
.WWWKKKWWWWWWW....
WWWWWKKKKKWWWW....
WWSWWWWKKKGKWW....
WWWWWWWWKKKBBBBB..
WWSWWWWWWBBBBBBBBB
WWWWWWWWWKKKKKKK..
.SWWWWWWWDDDDD....
..SWWWWWW.........
""".strip().split("\n")
HEAD_COLORS = {"W": WHITE, "S": SHADE, "K": BLACK, "G": GOLD, "B": BILL, "D": BILL_DK}

GRIP = (8, -9)  # where the wing holds the stick, from the duck's feet
NECK = 19  # the stick only passes in front of the duck from this row down


def _head_sprite():
    """The head as an RGBA image."""
    img = Image.new("RGBA", (len(HEAD[0]), len(HEAD)), (0, 0, 0, 0))
    for y, row in enumerate(HEAD):
        for x, c in enumerate(row):
            if c != ".":
                img.putpixel((x, y), HEAD_COLORS[c] + (255,))
    return img


def _rimmed(layer):
    """The layer with a one-pixel dark rim, so the white duck stands off the ice."""
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.paste(RIM + (255,), (0, 0), layer.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    out.alpha_composite(layer)
    return out


def skater(img, x, angle, crouch=0):
    """The duck on skates with its feet at (x, 30), its stick at `angle` degrees (90 is straight down).

    The whole stick is drawn first, behind the duck; only the part below the neck is drawn again in
    front, so it never crosses the head or neck.
    """
    y = 30
    gx, gy = x + GRIP[0], y + GRIP[1] + crouch
    a = math.radians(angle)
    reach = 23 if angle > 150 else 17  # raised high, the blade shows out behind the tail
    ex, ey = gx + reach * math.cos(a), min(y, gy + reach * math.sin(a))
    stick = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(stick)
    d.line([(gx, gy), (ex, ey)], fill=STICK)
    d.line([(ex - 1, ey), (ex + 3, ey)], fill=BLADE, width=2)
    stick = _rimmed(stick)
    img.paste(stick, (0, 0), stick)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for foot in (x - 5, x + 4):  # legs and skates
        d.line([(foot + 1, y - 6 + crouch), (foot, y - 2)], fill=BILL, width=2)
        d.rectangle([foot - 2, y - 2, foot + 2, y - 1], fill=ORANGE)
        d.line([(foot - 3, y), (foot + 4, y)], fill=SKATE)
    top = y - 15 + crouch
    d.polygon([(x - 7, top + 4), (x - 14, top - 1), (x - 11, top + 6), (x - 7, top + 8)], fill=WHITE)  # tail
    d.ellipse([x - 10, top + 1, x + 7, top + 11], fill=WHITE)  # body
    d.polygon([(x - 2, top - 2), (x + 4, top - 2), (x + 6, top + 5), (x - 4, top + 5)], fill=WHITE)  # neck
    d.arc([x - 9, top + 1, x + 6, top + 10], 20, 150, fill=SHADE)  # belly shadow
    head = _head_sprite()
    layer.alpha_composite(head, (x - 5, y - 27 + crouch))
    img.paste(_rimmed(layer), (0, 0), _rimmed(layer))

    low = stick.crop((0, NECK, W, H))  # below the neck the shaft comes across the body
    img.paste(low, (0, NECK), low)

    d = ImageDraw.Draw(img)  # the wing comes forward to the stick, below the neck
    d.polygon([(x - 4, gy - 3), (x + 2, gy - 3), (gx + 1, gy), (gx - 1, gy + 2), (x - 2, gy + 2)], fill=SHADE)
    d.line([(x - 4, gy - 3), (x + 2, gy - 3), (gx + 1, gy)], fill=DEEP)


def rink(tick):
    """A dark arena: crowd lights, low orange boards and the ice with its red line."""
    img = kit.canvas((26, 10, 46))
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    for n in range(22):
        point = (rng.randrange(W), rng.randrange(0, 18))
        d.point(point, fill=(255, 220, 150) if (tick + n * 5) % 13 == 0 else (92, 62, 108))
    d.line([(0, 21), (W - 1, 21)], fill=GOLD)
    d.rectangle([0, 22, W - 1, 24], fill=(168, 58, 6))
    d.rectangle([0, 25, W - 1, H - 1], fill=(132, 164, 200))
    d.line([(0, 25), (W - 1, 25)], fill=(196, 220, 244))
    d.line([(46, 25), (50, H - 1)], fill=(200, 36, 44))
    return img


def puck(img, x, y, r):
    """The puck coming at us: a black disc with a lit rim and, when big, a lit top edge."""
    d = ImageDraw.Draw(img)
    ry = max(1, round(r * 0.82))
    d.ellipse([x - r, y - ry, x + r, y + ry], fill=(10, 10, 16), outline=(132, 136, 160))
    if r > 5:
        d.arc([x - r + 2, y - ry + 2, x + r - 2, y + ry - 2], 200, 300, fill=(196, 200, 220))


# Where the cracks run: rays from the point of impact, each a list of points at growing distances.
RINGS = (0, 8, 17, 48)
HIT = (32, 16)


def _rays():
    """The same jagged rays every time, so the cracks and the falling pieces match."""
    rng = random.Random(7)
    rays = []
    for n in range(11):
        base = n * 360 / 11
        ray = [HIT]
        for r in RINGS[1:]:
            a = math.radians(base + rng.uniform(-11, 11))
            ray.append((HIT[0] + r * math.cos(a), HIT[1] + r * math.sin(a)))
        rays.append(ray)
    return rays


def glass(img, reach):
    """Draw cracks out to ring `reach` (1 to 3) over `img`."""
    d = ImageDraw.Draw(img)
    rays = _rays()
    for n, ray in enumerate(rays):
        d.line(ray[: reach + 1], fill=CRACK)
        for k in range(1, min(reach, 2) + 1):
            d.line([ray[k], rays[(n + 1) % len(rays)][k]], fill=CRACK)


def pane():
    """The whole panel as cracked glass, with the puck's mark in the middle."""
    img = kit.canvas(GLASS)
    d = ImageDraw.Draw(img)
    for x in (6, 40):  # two slanted reflections
        d.polygon([(x + 12, 0), (x + 18, 0), (x + 2, H - 1), (x - 4, H - 1)], fill=GLASS_LIT)
    glass(img, 3)
    d.ellipse([HIT[0] - 4, HIT[1] - 3, HIT[0] + 4, HIT[1] + 3], fill=(10, 10, 16), outline=CRACK)
    return img


def shards():
    """The pane cut along its cracks: (image, centre) for every piece."""
    src = pane().convert("RGBA")
    rays = _rays()
    pieces = []
    for n, ray in enumerate(rays):
        other = rays[(n + 1) % len(rays)]
        for k in range(len(RINGS) - 1):
            corners = [ray[k], ray[k + 1], other[k + 1], other[k]]
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).polygon(corners, fill=255, outline=255)
            box = mask.getbbox()
            if not box:
                continue
            piece = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            piece.paste(src, (0, 0), mask)
            centre = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
            pieces.append((piece.crop(box), centre))
    return pieces


def flyer(d, x, y, flap):
    """A small white duck in flight, facing right, its body centred on (x, y). `flap` moves the wing."""
    d.ellipse([x - 4, y - 1, x + 3, y + 2], fill=WHITE)
    d.polygon([(x - 3, y), (x - 7, y - 2), (x - 4, y + 2)], fill=WHITE)  # tail
    d.ellipse([x + 2, y - 3, x + 5, y], fill=WHITE)  # head
    d.point((x + 4, y - 2), fill=BLACK)
    d.line([(x + 6, y - 1), (x + 8, y - 1)], fill=BILL)
    lift = (-5, -2, 4, -2)[flap % 4]
    d.polygon([(x - 2, y), (x + 1, y), (x - 4, y + lift)], fill=WHITE if lift < 0 else SHADE)


def sky(tick):
    """Orange to purple sunset with a few streaks of cloud drifting back."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_BOT)))
    for x, y, length in ((8, 7, 12), (44, 13, 9), (20, 24, 14), (56, 27, 10)):
        left = (x - tick * 2) % (W + 16) - 16
        d.line([(left, y), (left + length, y)], fill=(255, 140, 70) if y > 16 else (140, 56, 112))
    return img


class Ducks(Team):
    """The Ducks' art; see the module docstring."""

    name = "mightyducks"  # TeamLogos's name for ANA
    colors = Colors(primary=ORANGE, secondary=(255, 150, 60), outline=GOLD, highlight=WHITE)
    # The V, from its leader: each duck's offset.
    FORMATION = ((0, 0), (-10, -6), (-10, 6), (-20, -11), (-20, 11))

    def __init__(self):
        """Start on the slap shot; the quick intro switches the reveal to the V's wake."""
        self.flying = False

    # --- long intro: the slap shot ---------------------------------------------------------------

    def intro(self):
        """Wind up, swing, watch the puck come at us, and crack the glass."""
        frames = []
        for angle, crouch in ((48, 0), (120, 0), (170, 1), (196, 1), (210, 2), (214, 2)):  # wind up
            f = rink(len(frames))
            skater(f, 19, angle, crouch)
            puck(f, 39, 28, 2)
            frames.append(f)
        for angle, at in ((125, (39, 28)), (40, (40, 27)), (5, (40, 23))):  # swing through
            f = rink(len(frames))
            skater(f, 19, angle, 1)
            if angle == 40:  # the blade meets the puck
                d = ImageDraw.Draw(f)
                for a in range(-150, 40, 36):
                    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                    d.line([(at[0] + 3 * c, at[1] + 3 * s), (at[0] + 7 * c, at[1] + 7 * s)], fill=GOLD)
            puck(f, at[0], at[1], 2)
            frames.append(f)
        for x, y, r in ((39, 21, 4), (37, 19, 7), (35, 18, 11), (32, 16, 17)):  # straight at us
            f = rink(len(frames))
            skater(f, 19, -10)
            d = ImageDraw.Draw(f)
            for dy in (-r // 2, 0, r // 2):
                d.line([(x - r - 7, y + dy), (x - r - 2, y + dy)], fill=WHITE)
            puck(f, x, y, r)
            frames.append(f)
        hit = frames[-1]
        for reach in (2, 3):  # it cracks the glass
            f = hit.copy()
            glass(f, reach)
            frames.append(f)
        return frames + [pane()]

    # --- quick intro: the flying V ---------------------------------------------------------------

    def quick_intro(self):
        """The V flies in from the left across the sunset."""
        self.flying = True
        frames = []
        for i in range(9):
            f = sky(i)
            d = ImageDraw.Draw(f)
            for n, (dx, dy) in enumerate(self.FORMATION):
                flyer(d, -6 + i * 6 + dx, 16 + dy, i + n)
            frames.append(f)
        return frames

    # --- reveals ---------------------------------------------------------------------------------

    def uncover(self, card, progress):
        """The V leads the card in behind it, or the broken glass falls away."""
        if self.flying:
            self._wake(card, progress)
        else:
            self._fall(card, progress)

    def _wake(self, card, progress):
        """The sunset stays ahead of the V; the card shows behind it."""
        lead = 42 + progress * 50
        mask = Image.new("L", (W, H), 0)
        edge = [(lead, 16), (lead - 25, -2), (W + 40, -2), (W + 40, H + 2), (lead - 25, H + 2)]
        ImageDraw.Draw(mask).polygon(edge, fill=255)
        card.paste(sky(9 + round(progress * 4)), (0, 0), mask)
        d = ImageDraw.Draw(card)
        for n, (dx, dy) in enumerate(self.FORMATION):
            flyer(d, round(lead + dx), 16 + dy, round(progress * 4) + n + 1)

    def _fall(self, card, progress):
        """The pieces drop from the point of impact outward, tumbling under gravity."""
        rng = random.Random(5)
        for piece, (cx, cy) in shards():
            delay = math.hypot(cx - HIT[0], cy - HIT[1]) / 90 + rng.random() * 0.15
            spin, drift = rng.uniform(-70, 70), rng.uniform(-3, 3)
            u = max(0.0, (progress - delay) / max(0.05, 1 - delay))
            if u >= 1:
                continue
            turned = piece.rotate(spin * u, resample=Image.NEAREST, expand=True)
            x = cx + (drift + (cx - HIT[0]) * 0.4) * u - turned.width / 2
            y = cy + 46 * u * u - turned.height / 2
            card.paste(turned, (round(x), round(y)), turned)

    # --- the card --------------------------------------------------------------------------------

    def two_line_colors(self, flash):
        """Orange letters on a gold drop shadow, swapped while flashing."""
        return (GOLD, ORANGE) if flash else (ORANGE, GOLD)

    def background(self, img, tick):
        """A few faint orange dots drifting."""
        d = ImageDraw.Draw(img)
        for k in range(8):
            d.point(((k * 19 + tick) % W, (k * 11 + 2) % (H - 3)), fill=(92, 48, 8))

    def foreground(self, img, tick):
        """A dashed orange line marching along the bottom edge."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            if (x - tick) % 8 < 4:
                d.point((x, H - 1), fill=ORANGE)
