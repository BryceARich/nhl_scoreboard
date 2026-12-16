"""Boston Bruins: an original brown bear, on a gold card with black letters.

Long intro (goal, win): the bear lumbers in among moonlit pines, rears up on its hind legs, roars into
our faces and swipes, and its claws rip three gashes open onto the card.
Quick intro (power play, penalty kill): a bear's head lunges up out of the dark and roars, and the view
goes into its mouth, past the fangs, to the card.
"""

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

GOLD, GOLD_HI, GOLD_LO = (255, 184, 28), (255, 214, 96), (206, 142, 16)
INK, BROWN, WHITE = (12, 8, 6), (108, 66, 0), (246, 246, 250)
FUR, FUR_HI, FUR_LO, MUZZLE = (134, 80, 36), (178, 114, 58), (84, 48, 22), (214, 170, 116)
MOUTH, TONGUE = (90, 10, 16), (216, 66, 80)
SKY, PINE, GROUND, MOON = (10, 12, 24), (16, 36, 34), (48, 38, 24), (200, 200, 176)
# Where the three gashes cross the middle of the panel; each leans 10 px right at the top, left at the bottom.
GASHES = (12, 32, 52)


def bear_head(d, cx, cy, s=1.0, roar=0.0):
    """A bear's face head-on; s 1.0 is about 24 px wide. `roar` 0..1 opens the jaws."""

    def oval(x0, y0, x1, y1, fill):
        d.ellipse([cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s], fill=fill)

    def at(*points):
        return [(cx + x * s, cy + y * s) for x, y in points]

    for side in (-1, 1):  # round ears
        oval(side * 9 - 4.5, -13, side * 9 + 4.5, -4, FUR)
        oval(side * 9 - 2, -11, side * 9 + 2, -6, FUR_LO)
    drop = 6 * roar
    oval(-12, -10, 12, 9 + drop * 0.6, FUR)
    oval(-9, -8, 9, -1, FUR_HI)
    for side in (-1, 1):
        d.line(at((side * 7.5, -6), (side * 2.5, -3)), fill=INK, width=max(1, round(1.4 * s)))  # scowl
        eye = cx + side * 4.5 * s
        d.rectangle([eye - 0.7 * s, cy - 3 * s, eye + 0.7 * s, cy - 1.4 * s], fill=GOLD)
    oval(-7, -1, 7, 7, MUZZLE)
    oval(-3, -0.5, 3, 3, INK)  # nose
    if roar > 0.15:
        oval(-7, 4, 7, 6 + drop * 1.6, MOUTH)
        oval(-3.5, 5 + drop * 0.9, 3.5, 5.5 + drop * 1.5, TONGUE)
        low = drop * 1.5
        for side in (-1, 1):  # fangs
            d.polygon(at((side * 5.5, 4), (side * 3.5, 4), (side * 4.5, 7.5)), fill=WHITE)
            d.polygon(at((side * 4.5, 5.5 + low), (side * 2.5, 5.5 + low), (side * 3.5, 2.5 + low)), fill=WHITE)
    else:
        d.line(at((0, 3), (0, 5)), fill=INK)
        d.line(at((-3, 5.5), (0, 5), (3, 5.5)), fill=INK)


def bear_walk(d, x, step, y=29):
    """The bear on all fours in profile, facing right, feet on y; `step` picks the stride."""
    stride = (3, 1, -3, -1)[step % 4]
    lift = step % 2  # the body rolls as it lumbers
    for hip, swing, color in ((-7, -stride, FUR_LO), (8, stride, FUR_LO), (-11, stride, FUR), (4, -stride, FUR)):
        foot = x + hip + swing
        d.line([(x + hip, y - 9), (foot, y - 2)], fill=color, width=4)
        d.rectangle([foot - 1, y - 2, foot + 3, y - 1], fill=color)
    y -= lift
    d.ellipse([x - 16, y - 18, x + 1, y - 5], fill=FUR)  # rump
    d.ellipse([x - 18, y - 16, x - 13, y - 12], fill=FUR)  # tail
    d.ellipse([x - 5, y - 21, x + 11, y - 5], fill=FUR)  # shoulder hump
    d.rectangle([x - 8, y - 16, x + 3, y - 6], fill=FUR)
    d.arc([x - 5, y - 21, x + 11, y - 5], 200, 310, fill=FUR_HI)  # moonlight on its back
    d.arc([x - 16, y - 18, x + 1, y - 5], 190, 290, fill=FUR_HI)
    d.ellipse([x + 8, y - 21, x + 13, y - 16], fill=FUR, outline=FUR_HI)  # round ear
    d.ellipse([x + 7, y - 18, x + 19, y - 6], fill=FUR)  # head, carried low
    d.arc([x + 7, y - 18, x + 19, y - 6], 150, 340, fill=FUR_HI)
    d.ellipse([x + 14, y - 13, x + 21, y - 7], fill=MUZZLE)  # blunt muzzle
    d.rectangle([x + 20, y - 12, x + 21, y - 10], fill=INK)  # nose
    d.rectangle([x + 14, y - 15, x + 15, y - 14], fill=INK)  # eye


