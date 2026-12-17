"""Ottawa Senators: an original Roman centurion, his red shield and his spear.

Long intro (goal, win): the centurion marches past the columns, halts and raises his shield, turns to face us and
drives it into the screen; the shield cracks and splits down the middle onto the card.
Quick intro (power play, penalty kill): the centurion draws the spear back and throws; a close-up of the spear flies
across and drags the card in from the left.
The spear is always drawn behind his head, so it never crosses the face.
"""

import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO = (204, 22, 40), (244, 68, 68), (104, 6, 22)
GOLD, GOLD_HI, GOLD_LO = (232, 176, 44), (255, 228, 128), (146, 98, 16)
STEEL, STEEL_HI, WHITE = (140, 148, 168), (222, 230, 244), (246, 246, 250)
SKIN, SKIN_LO, DARK, LIPS = (214, 150, 104), (136, 88, 62), (28, 10, 8), (140, 62, 48)
WOOD, WOOD_HI, LEATHER = (150, 94, 44), (204, 146, 78), (112, 60, 30)
NIGHT, SAND = (14, 6, 18), (84, 58, 38)

# The centurion's heads as pixel maps; a space is see-through.
INK = {"R": RED, "r": RED_HI, "d": RED_LO, "G": GOLD, "H": GOLD_HI, "g": GOLD_LO, "S": SKIN, "s": SKIN_LO,
       "K": DARK, "m": LIPS}
PROFILE = (  # facing right; the face is (7, 7)
    "    rrrrr    ",
    "  rrRRRRRrr  ",
    " rRRRRRRRRRr ",
    " RRd gggg dR ",
    " Rd GHHHGG   ",
    "   GHHGGGGG  ",
    "   GGggggggg ",
    "   GGgSKSS   ",
    "   GGSgSSSS  ",
    "   Gg sSmm   ",
    "   g  sSS    ",
    "    RRRR     ",
)
FACING = (  # facing us
    "    rrrrrrr    ",
    "  rrRRRRRRRrr  ",
    " rRRRRRRRRRRRr ",
    " RRd ggggg dRR ",
    " Rd GHHHHGG dR ",
    "    HHGGGGG    ",
    "   gggggHgggg  ",
    "   GSSSGHGSSSG ",
    "   GSKSGHGSKSG ",
    "   GgSSSSSSSgG ",
    "    g sSmmSs g ",
    "       sSSs    ",
    "     RRRRRRR   ",
)
# Hip to knee to ankle for each leg, as x offsets from the hip, over a four-step march.
STRIDE = (
    ((3, 5), (-2, -5)),
    ((2, 1), (1, -3)),
    ((-2, -5), (3, 5)),
    ((1, -3), (2, 1)),
)
STAND = ((-2, -3), (3, 4))


def sprite(img, rows, x, y):
    """Stamp a pixel map with its top left corner at (x, y)."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != " " and 0 <= x + i < W and 0 <= y + j < H:
                img.putpixel((x + i, y + j), INK[ch])


def arena(scroll=0):
    """A night arena: marble columns under a beam, and a sand floor. `scroll` slides the columns."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    for x in range(-(scroll % 18), W + 9, 18):
        d.rectangle([x + 2, 5, x + 6, 26], fill=(48, 38, 56))
        d.line([(x + 2, 5), (x + 2, 26)], fill=(72, 58, 80))
        d.line([(x + 4, 6), (x + 4, 26)], fill=(32, 24, 40))
        d.rectangle([x, 3, x + 8, 4], fill=(76, 62, 84))
        d.rectangle([x + 1, 27, x + 7, 27], fill=(72, 58, 80))
    d.line([(0, 1), (W, 1)], fill=(56, 44, 62))
    d.rectangle([0, 28, W - 1, H - 1], fill=SAND)
    for x in range(-(scroll % 9), W, 9):
        d.point((x + 3, 29), fill=(116, 84, 54))
        d.point((x + 7, 31), fill=(58, 40, 28))
    return img


