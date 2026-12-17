"""Philadelphia Flyers: the big hit and a three-man rush, in orange, black and white.

Long intro (goal, win): an original skater in an orange jersey builds up speed, turns and hits the glass head-on; it
cracks, shakes and the pieces fall onto the card.
Quick intro (power play, penalty kill): three orange skaters rush the ice; the front one flattens a defender in blue,
the trailing one passes and the third shoots into the net. The lamp flashes and the card bursts out of the goal.
Card: white, orange letters, black outline, with a dashed orange and black line along the bottom.
The skaters, rink, net and glass are original drawings.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

ORANGE, ORANGE_HI, ORANGE_LO, WHITE = (250, 90, 4), (255, 160, 60), (170, 56, 0), (246, 246, 250)
INK, SKIN, SKIN_LO, WOOD = (14, 12, 16), (222, 166, 128), (170, 116, 86), (206, 152, 84)
STEEL, PANTS = (170, 176, 192), (34, 30, 40)
FOE, FOE_HI, FOE_HELMET = (44, 104, 255), (140, 186, 255), (150, 180, 236)
ARENA, ICE, ICE_HI, BOARDS = (12, 10, 22), (62, 92, 138), (96, 132, 180), (150, 150, 162)
RINK_ICE, NET, POST = (24, 42, 76), (140, 140, 164), (224, 34, 34)


def arena(tick):
    """The crowd, the boards and dim ice, for the big hit."""
    img = kit.canvas(ARENA); d = ImageDraw.Draw(img)
    for x in range(1, W, 3):
        d.point((x, 1 + (x * 7 + tick // 2) % 9), fill=(ORANGE_LO, (110, 104, 116), ORANGE_LO)[x % 3])
    d.rectangle([0, 13, W - 1, 16], fill=BOARDS)
    d.line([(0, 16), (W - 1, 16)], fill=ORANGE_LO)
    d.rectangle([0, 17, W - 1, H - 1], fill=ICE)
    for k in range(7):
        x = (k * 17 - tick * 5) % (W + 8) - 4
        d.line([(x, 20 + (k * 5) % 11), (x + 4, 20 + (k * 5) % 11)], fill=ICE_HI)
    return img, d


def side_skater(d, x, y, step):
    """An original skater in an orange jersey, side view facing right, hips at x, skates on y."""
    # (knee, ankle) of the back and front legs through one stride.
    stride = (((-5, -4), (-10, -2)), ((4, -5), (4, -1))), (((-4, -4), (-7, -1)), ((5, -5), (6, -1))), \
             (((-2, -4), (-4, -1)), ((4, -5), (2, -1)))
    back, front = stride[(0, 1, 2, 1)[step % 4]]
    for knee, ankle in (back, front):
        d.line([(x, y - 9), (x + knee[0], y + knee[1] - 1)], fill=PANTS, width=3)
        d.line([(x + knee[0], y + knee[1] - 1), (x + ankle[0], y + ankle[1])], fill=ORANGE_LO, width=2)
        d.rectangle([x + ankle[0] - 1, y + ankle[1], x + ankle[0] + 2, y + ankle[1] + 1], fill=INK)
        d.line([(x + ankle[0] - 2, y + ankle[1] + 2), (x + ankle[0] + 4, y + ankle[1] + 2)], fill=STEEL)
    d.ellipse([x - 4, y - 12, x + 3, y - 7], fill=PANTS)
    d.polygon([(x - 4, y - 11), (x + 2, y - 9), (x + 10, y - 16), (x + 5, y - 20), (x - 1, y - 18)], fill=ORANGE)
    d.line([(x - 2, y - 14), (x + 3, y - 11)], fill=WHITE, width=2)  # waist stripe
    d.ellipse([x + 6, y - 24, x + 14, y - 17], fill=WHITE)  # helmet
    d.line([(x + 8, y - 22), (x + 11, y - 22)], fill=ORANGE)
    d.rectangle([x + 11, y - 20, x + 13, y - 17], fill=SKIN)
    d.point((x + 13, y - 20), fill=INK)
    d.line([(x + 13, y - 12), (x + 19, y - 1)], fill=WOOD)
    d.line([(x + 19, y - 1), (x + 23, y - 1)], fill=WHITE)
    d.line([(x + 4, y - 17), (x + 8, y - 12), (x + 13, y - 12)], fill=ORANGE_HI, width=2)  # arm
    d.rectangle([x + 12, y - 13, x + 14, y - 11], fill=INK)  # glove


def front_hit(d, cx, cy, s):
    """The same skater head-on, leading with a shoulder, at scale s (1.0 is about 24 px tall)."""
    def pts(points):
        return [(cx + x * s, cy + y * s) for x, y in points]

    def box(x0, y0, x1, y1):
        return pts([(x0, y0), (x1, y1)])

    width = lambda w: max(1, round(w * s))
    for side in (-1, 1):  # legs and skates, seen only while he is far off
        d.line(pts([(side * 6, 9), (side * 10, 18)]), fill=PANTS, width=width(4))
        d.line(pts([(side * 10, 18), (side * 11, 22)]), fill=ORANGE_LO, width=width(3))
        d.line(pts([(side * 8, 23), (side * 14, 23)]), fill=STEEL, width=width(1))
    d.polygon(pts([(-18, 9), (-17, -3), (-10, -8), (7, -6), (16, -1), (15, 9), (9, 15), (-10, 15)]), fill=ORANGE)
    d.ellipse(box(-20, -8, -6, 3), fill=ORANGE_HI)  # the leading shoulder
    d.polygon(pts([(-14, 6), (14, 8), (14, 11), (-13, 9)]), fill=WHITE)
    d.line(pts([(-18, -2), (-15, 8), (-6, 9)]), fill=ORANGE_LO, width=width(3))  # arms
    d.line(pts([(16, 0), (14, 8), (7, 10)]), fill=ORANGE_LO, width=width(3))
    d.line(pts([(-15, 12), (17, 6)]), fill=WOOD, width=width(1))  # stick across the body
    for gx, gy in ((-6, 10), (7, 9)):
        d.ellipse(box(gx - 3, gy - 2, gx + 3, gy + 3), fill=INK)
    d.ellipse(box(-9, -19, 9, -2), fill=WHITE)  # helmet, kept light so the head shows against the crowd
    d.line(pts([(0, -19), (0, -14)]), fill=ORANGE, width=width(2))
    d.polygon(pts([(-6, -12), (6, -12), (6, -6), (3, -2), (-3, -2), (-6, -6)]), fill=SKIN)
    d.line(pts([(-7, -12.5), (7, -12.5)]), fill=STEEL, width=width(0.7))
    for side in (-1, 1):
        d.line(pts([(side * 5, -11.5), (side * 1.2, -9.3)]), fill=INK, width=width(1.2))  # scowl
        d.rectangle(box(side * 2.8 - 0.7, -9, side * 2.8 + 0.7, -7.8), fill=INK)
        d.line(pts([(side * 7, -10), (side * 3, -2)]), fill=INK, width=width(0.6))  # chin strap
    d.line(pts([(0, -9), (0, -7)]), fill=SKIN_LO, width=width(1))
    d.rectangle(box(-3.2, -5.8, 3.2, -4), fill=INK)
    d.rectangle(box(-3.2, -5.8, -1.2, -5), fill=WHITE)  # a grin with a tooth missing
    d.rectangle(box(0.4, -5.8, 3.2, -5), fill=WHITE)


def cracked(img, cx, cy, seed=14):
    """A spider web of cracks in the glass, spreading from (cx, cy)."""
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    rays = []
    for a in range(0, 360, 40):
        x, y, ray = cx, cy, [(cx, cy)]
        for _ in range(5):
            ang = math.radians(a + rng.randrange(-20, 20))
            x, y = x + 10 * math.cos(ang), y + 7 * math.sin(ang)
            ray.append((x, y))
        rays.append(ray)
    for ray in rays:
        d.line([(x + 1, y + 1) for x, y in ray], fill=INK)
    for ray in rays:
        d.line(ray, fill=WHITE)
    for ring in (1, 2):
        for n, ray in enumerate(rays):
            if (n + ring) % 3:
                d.line([ray[ring], rays[(n + 1) % len(rays)][ring]], fill=(176, 196, 226))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=WHITE)
    return img


def shards(card, src, progress):
    """Break src into triangles that spin and fall off the card, the middle ones first."""
    rng = random.Random(5)
    size = 11
    for i in range(math.ceil(W / size)):
        for j in range(math.ceil(H / size)):
            left, top = i * size, j * size
            square = src.convert("RGBA").crop((left, top, left + size, top + size))  # clear past the edge
            corners = [(0, 0), (size - 1, 0), (size - 1, size - 1), (0, size - 1)]
            if (i + j) % 2:
                corners = corners[1:] + corners[:1]
            for half, triangle in enumerate((corners[:3], (corners[0], corners[2], corners[3]))):
                delay = math.hypot(left + 5 - 34, top + 5 - 16) / 70 + rng.random() * 0.15
                spin = rng.uniform(-60, 60)
                fall = max(0.0, (progress - delay) / max(0.1, 1 - delay))
                mask = Image.new("L", (size, size), 0)
                ImageDraw.Draw(mask).polygon(list(triangle), fill=255)
                piece = Image.new("RGBA", (size, size))
                piece.paste(square, (0, 0), mask)
                if fall > 0:
                    ImageDraw.Draw(piece).line([triangle[0], triangle[1 + half]], fill=(*WHITE, 255))  # a glassy edge
                    side = max(2, round(size * (1 - 0.65 * fall)))  # shrinking, so the card shows between them
                    piece = piece.resize((side, side), Image.NEAREST).rotate(spin * fall, resample=Image.NEAREST, expand=True)
                if fall < 0.85:
                    at = (round(left + (size - piece.width) / 2 + (left - 27) * fall * 1.3),
                          round(top + (size - piece.height) / 2 + (top - 11) * fall * 0.6 + 26 * fall * fall))
                    card.paste(piece, at, piece)


def rink(tick, lamp=False):
    """Dark ice, the crowd and the boards; `lamp` lights the goal lamp behind the net."""
    img = kit.canvas((14, 12, 24)); d = ImageDraw.Draw(img)
    for x in range(1, 52, 4):
        d.point((x, 1 + (x * 5 + tick // 3) % 4), fill=(104, 70, 40))
    d.rectangle([0, 6, W - 1, 8], fill=(112, 112, 128))
    d.rectangle([0, 9, W - 1, H - 1], fill=RINK_ICE)
    d.line([(26, 9), (22, H - 1)], fill=(120, 34, 48))
    d.line([(52, 9), (54, H - 1)], fill=(150, 40, 54))
    d.rectangle([58, 4, 60, 8], fill=(90, 20, 20))
    if lamp:
        for a in range(180, 361, 30):
            end = (59 + 11 * math.cos(math.radians(a)), 3 + 6 * math.sin(math.radians(a)))
            d.line([(59, 3), end], fill=(255, 80, 60))
        d.ellipse([56, 0, 62, 6], fill=(255, 40, 40))
        d.point((58, 2), fill=WHITE)
    return img, d


def net(d, bulge=0):
    for x in range(56, 63 + bulge, 2):
        d.line([(x, 14), (x, 25)], fill=NET)
    for y in range(14, 26, 3):
        d.line([(55, y), (min(W - 1, 61 + bulge), y)], fill=NET)
    d.line([(55, 26), (55, 13), (min(W - 1, 61 + bulge), 13)], fill=POST)
    d.line([(min(W - 1, 61 + bulge), 13), (min(W - 1, 61 + bulge), 26), (55, 26)], fill=POST)


def player(d, x, y, step, jersey=ORANGE, stick="carry", face=1):
    """A small skater, side view, skates on y. face 1 looks right. stick: carry, back (wound up) or through."""
    s = face
    trim, helmet = (ORANGE_LO, WHITE) if jersey == ORANGE else (FOE_HI, FOE_HELMET)
    stride = step % 2
    for hip, knee, foot in ((-s, -s * (2 + stride), -s * (3 + 2 * stride)), (s, s * (3 - stride), s * (2 - stride))):
        d.line([(x + hip, y - 6), (x + knee, y - 3)], fill=INK, width=2)
        d.line([(x + knee, y - 3), (x + foot, y - 1)], fill=trim)
        d.line([(x + foot - 1, y), (x + foot + 2 * s, y)], fill=STEEL)
    d.polygon([(x - s * 3, y - 6), (x + s, y - 5), (x + s * 4, y - 11), (x, y - 12)], fill=jersey)
    d.line([(x - s * 2, y - 8), (x + s, y - 7)], fill=WHITE)
    d.ellipse([x + s * 2 - 2, y - 16, x + s * 2 + 2, y - 12], fill=helmet)
    d.point((x + s * 3, y - 11), fill=SKIN)
    end = {"carry": (x + s * 8, y - 1), "back": (x - s * 8, y - 12), "through": (x + s * 10, y - 9)}[stick]
    d.line([(x + s * 3, y - 8), end], fill=WOOD)
    d.line([end, (end[0] + s * 2, end[1])], fill=WHITE)
    d.point((x + s * 3, y - 8), fill=INK)


def knocked_down(d, x, y, age):
    """The defender, `age` frames after the hit: off his feet, then flat on his back with his skates up."""
    if age < 2:  # tipping over in the air
        lift = 3 - age
        d.polygon([(x - 3, y - 8 - lift), (x + 1, y - 11 - lift), (x + 6, y - 5 - lift), (x + 2, y - 3 - lift)], fill=FOE)
        d.ellipse([x + 4, y - 6 - lift, x + 8, y - 2 - lift], fill=FOE_HELMET)
        for end in ((x - 9, y - 8 - lift), (x - 7, y - 13 - lift)):
            d.line([(x - 2, y - 8 - lift), end], fill=INK, width=2)
            d.line([(end[0], end[1] - 2), (end[0], end[1] + 1)], fill=STEEL)
        d.line([(x, y - 16 - age * 2), (x + 8, y - 13 - age * 2)], fill=WOOD)  # his stick flies
        return
    d.rectangle([x - 3, y - 4, x + 4, y - 1], fill=FOE)
    d.line([(x - 1, y - 4), (x - 1, y - 1)], fill=FOE_HI)
    d.ellipse([x + 4, y - 5, x + 8, y - 1], fill=FOE_HELMET)
    d.line([(x - 3, y - 3), (x - 7, y - 7)], fill=INK, width=2)
    d.line([(x - 3, y - 1), (x - 8, y - 3)], fill=INK, width=2)
    d.line([(x - 9, y - 9), (x - 6, y - 8)], fill=STEEL)
    d.line([(x - 10, y - 5), (x - 8, y - 2)], fill=STEEL)


def puck(d, x, y, trail=(0, 0)):
    """The puck, orange-ringed so it shows on dark ice; `trail` is its movement per frame, for speed lines."""
    if trail != (0, 0):
        d.line([(x - trail[0], y - trail[1]), (x, y)], fill=ORANGE_HI)
    d.rectangle([x - 1, y - 1, x + 1, y], fill=WHITE)
    d.point((x, y), fill=STEEL)


def impact(d, x, y, age):
    r = 5 + age * 3
    for k in range(8):
        a = k * math.pi / 4 + age * 0.4
        d.line([(x, y), (x + r * math.cos(a), y + r * 0.8 * math.sin(a))], fill=ORANGE_HI if k % 2 else WHITE)
    if age == 0:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=WHITE)


class Flyers(Team):
    name = "flyers"
    colors = Colors(primary=ORANGE, secondary=INK, outline=INK, highlight=ORANGE_HI)
    mode = "hit"
    two_lines = False

    def intro_frames(self, event):
        """The big hit for goal and win, the rush for the quick events.

        Params: event - the events.Event being drawn. Returns a list of frames. Raises nothing.
        Example: intro_frames(events.EVENTS["goal"]) is the big hit.
        """
        self.two_lines = len(event.lines) > 1
        return super().intro_frames(event)

    def two_line_colors(self, flash):
        """Orange letters, black while they flash, over a black shadow.

        Params: flash - true while the letters flash. Returns (fill, drop shadow). Raises nothing.
        Example: two_line_colors(False) gives orange on black.
        """
        return (INK, ORANGE_HI) if flash else (ORANGE, INK)

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W - 1, H - 1], fill=WHITE)
        if self.two_lines:  # the kit draws no foreground on these, so the line goes behind the words
            self._bottom_line(d, tick)

    def foreground(self, img, tick):
        self._bottom_line(ImageDraw.Draw(img), tick)

    def _bottom_line(self, d, tick):
        for x in range(W):
            d.point((x, H - 1), fill=ORANGE if (x - tick) % 8 < 4 else INK)

    # --- long intro: the big hit --------------------------------------------------------------------------------
    def intro(self):
        """The skater building speed, turning and hitting the glass, ending on the cracked pane.

        Params: none. Returns a list of frames. Raises nothing. Example: Flyers().intro().
        """
        self.mode = "hit"
        frames = []
        for i, x in enumerate((-7, -1, 5, 11, 18, 25, 32)):  # he builds up speed
            img, d = arena(i)
            for k in range(min(3, i)):
                length = 3 + i
                d.line([(x - 9 - length - k * 2, 13 + k * 6), (x - 9 - k * 2, 13 + k * 6)], fill=WHITE)
            side_skater(d, x, 28, i)
            frames.append(img)
        img, d = arena(7)  # digs in and turns, throwing snow
        front_hit(d, 36, 21, 0.5)
        for k in range(14):
            d.point((40 + k % 7 * 3, 30 - (k * 5) % 9), fill=WHITE)
        frames.append(img)
        for i, (s, cy) in enumerate(((0.65, 22), (0.85, 23), (1.1, 24), (1.45, 27), (1.85, 30))):  # barrels at us
            img, d = arena(i + 8)
            front_hit(d, 32, cy, s)
            frames.append(img)
        img, d = arena(13)
        front_hit(d, 32, 31, 2.1)
        img = Image.blend(img, kit.canvas(WHITE), 0.45)  # CRUNCH
        impact(ImageDraw.Draw(img), 34, 17, 4)
        frames.append(img)
        for shake in (2, -2, 1, 0):  # the glass shakes
            img, d = arena(14)
            front_hit(d, 32 + shake, 31, 1.95)
            frames.append(cracked(img, 34 + shake, 17))
        self._src = frames[-1]
        return frames

    # --- quick intro: hit, pass, shot ---------------------------------------------------------------------------
    def _frame(self, i):
        img, d = rink(i, lamp=i >= 15 and i % 2 == 1)
        net(d, bulge={15: 2, 16: 2}.get(i, 1 if i > 16 else 0))
        # the shooter (far lane), the passer (middle), the hitter (near lane)
        shooter_x = min(41, 14 + i * 3)
        passer_x = min(10, -11 + i * 3)
        hitter_x = min(24, -6 + i * 5)
        foe_x = 34
        player(d, shooter_x, 19, i, stick="back" if i in (11, 12) else "through" if i >= 13 else "carry")
        if i < 7:
            player(d, foe_x, 30, 0, FOE, face=-1)
        else:
            knocked_down(d, foe_x + min(8, (i - 6) * 3), 31, i - 7)
        player(d, passer_x, 25, i + 1, stick="through" if 8 <= i <= 10 else "carry")
        player(d, hitter_x, 31, i if i < 7 else 0)
        if i in (7, 8):  # WHAM
            impact(d, 31, 22, i - 7)
        # the puck: carried, passed, shot, in the net
        if i < 8:
            puck(d, passer_x + 10, 24)
        elif i <= 10:
            t = (i - 7) / 3
            end = 41 + 8  # the shooter's blade as the pass arrives
            puck(d, round(19 + (end - 19) * t), round(24 - 6 * t - 11 * math.sin(math.pi * t)), trail=(5, 0))
        elif i <= 12:
            puck(d, shooter_x + 8, 18)
        elif i <= 14:
            puck(d, *{13: (53, 19), 14: (58, 20)}[i], trail=(5, 1))
        else:
            puck(d, 60, 20)
        return img

    def quick_intro(self):
        """The rush: a hit, a pass and a shot into the net.

        Params: none. Returns a list of frames. Raises nothing. Example: Flyers().quick_intro().
        """
        self.mode = "rush"
        return [self._frame(i) for i in range(18)]

    def _burst(self, card, progress):
        r = progress * 74  # the card bursts out of the net
        cover = self._frame(17 + round(progress * 4))  # the lamp keeps flashing around it
        box = [59 - r, 19 - r * 0.65, 59 + r, 19 + r * 0.65]
        mask = Image.new("L", (W, H), 255)
        ImageDraw.Draw(mask).ellipse(box, fill=0)
        card.paste(cover, (0, 0), mask)
        if progress < 0.9:
            d = ImageDraw.Draw(card)
            d.ellipse(box, outline=ORANGE, width=2)

    def uncover(self, card, progress):
        """Draw what is left of the broken glass or the rink over the card.

        Params: card - the card frame, changed in place; progress - 0 to 1. Returns nothing. Raises nothing.
        Example: uncover(card, 0.5) leaves half the cover.
        """
        if self.mode == "rush":
            self._burst(card, progress)
        else:
            shards(card, self._src, progress)
