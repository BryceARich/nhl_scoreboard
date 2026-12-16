"""Winnipeg Jets: a fighter-jet flyby over a snowy prairie night, and a three-jet formation."""
import math
import random
from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

SKY, GROUND, SNOW = (3, 14, 38), (20, 34, 62), (150, 170, 205)
AVIATOR, SILVER, WHITE, RED = (25, 105, 205), (176, 182, 192), (238, 244, 255), (200, 28, 52)
JET, JET_EDGE, CANOPY = (54, 64, 84), (130, 142, 165), (120, 170, 230)
AURORA, TRAIL_DIM = (30, 120, 110), (200, 215, 240)
ELEVATOR, ELEVATOR_HI = (10, 16, 30), (46, 60, 92)
HORIZON = 24


def make_jet():
    """A fighter jet in side view, nose to the right, on a 20x10 transparent sprite."""
    img = Image.new("RGBA", (20, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(1, 5), (5, 3), (14, 3), (19, 5), (13, 7), (1, 7)], fill=JET)  # fuselage, pointed nose
    d.line([(5, 3), (14, 3)], fill=JET_EDGE)
    d.polygon([(2, 5), (1, 0), (5, 3)], fill=JET)  # tail fin
    d.line([(1, 0), (2, 3)], fill=RED)  # red stripe on the fin
    d.polygon([(7, 6), (4, 9), (13, 6)], fill=(70, 82, 104))  # wing
    d.rectangle([13, 3, 15, 4], fill=CANOPY)  # canopy
    return img


JET_SPRITE = make_jet()