def spear(d, x0, y0, x1, y1):
    """A spear from butt (x0, y0) to tip (x1, y1), with a leaf-shaped steel point."""
    length = max(1.0, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length

    def at(back, side=0.0):
        return (x1 - ux * back - uy * side, y1 - uy * back + ux * side)

    d.line([(x0, y0), at(5)], fill=WOOD_HI)
    d.polygon([at(0), at(3, 1.4), at(6), at(3, -1.4)], fill=STEEL_HI)
    d.line([at(6), at(7)], fill=GOLD_HI)


def leg(d, hip, pose, skin, greave):
    """One leg from the hip, ending in a sandal on the ground."""
    knee_dx, foot_dx = pose
    knee, ankle = (hip + knee_dx, 26), (hip + foot_dx, 29)
    d.line([(hip, 22), knee], fill=skin, width=2)
    d.line([knee, ankle], fill=greave, width=2)
    d.line([(ankle[0] - 1, 30), (ankle[0] + 2, 30)], fill=LEATHER)


def body(d, x, flutter=0):
    """Cape, cuirass and leather strips, seen side on and facing right; x is the middle of the chest."""
    d.polygon([(x - 2, 12), (x - 6, 14), (x - 10 - flutter, 25), (x - 6, 24), (x - 5 - flutter, 27), (x - 1, 20)],
              fill=RED_LO)
    d.line([(x - 4, 15), (x - 8 - flutter, 24)], fill=RED)
    d.polygon([(x - 3, 12), (x + 3, 12), (x + 4, 15), (x + 3, 20), (x - 3, 20), (x - 4, 16)], fill=GOLD)
    d.line([(x + 3, 13), (x + 3, 16)], fill=GOLD_HI)  # light on the chest
    d.line([(x - 1, 17), (x + 3, 17)], fill=GOLD_LO)
    d.line([(x - 3, 20), (x + 3, 20)], fill=LEATHER)  # belt
    for k in range(x - 3, x + 4, 2):
        d.line([(k, 21), (k, 24)], fill=RED)
        d.point((k, 24), fill=GOLD_LO)


def shield(d, x, y, w, h):
    """A tall curved legion shield centred at (x, y): red, gold rim, a boss and four gold bolts."""
    left, right, top, bottom = x - w / 2, x + w / 2, y - h / 2, y + h / 2
    cut = max(1.0, w * 0.14)
    outline = [(left + cut, top), (right - cut, top), (right, top + cut), (right, bottom - cut),
               (right - cut, bottom), (left + cut, bottom), (left, bottom - cut), (left, top + cut)]
    d.polygon(outline, fill=RED, outline=GOLD)
    d.rectangle([left + 1, top + cut, left + max(1, w * 0.18), bottom - cut], fill=RED_LO)  # the curve, in shadow
    d.line([(right - 2, top + cut), (right - 2, bottom - cut)], fill=RED_HI)
    if w >= 18:
        d.rectangle([left + 3, top + 3, right - 3, bottom - 3], outline=GOLD_LO)
    r = max(1.0, w * 0.13)
    thick = max(1, round(w / 18))
    for side in (-1, 1):
        for up in (-1, 1):
            elbow = (x + side * w * 0.2, y + up * h * 0.1)
            d.line([(x, y), elbow, (x + side * w * 0.16, y + up * h * 0.2),
                    (x + side * w * 0.32, y + up * h * 0.32)], fill=GOLD, width=thick)
    d.line([(x, top + 2), (x, y - r)], fill=GOLD_LO)
    d.line([(x, y + r), (x, bottom - 2)], fill=GOLD_LO)
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=GOLD_HI)
    d.point((x - r * 0.35, y - r * 0.35), fill=WHITE)