def bear_front(d, rise, cx=32):
    """The bear facing us; `rise` goes from 0 (on all fours) to 1 (standing on its hind legs)."""
    top = 14 - 14 * rise
    shoulders = top + 9 + 2 * rise
    wide = 16 - 4 * rise
    for side in (-1, 1):  # hind legs
        d.ellipse([cx + side * 9 - 6, 21, cx + side * 9 + 6, 33], fill=FUR_LO)
        d.ellipse([cx + side * 11 - 4, 28, cx + side * 11 + 4, 33], fill=FUR)
    d.ellipse([cx - wide, shoulders, cx + wide, 32], fill=FUR)  # body
    d.arc([cx - wide, shoulders, cx + wide, 32], 180, 250, fill=FUR_HI)
    d.arc([cx - wide, shoulders, cx + wide, 32], 290, 360, fill=FUR_HI)
    if shoulders < 20:
        d.ellipse([cx - 6, shoulders + 7, cx + 6, 29], fill=FUR_HI)  # chest, once it shows
    for side in (-1, 1):  # forelegs: planted, then held out with claws
        elbow = (cx + side * (wide + 2 * rise), shoulders + 8)
        hand = (cx + side * (8 + 11 * rise), 30 - 9 * rise)
        d.line([(cx + side * (wide - 4), shoulders + 4), elbow, hand], fill=FUR_LO, width=5, joint="curve")
        hx, hy = hand
        d.ellipse([hx - 3, hy - 3, hx + 3, hy + 2], fill=FUR)
        for k in (-2, 0, 2):
            d.line([(hx + k, hy + 2), (hx + k, hy + 3)], fill=WHITE)
    bear_head(d, cx, top + 9, 0.7)


def paw(d, x, y):
    """A raised foreleg reaching in from the upper right, palm at (x, y), claws down and left."""
    d.line([(x + 30, y - 12), (x + 4, y - 1)], fill=FUR_LO, width=11)
    d.ellipse([x - 8, y - 7, x + 8, y + 7], fill=FUR, outline=FUR_HI)
    d.ellipse([x - 3, y - 2, x + 4, y + 4], fill=FUR_LO)  # pad
    for root_x, root_y in ((x - 7, y), (x - 4, y + 5), (x + 2, y + 7)):
        d.polygon([(root_x - 1, root_y - 1), (root_x + 2, root_y + 1), (root_x - 5, root_y + 7)], fill=WHITE)


def woods(tick):
    """Pines under a moon."""
    img = kit.canvas(SKY)
    d = ImageDraw.Draw(img)
    for x in range(2, W, 9):
        tip = 6 + (x * 3) % 7
        d.polygon([(x - 5, 28), (x, tip), (x + 5, 28)], fill=PINE)
    d.ellipse([50, 2, 58, 10], fill=MOON)
    d.rectangle([0, 28, W - 1, H - 1], fill=GROUND)
    for x in range(tick % 2, W, 7):
        d.point((x, 29 + x % 3), fill=PINE)
    return img, d


def claw_marks(d, reach):
    """The three claw streaks, drawn `reach` (0..1) of the way from top right to bottom left."""
    for mid in GASHES:
        end = (mid + 11 - 22 * reach, -2 + 35 * reach)
        d.line([(mid + 11, -2), end], fill=GOLD_HI, width=3)
        d.line([(mid + 11, -2), end], fill=WHITE, width=1)


def gashes(card, src, progress):
    """The claw streaks on `src` tear open, wider with `progress`, onto `card`."""
    width = progress * 48
    mask = Image.new("L", (W, H), 255)
    m = ImageDraw.Draw(mask)
    sides = []
    for mid in GASHES:
        half = max(0.8, width * (1 if mid == 32 else 0.75) / 2)
        top, bottom = (mid + 11, -3), (mid - 11, 34)
        left = [top, (mid + 5 - half, 7), (mid - 1 - half, 17), (mid - 5 - half, 25), bottom]
        right = [(mid - 5 + half, 27), (mid + 1 + half, 15), (mid + 5 + half, 5)]
        m.polygon(left + right, fill=0)
        sides += [left, [bottom] + right + [top]]
    cover = src.copy()
    if progress < 0.9:  # torn edges, kept only where the cover is left
        d = ImageDraw.Draw(cover)
        for side in sides:
            d.line(side, fill=WHITE, width=3)
    card.paste(cover, (0, 0), mask)