def draw_jet(img, cx, cy, scale, tick):
    """Paste the jet centered at (cx, cy), `scale` times larger, with an afterburner glow behind it."""
    w, h = round(20 * scale), round(10 * scale)
    sprite = JET_SPRITE.resize((w, h), Image.NEAREST)
    d = ImageDraw.Draw(img)
    fl = round((3 + tick % 2 * 2) * scale)
    y = cy + round(0.5 * scale)
    d.rectangle([cx - w // 2 - fl, y - 1, cx - w // 2, y + round(scale * 0.8)], fill=(255, 150, 40))
    d.rectangle([cx - w // 2 - fl // 2, y, cx - w // 2, y + round(scale * 0.4)], fill=(255, 235, 170))
    img.paste(sprite, (cx - w // 2, cy - h // 2), sprite)


def contrail(d, x0, y, x1, spread=0.0, tick=0):
    """A white trail from x0 to x1 at height y, widening behind the jet by `spread`."""
    for x in range(max(0, x0), min(W, x1)):
        h = 0.5 + spread * (x1 - x) / 40.0
        d.line([(x, round(y - h)), (x, round(y + h))], fill=WHITE if (x + tick) % 7 else TRAIL_DIM)


class Jets(Team):
    name = "jets"
    colors = Colors(primary=AVIATOR, secondary=(123, 154, 204), outline=SILVER, highlight=(210, 225, 245))

    def __init__(self):
        self.rng = random.Random(31)
        self.flakes = [(self.rng.randrange(W), self.rng.randrange(H)) for _ in range(14)]

    # --- the scene -----------------------------------------------------------------------------
    def _elevator(self, d):
        """A grain elevator: a tall house with a roof, annexes at its foot and a lit window."""
        d.rectangle([44, 9, 50, HORIZON - 1], fill=ELEVATOR)  # the house
        d.polygon([(44, 9), (47, 5), (50, 9)], fill=ELEVATOR)  # its peaked roof
        d.rectangle([40, 15, 43, HORIZON - 1], fill=ELEVATOR)  # annex bins either side
        d.rectangle([51, 15, 55, HORIZON - 1], fill=ELEVATOR)
        d.line([(40, 15), (43, 15)], fill=ELEVATOR_HI)
        d.line([(51, 15), (55, 15)], fill=ELEVATOR_HI)
        d.line([(45, 9), (49, 9)], fill=ELEVATOR_HI)
        d.point((47, 13), fill=(200, 160, 70))

    def _night(self, tick):
        img = kit.canvas(SKY)
        d = ImageDraw.Draw(img)
        for x in range(W):  # a faint band of northern lights
            y = 6 + round(3 * math.sin(x * 0.13 + tick * 0.25))
            d.point((x, y), fill=AURORA)
            d.point((x, y + 1), fill=(16, 70, 78))
        for i, (x, y) in enumerate([(4, 3), (13, 9), (24, 2), (40, 2), (55, 3), (60, 11), (33, 12)]):
            d.point((x, y), fill=(90, 100, 135) if (tick + i) % 6 else (225, 235, 255))
        d.rectangle([0, HORIZON, W - 1, H - 1], fill=GROUND)  # snowy prairie
        for x in range(W):
            d.point((x, HORIZON), fill=SNOW)
        self._elevator(d)
        for x, y in [(8, 26), (15, 27), (20, 26)]:  # farm lights
            d.point((x, y), fill=(200, 160, 70))
        return img, d

    # --- intros --------------------------------------------------------------------------------
    def intro(self):
        """A calm night, then a fighter jet screams across, growing larger, and the sky whitens."""
        frames = []
        for i in range(6):  # a calm night, a speck far off
            f, d = self._night(i)
            if i > 2:
                d.point((60 - (i - 3) * 3, 8), fill=(255, 150, 40))
            frames.append(f)
        steps = 10
        for i in range(steps):  # the flyby, nearer and larger as it crosses
            t = (i + 1) / steps
            f, d = self._night(i + 6)
            jx = round(-6 + 82 * t**1.1)
            scale = 0.6 + 1.9 * t
            jy = round(7 + 5 * t)
            contrail(d, 0, jy + 1, jx - round(10 * scale), spread=0.4 + 1.2 * t, tick=i)
            draw_jet(f, jx, jy, scale, i)
            frames.append(f)
        for i in range(4):  # a flash ring blooms from where it was
            f, d = self._night(i + 16)
            contrail(d, 0, 13, W, spread=1.6 + i, tick=i)
            r = 6 + 14 * (i + 1)
            d.ellipse([60 - r, 13 - r, 60 + r, 13 + r], outline=WHITE, width=2 + i)
            frames.append(Image.blend(f, kit.canvas(WHITE), 0.2 + 0.25 * i))
        return frames + [kit.canvas(WHITE)] * 2

    def quick_intro(self):
        """Three jets in a V sweep across, each with its own widening contrail."""
        frames = []
        for i in range(9):
            f = kit.canvas()
            d = ImageDraw.Draw(f)
            lead = -8 + 100 * (i + 1) / 9
            for k, (dx, y) in enumerate([(0, 16), (-17, 5), (-17, 27)]):
                jx = round(lead + dx)
                for x in range(0, min(W, jx - 6)):
                    h = 0.5 + (jx - 6 - x) * 0.45
                    d.line([(x, round(y - h)), (x, round(y + h))], fill=WHITE if (x + i + k) % 6 else TRAIL_DIM)
            for k, (dx, y) in enumerate([(-17, 5), (-17, 27), (0, 16)]):  # wingmen first, leader in front
                draw_jet(f, round(lead + dx), y, 1.0 if k < 2 else 1.3, i)
            frames.append(f)
        return frames + [kit.canvas(WHITE)]

    def uncover(self, card, progress):
        """The white-out thins into streaks, then the card."""
        layer = Image.blend(card.copy(), kit.canvas(WHITE), max(0.0, 1 - progress * 1.15))
        d = ImageDraw.Draw(layer)
        if progress < 0.7:
            for k in range(3):
                y = 6 + k * 10 + round(2 * math.sin(progress * 8 + k))
                d.line([(0, y), (round(W * (1 - progress)), y)], fill=WHITE)
        card.paste(layer)

    # --- card ----------------------------------------------------------------------------------
    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for x, y in self.flakes:
            d.point(((x + tick // 2) % W, (y + tick) % H), fill=(70, 92, 140))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)  # a runway: blinking edge lights
        d.line([(0, H - 1), (W - 1, H - 1)], fill=(24, 38, 66))
        for x in range(1, W, 4):
            on = (x // 4 + tick // 2) % 3
            d.point((x, H - 1), fill=RED if on == 0 else WHITE if on == 1 else (60, 76, 110))
            d.point((x, H - 2), fill=(30, 44, 72))