class Senators(Team):
    name = "senators"
    colors = Colors(primary=RED, secondary=RED_HI, outline=GOLD, highlight=WHITE)
    mode = "charge"

    # --- Card styling ----------------------------------------------------------------------------

    def two_line_colors(self, flash):
        """Red letters, gold while they flash, on a dark red shadow."""
        return (GOLD_HI if flash else RED_HI), RED_LO

    def background(self, img, tick):
        """Embers rising behind the letters, over the base of the border."""
        d = ImageDraw.Draw(img)
        rng = random.Random(7)
        for k in range(16):
            x = (rng.randrange(W) + ((tick + k) // 4) % 2) % W
            y = (rng.randrange(H) - tick * (1 + k % 2) // 2) % H
            d.point((x, y), fill=GOLD_LO if k % 3 else RED)
        self._border(d, tick, H - 1)

    def foreground(self, img, tick):
        """A red and gold Greek key border running along the bottom."""
        d = ImageDraw.Draw(img)
        self._border(d, tick, H - 1)
        for x in range(W):
            if (x + tick // 2) % 6 in (0, 3):
                d.point((x, H - 2), fill=GOLD)

    def _border(self, d, tick, y):
        for x in range(W):
            d.point((x, y), fill=GOLD if (x + tick // 2) % 6 < 4 else RED)

    # --- Long intro: the centurion's charge ------------------------------------------------------

    def intro(self):
        """He marches in, halts, raises the shield, turns and drives it into the screen."""
        self.mode = "charge"
        frames = [self._side(-10 + i * 3, step=i, scroll=i) for i in range(13)]  # he marches in
        frames += [self._side(26, scroll=13) for _ in range(3)]  # halts
        frames += [self._side(26, raised=r, scroll=13) for r in (2, 4, 5, 5, 5)]  # raises the shield
        frames += [self._turn(), self._turn()]
        frames += [self._front(s) for s in (1.0, 1.0, 1.0, 1.0)]  # facing us
        frames += [self._front(s) for s in (0.9, 1.25, 1.8, 2.6, 3.8)]  # braces, then drives it at us
        hit = self._front(4.45)
        frames.append(Image.blend(hit, kit.canvas(WHITE), 0.75))  # CLANG
        for dx, dy in ((3, -2), (-3, 1), (2, 1), (-1, -1), (0, 0)):
            frames.append(self._front(4.45, dx, dy))
        cracked = frames[-1].copy()
        self._crack(ImageDraw.Draw(cracked), 0.55)
        frames.append(cracked)
        cracked = frames[-1].copy()
        self._crack(ImageDraw.Draw(cracked), 1.0)
        frames += [cracked, cracked]
        self._shield = cracked
        return frames

    def _side(self, x, step=None, raised=0, scroll=0):
        """The centurion in profile, chest at x: marching if `step` is given, else standing."""
        img = arena(scroll)
        d = ImageDraw.Draw(img)
        bob = 0 if step is None or step % 2 == 0 else -1
        near, far = STAND if step is None else STRIDE[step % 4]
        spear(d, x - 6, 28 + bob, x - 6, 0 + bob)  # carried upright, behind him
        leg(d, x - 1, far, SKIN_LO, GOLD_LO)
        leg(d, x + 1, near, SKIN, GOLD)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        body(ld, x, flutter=0 if step is None else step % 2)
        img.paste(layer, (0, bob), layer)
        sprite(img, PROFILE, x - 6, 1 + bob)
        d.line([(x - 2, 14 + bob), (x - 6, 18 + bob)], fill=SKIN, width=2)  # spear arm
        d.line([(x + 1, 14 + bob), (x + 8, 18 - raised + bob)], fill=SKIN, width=2)  # shield arm
        shield(d, x + 10, 20 - raised + bob, 8, 16)
        return img

    def _turn(self):
        """Half way round, the shield swinging across in front of him."""
        img = arena(13)
        d = ImageDraw.Draw(img)
        leg(d, 28, (-2, -3), SKIN, GOLD)
        leg(d, 35, (2, 3), SKIN, GOLD)
        sprite(img, FACING, 25, 1)
        shield(d, 34, 19, 12, 17)
        return img

    def _front(self, s, dx=0, dy=0):
        """Facing us behind the shield, which is `s` times its resting size as he drives it closer."""
        img = arena(13)
        d = ImageDraw.Draw(img)
        w, h = 14 * s, 17 * s
        cx, cy = 32 + dx, 20 + dy
        top = round(cy - h / 2)
        if s <= 1.8:
            spread = round(2 + 2 * s)
            leg(d, cx - spread, (-1, -2), SKIN, GOLD)
            leg(d, cx + spread, (1, 2), SKIN, GOLD)
            d.polygon([(cx - 8, 14), (cx - 13, 27), (cx - 7, 25)], fill=RED_LO)  # cape
            d.polygon([(cx + 8, 14), (cx + 13, 27), (cx + 7, 25)], fill=RED_LO)
            d.rectangle([cx - 9, top + 1, cx + 9, top + 4], fill=GOLD)  # shoulders
            sprite(img, FACING, cx - 8, top - 11)
        shield(d, cx, cy, w, h)
        return img

    def _crack(self, d, reach):
        """A bright jagged split down the middle of the shield, `reach` of the way."""
        points = [(32, 0), (30, 5), (34, 9), (31, 14), (33, 19), (30, 24), (32, 31)]
        shown = points[: max(2, round(reach * len(points)))]
        d.line(shown, fill=DARK, width=3)
        d.line(shown, fill=GOLD_HI)

    def _split(self, card, progress):
        """The two halves of the shield pull apart over the card."""
        gap = round(progress * 33)
        for x0, x1, dx in ((0, 32, -gap), (32, W, gap)):
            card.paste(self._shield.crop((x0, 0, x1, H)), (x0 + dx, 0))
        if progress < 1:
            d = ImageDraw.Draw(card)
            d.line([(31 - gap, 0), (31 - gap, H)], fill=GOLD_HI)
            d.line([(32 + gap, 0), (32 + gap, H)], fill=GOLD_HI)

    # --- Quick intro: the spear throw ------------------------------------------------------------

    def quick_intro(self):
        """He draws back and throws from the middle of the panel, then the spear crosses up close."""
        self.mode = "throw"
        frames = [self._stance(p) for p in (0.0, 0.0, 0.35, 0.7, 1.0, 1.0, 1.0, 1.0)]  # draws it back
        frames += [self._thrown(g) for g in (0, 9, 24)]
        frames += [self._close(tip, i) for i, tip in enumerate((24, 36, 46))]
        return frames

    def _stance(self, pull):
        """Standing in the middle; `pull` 0..1 draws the spear back, always behind his head."""
        img = arena()
        d = ImageDraw.Draw(img)
        x = 30 - round(2 * pull)
        hx, hy = x - 7 - round(7 * pull), 7 - round(pull)  # the throwing hand, level with the helmet
        spear(d, hx - 11, hy + 1, hx + 29, hy - 2)
        leg(d, x - 2, (-4, -8), SKIN_LO, GOLD_LO)
        leg(d, x + 2, (5, 7), SKIN, GOLD)
        body(d, x, flutter=round(pull))
        d.line([(x - 2, 14), (x - 6, 16), (hx, hy)], fill=SKIN, width=2)
        d.rectangle([hx - 1, hy - 1, hx + 1, hy + 1], fill=SKIN)  # his fist on the shaft
        sprite(img, PROFILE, x - 6, 1)
        d.line([(x + 1, 15), (x + 9, 18)], fill=SKIN, width=2)
        shield(d, x + 12, 21, 8, 15)
        return img

    def _thrown(self, gone):
        """The arm follows through and the spear is `gone` pixels on its way."""
        img = arena()
        d = ImageDraw.Draw(img)
        x = 33
        spear(d, x - 4 + gone, 7, x + 28 + gone, 4)
        if gone:
            for dy in (-2, 3):
                d.line([(x + gone - 16, 7 + dy), (x + gone - 6, 6 + dy)], fill=(130, 108, 140))
        leg(d, x - 3, (-5, -10), SKIN_LO, GOLD_LO)
        leg(d, x + 2, (6, 6), SKIN, GOLD)
        body(d, x, flutter=2)
        sprite(img, PROFILE, x - 6, 2)
        d.line([(x + 1, 14), (x + 8, 13), (x + 13, 10)], fill=SKIN, width=2)
        shield(d, x - 7, 22, 6, 13)  # swung back as he lunges
        return img

    def _close(self, tip, tick):
        """The spear filling the panel, flying right with its point at x = tip."""
        img = kit.canvas(NIGHT)
        d = ImageDraw.Draw(img)
        self._streaks(d, tick)
        self._spear_close(d, tip)
        return img

    def _streaks(self, d, tick):
        rng = random.Random(5)
        for _ in range(14):
            x, y, length = rng.randrange(W), rng.randrange(H), 5 + rng.randrange(9)
            x = (x - tick * 13) % (W + length) - length
            d.line([(x, y), (x + length, y)], fill=(92, 70, 104))

    def _spear_close(self, d, tip):
        d.rectangle([tip - 70, 14, tip - 20, 17], fill=WOOD)
        d.line([(tip - 70, 14), (tip - 20, 14)], fill=WOOD_HI)
        d.line([(tip - 70, 17), (tip - 20, 17)], fill=LEATHER)
        d.rectangle([tip - 70, 12, tip - 66, 19], fill=GOLD)  # butt cap
        d.rectangle([tip - 30, 13, tip - 26, 18], fill=RED)  # binding and tassel
        d.line([(tip - 29, 19), (tip - 36, 23)], fill=RED, width=2)
        d.line([(tip - 27, 19), (tip - 31, 25)], fill=RED_HI)
        d.rectangle([tip - 22, 12, tip - 18, 19], fill=GOLD)  # socket
        d.line([(tip - 22, 12), (tip - 18, 12)], fill=GOLD_HI)
        d.polygon([(tip - 17, 14), (tip - 12, 8), (tip, 16), (tip - 12, 24), (tip - 17, 17)], fill=STEEL)
        d.polygon([(tip - 17, 14), (tip - 12, 8), (tip, 16), (tip - 17, 16)], fill=STEEL_HI)
        d.line([(tip - 17, 16), (tip, 16)], fill=WHITE)

    def _drag(self, card, progress):
        """The spear flies off to the right, towing the card in from the left behind its butt."""
        tip = round(46 + progress * 90)
        edge = tip - 70  # the butt of the spear, and the card's right edge
        whole = card.copy()
        card.paste(NIGHT, (0, 0, W, H))
        d = ImageDraw.Draw(card)
        self._streaks(d, 3 + round(progress * 6))
        if edge > 0:
            card.paste(whole, (min(0, edge - W), 0))
        if edge < W:
            d.line([(edge, 0), (edge, H)], fill=GOLD)
            self._spear_close(d, tip)

    def uncover_frames(self, event):
        """Give the spear long enough to pull the card across."""
        return 7 if event.quick else event.uncover

    def uncover(self, card, progress):
        """Split the shield apart, or let the spear drag the card in."""
        if self.mode == "throw":
            self._drag(card, progress)
        else:
            self._split(card, progress)