class Bruins(Team):
    """The Bruins' art; see the module docstring."""

    name = "bruins"
    colors = Colors(primary=INK, secondary=BROWN, outline=GOLD_LO, highlight=GOLD_HI)
    # Two-line and 1-UP cards: `highlight` is the letter color there and `outline` the flash, so both are dark.
    quick_colors = Colors(primary=INK, secondary=BROWN, outline=BROWN, highlight=INK)
    mode = "claw"

    def background(self, img, tick):
        """The gold card."""
        ImageDraw.Draw(img).rectangle([0, 0, W - 1, H - 1], fill=GOLD)

    def foreground(self, img, tick):
        """A dashed black and white line marching along the bottom."""
        d = ImageDraw.Draw(img)
        for x in range(W):
            d.point((x, H - 1), fill=INK if (x + tick * 2) % 8 < 4 else WHITE)

    def sparkle(self, img, tick, x0, x1, y0, y1):
        """White twinkles: the letter highlight is black on the 1-UP card and would look like dirt."""
        d = ImageDraw.Draw(img)
        for n in range(6):
            x = x0 + (n * 17 + tick // 2 * 11) % (x1 - x0)
            y = y0 + (n * 7 + tick // 2 * 5) % (y1 - y0)
            d.line([(x - 1, y), (x + 1, y)], fill=WHITE)
            d.line([(x, y - 1), (x, y + 1)], fill=WHITE)

    def intro(self):
        """Lumber in, rear up, roar and swipe."""
        self.mode = "claw"
        self.colors = Bruins.colors
        frames = []
        for i in range(10):  # it lumbers in
            img, d = woods(i)
            bear_walk(d, -20 + round(i * 5.5), i)
            frames.append(img)
        for i, rise in enumerate((0, 0.25, 0.6, 0.9, 1, 1)):  # turns to us and rears up
            img, d = woods(10 + i)
            bear_front(d, rise)
            frames.append(img)
        for i, roar in enumerate((0, 0.5, 1, 1, 1, 1, 1, 1)):  # drops in close: ROAR
            k = (1, -1)[i % 2] if roar == 1 else 0
            img, d = woods(16 + i)
            d.ellipse([15 + k, 19, 49 + k, 48], fill=FUR)
            bear_head(d, 32 + k, 14 + max(0, k), 1.15, roar)
            if roar == 1:
                for r in (19 + (i % 3) * 4, 25 + (i % 3) * 4):
                    d.arc([32 - r, 15 - r, 32 + r, 15 + r], 150, 210, fill=GOLD_HI)
                    d.arc([32 - r, 15 - r, 32 + r, 15 + r], -30, 30, fill=GOLD_HI)
            frames.append(img)
        base = frames[-1]
        for x, y in ((58, 9), (53, 7), (52, 7)):  # the paw goes up
            img = base.copy()
            paw(ImageDraw.Draw(img), x, y)
            frames.append(img)
        for x, y, reach in ((40, 11, 0.45), (14, 24, 1.0)):  # and rips down across us
            img = base.copy()
            d = ImageDraw.Draw(img)
            claw_marks(d, reach)
            paw(d, x, y)
            frames.append(img)
        img = base.copy()
        claw_marks(ImageDraw.Draw(img), 1.0)
        self._src = img
        return frames + [img]

    def _face(self, y, s, roar, k=0):
        img = kit.canvas(INK)
        bear_head(ImageDraw.Draw(img), 32 + k, y, s, roar)
        return img

    def quick_intro(self):
        """A head lunges up out of the dark, jaws opening."""
        self.mode = "roar"
        self.colors = Bruins.quick_colors
        steps = ((30, 0.7, 0, 0), (22, 0.85, 0, 0), (16, 1.0, 0, 0), (14, 1.1, 0.5, 0),
                 (13, 1.2, 1, 1), (13, 1.25, 1, -1), (13, 1.25, 1, 1), (13, 1.3, 1, 0))
        frames = [self._face(*step) for step in steps]
        self._src = frames[-1]
        return frames

    def _into_mouth(self, card, progress):
        """The head swells around the open mouth, which widens until only the card is left."""
        s = 1.6 + progress * 7
        big = self._face(16 - 9.5 * s, s, 1)
        rx = 7 * s * min(1, progress * 1.6 + 0.3)
        ry = rx * 0.7
        mask = Image.new("L", (W, H), 255)
        ImageDraw.Draw(mask).ellipse([32 - rx, 16 - ry, 32 + rx, 16 + ry], fill=0)
        card.paste(big, (0, 0), mask)
        if progress < 0.85:  # fangs, top and bottom
            d = ImageDraw.Draw(card)
            for side in (-1, 1):
                for v in (-1, 1):
                    x, y = 32 + side * rx * 0.55, 16 + v * ry * 0.82
                    d.polygon([(x - 3, y + v), (x + 3, y + v), (x, y - v * 6)], fill=WHITE)

    def uncover(self, card, progress):
        """Tear the gashes open, or go on into the mouth."""
        if self.mode == "roar":
            self._into_mouth(card, progress)
        else:
            gashes(card, self._src, progress)
