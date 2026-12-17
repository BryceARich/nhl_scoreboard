"""Detroit Red Wings: the octopus toss, in red and white.

Long intro (goal, win), two scenes: a fan in a red jersey winds up and throws an octopus, which leaves the frame;
cut to the ice, where it drops in, splats, gathers itself, leaps at the screen and splats on it. It slides down the
glass, leaving the card.
Quick intro (power play, penalty kill): the fan throws, then a close-up of the octopus flies left to right with the
card appearing behind it.
Card: red letters with a white outline, faint confetti behind, a red and white line along the bottom.
The fan, crowd, rink and octopus are original drawings.
"""
import math
import random
from PIL import Image, ImageDraw
import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

RED, RED_HI, RED_LO, WHITE = (212, 16, 34), (255, 80, 84), (100, 4, 16), (246, 246, 250)
BODY, OUTLINE, SUCKER = (156, 22, 40), (208, 72, 78), (226, 130, 130)
BACK, ICE = (20, 4, 12), (132, 158, 196)
SKIN, HAIR, MOUTH = (214, 156, 116), (78, 44, 24), (90, 20, 20)
NIGHT, SHEET, SHADOW = (14, 10, 20), (58, 88, 132), (30, 48, 80)


def tentacle(d, bx, by, grow, side, tick, length=36, thick=2.4, wave=0.8, hook=3.0, curls=1.25, phase=0.0, lean=None, heading=-math.pi / 2):
    """A tapering arm from (bx, by): an S-curve that ends in a curled, pointed tip. grow 0..1; side is the way the tip curls."""
    steps = max(3, int(length * grow / 1.2))
    pts = []
    x, y = float(bx), float(by)
    for n in range(steps + 1):
        u = n / steps
        r = max(0.45, thick * (1 - u) ** 0.9)
        pts.append((x, y, r, n))
        angle = heading + (side * 0.3 if lean is None else lean) + wave * math.sin(u * math.pi * 2 * curls + phase + tick * 0.5) * (1 - 0.3 * u) + side * hook * u ** 2.4
        x += math.cos(angle) * 1.2
        y += math.sin(angle) * 1.2
    for x, y, r, n in pts:
        d.ellipse([x - r - 1, y - r - 1, x + r + 1, y + r + 1], fill=OUTLINE)
    for x, y, r, n in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=BODY)
    for x, y, r, n in pts:
        if n % 3 == 0 and r > 1.3:
            d.point((round(x - side), round(y)), fill=SUCKER)


def octopus(d, cx, cy, s, tick, spread=0.0, look=0, squash=1.0):
    """A round-headed octopus; s 1.0 is about 24 px tall. `spread` 0 lets the arms hang, 1 flings them flat (a splat)."""
    for k in range(8):
        u = k / 7 * 2 - 1
        hang = math.pi / 2 - u * 1.75                                     # fanned wide below the head
        flat = -math.pi / 2 + u * math.pi * 0.92                          # flung out all round
        heading = hang + (flat - hang) * spread
        tentacle(d, cx + u * 6.5 * s, cy + 3 * s, 1.0, 1 if u > 0 else -1, tick + k, length=(13 + 7 * abs(u)) * s + 4 * s * spread,
                 thick=1.15 * s, wave=0.3, hook=1.5 if abs(u) > 0.5 else 0.7, curls=1.0, phase=k * 1.3, lean=0.0, heading=heading)
    half, top = 8 * s * (2 - squash), cy + 5 * s - 16 * s * squash
    d.ellipse([cx - half - 1, top - 1, cx + half + 1, cy + 5 * s + 1], fill=OUTLINE)
    d.ellipse([cx - half, top, cx + half, cy + 5 * s], fill=BODY)
    d.arc([cx - half * 0.75, top + 2 * s, cx + half * 0.25, top + 11 * s * squash], 180, 280, fill=SUCKER)
    for side in (-1, 1):
        ex, ey = cx + side * 3.6 * s, cy - 0.5 * s
        d.ellipse([ex - 2.6 * s, ey - 2.6 * s, ex + 2.6 * s, ey + 2.6 * s], fill=WHITE)
        d.ellipse([ex - 1.2 * s + look, ey - 1.2 * s, ex + 1.2 * s + look, ey + 1.2 * s], fill=BLACK)
        d.line([(ex - side * 3 * s, ey - 2 * s), (ex + side * 2.5 * s, ey - 4 * s)], fill=RED_LO, width=max(1, round(s)))   # cheeky brows


def rink(tick, cheer=False):
    """Rows of fans in red and white behind the glass, the boards, and the ice with its red line."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    rng = random.Random(8)
    for row, y in enumerate((1, 6, 11)):
        for x in range(row * 2 % 5 - 2, W, 5):
            shirt = rng.choice(((132, 14, 26), (132, 14, 26), (116, 114, 130)))
            face = rng.choice(((128, 92, 70), (104, 72, 56)))
            up = cheer and (x // 5 + row + tick // 2) % 3 == 0
            d.rectangle([x + 1, y - up, x + 2, y + 1 - up], fill=face)
            d.rectangle([x, y + 2 - up, x + 3, y + 4], fill=shirt)
            if up:  # arms in the air
                d.line([(x, y), (x, y + 2)], fill=shirt)
                d.line([(x + 3, y), (x + 3, y + 2)], fill=shirt)
    d.line([(0, 15), (W - 1, 15)], fill=(70, 90, 120))  # top of the glass
    d.rectangle([0, 16, W - 1, 19], fill=(150, 150, 164))  # boards
    d.line([(0, 19), (W - 1, 19)], fill=(150, 120, 30))  # kick plate
    d.rectangle([0, 20, W - 1, H - 1], fill=SHEET)
    d.line([(0, 26), (W - 1, 26)], fill=(150, 24, 40))  # the red line, across the ice
    return img, d


def throw(img, d, pose, tick, x=26):
    """The fan holding the octopus, ready (pose 0) or wound back (1). Wound back, the arm is in front of it."""
    hx, hy = fan(ImageDraw.Draw(img.copy()), x, 33, 1.2, pose, 1)  # where the hand will be
    if pose == 1:
        octopus(d, hx - 1, hy - 1, 0.42, tick, 0.4)
        fan(d, x, 33, 1.2, pose, 1)
    else:
        fan(d, x, 33, 1.2, pose, 1)
        octopus(d, hx, hy, 0.42, tick, 0.4)


def splatter(d, cx, cy, r, seed=3):
    rng = random.Random(seed)
    for k in range(26):
        a = rng.random() * 6.28
        rr = r * (0.6 + rng.random() * 0.7)
        x, y = cx + rr * math.cos(a), cy + rr * 0.6 * math.sin(a)
        d.line([(x, y), (x + math.cos(a) * 2, y + math.sin(a) * 1.2)], fill=ICE if k % 2 else WHITE)


def fan(d, x, y, s, pose, face):
    """A fan in a red jersey, waist at (x, y); face +1 throws right. pose 0 ready, 1 wound back, 2 release,
    3 follow-through with a fist up. Returns the throwing hand."""

    def at(*pts):
        return [(x + face * px * s, y + py * s) for px, py in pts]

    lean = (0, -2, 3, 1)[pose]
    elbow, hand = (((7, -6), (10, -11)), ((-10, -9), (-15, -16)), ((10, -13), (16, -16)), ((9, -10), (10, -18)))[pose]
    other = (((-7, -6), (-8, -1)), ((7, -9), (11, -8)), ((-8, -7), (-10, -2)), ((-8, -9), (-9, -16)))[pose]

    def arm(shoulder, elbow, hand):
        d.line(at(shoulder, elbow, hand), fill=WHITE, width=round(3.6 * s), joint="curve")
        d.line(at(shoulder, elbow, hand), fill=RED, width=round(2.4 * s), joint="curve")
        hx, hy = at(hand)[0]
        d.ellipse([hx - 1.5 * s, hy - 1.5 * s, hx + 1.5 * s, hy + 1.5 * s], fill=SKIN)

    arm((-3 + lean, -8), *other)
    d.polygon(at((-5, 1), (5, 1), (6 + lean, -9), (3 + lean, -11), (-3 + lean, -11), (-6 + lean, -9)), fill=RED, outline=WHITE)
    d.line(at((-4, -2), (4, -2)), fill=WHITE, width=max(1, round(s)))
    hx, hy = x + face * lean * s, y - 15 * s
    d.ellipse([hx - 4 * s, hy - 4 * s, hx + 4 * s, hy + 4 * s], fill=SKIN)  # head
    d.pieslice([hx - 4.5 * s, hy - 4 * s, hx + 4.5 * s, hy + 4 * s], 100 if face > 0 else 0, 180 if face > 0 else 80, fill=HAIR)
    d.pieslice([hx - 4.5 * s, hy - 5.5 * s, hx + 4.5 * s, hy + 2 * s], 180, 360, fill=WHITE)  # cap
    d.line([(hx, hy - 1.7 * s), (hx + face * 6 * s, hy - 1.7 * s)], fill=WHITE)
    d.line([(hx + face * 2 * s, hy - 0.8 * s), (hx + face * 2 * s, hy - 0.2 * s)], fill=(20, 10, 8))  # eye
    if pose >= 2:
        d.ellipse([hx + face * s, hy + 1.6 * s, hx + face * 3 * s, hy + 3.2 * s], fill=MOUTH)  # yelling
    arm((3 + lean, -8), elbow, hand)
    return at(hand)[0]


def flying(d, cx, cy, s, tick):
    """The octopus in full flight to the right, arms streaming behind."""
    for k in range(8):
        u = k / 7 * 2 - 1
        tentacle(d, cx - 5 * s, cy + u * 6 * s, 1.0, 1 if u > 0 else -1, tick * 2 + k, length=(15 + 5 * (1 - abs(u))) * s, thick=1.3 * s,
                 wave=0.4, hook=0.9, curls=1.0, phase=k * 1.7, lean=0.0, heading=math.pi - u * 0.55)
    d.ellipse([cx - 8 * s - 1, cy - 8 * s - 1, cx + 9 * s + 1, cy + 8 * s + 1], fill=OUTLINE)
    d.ellipse([cx - 8 * s, cy - 8 * s, cx + 9 * s, cy + 8 * s], fill=BODY)
    d.arc([cx - 5 * s, cy - 6 * s, cx + 5 * s, cy + 2 * s], 190, 300, fill=SUCKER)
    for side in (-1, 1):
        ex, ey = cx + 4 * s, cy + side * 3.4 * s
        d.ellipse([ex - 2.4 * s, ey - 2.4 * s, ex + 2.4 * s, ey + 2.4 * s], fill=WHITE)
        d.ellipse([ex - 0.2 * s, ey - 1.2 * s, ex + 2.2 * s, ey + 1.2 * s], fill=(0, 0, 0))


class RedWings(Team):
    name = "redwings"
    colors = Colors(primary=RED, secondary=RED_HI, outline=WHITE, highlight=WHITE)
    mode = "toss"  # which intro was drawn, so uncover() matches it

    def two_line_colors(self, flash):
        """Light red letters, white while flashing, over a dark red shadow."""
        return (WHITE if flash else RED_HI), RED_LO

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        rng = random.Random(12)
        for k in range(16):                                                # red and white confetti
            x = (rng.randrange(W) + round(2 * math.sin((tick + k) * 0.4))) % W
            y = (rng.randrange(H) + tick // 2) % H
            d.point((x, y), fill=RED_LO if k % 3 else (96, 96, 110))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            d.point((x, H - 1), fill=RED if (x - tick * 2) % 10 < 6 else WHITE)

    # --- long intro: the octopus toss ---------------------------------------------------------------------------
    def intro(self):
        """The fan's throw, a cut, then the octopus on the ice and on the screen."""
        self.mode = "toss"
        frames = []
        # scene 1: the throw, the same framing as the quick intro
        for i, pose in enumerate((0, 0, 1, 1, 1, 1)):  # winds up
            img, d = rink(i, cheer=True)
            throw(img, d, pose, i)
            frames.append(img)
        for i, (dx, dy, s) in enumerate(((6, 0, 0.5), (16, -3, 0.55), (27, -5, 0.6), (38, -6, 0.62), (52, -8, 0.62))):
            img, d = rink(6 + i, cheer=True)  # lets fly; it leaves the frame
            hx, hy = fan(d, 26, 33, 1.2, 2, 1)
            for k in range(1, 4):
                d.point((hx + dx - k * 5, hy + dy + k), fill=WHITE)
            octopus(d, hx + dx, hy + dy, s, i * 2, 0.6)
            frames.append(img)
        for i in range(3):  # the fan watches it go
            img, d = rink(11 + i, cheer=True)
            fan(d, 26, 33, 1.2, 3, 1)
            frames.append(img)
        frames.append(kit.canvas(BACK))  # cut
        # scene 2: out on the ice
        for i, (x, y) in enumerate(((12, -2), (18, 4), (24, 11), (29, 17))):  # it drops in over its shadow
            img, d = rink(14 + i, cheer=True)
            d.ellipse([32 - 3 - i * 2, 27, 32 + 3 + i * 2, 29], fill=SHADOW)
            for k in range(1, 4):
                d.point((x - k * 3, y - k * 4), fill=WHITE)
            octopus(d, x, y, 0.75, i * 2, 0.5)
            frames.append(img)
        for i, (spread, r, y, squash) in enumerate(((1.0, 10, 25, 0.55), (1.0, 17, 24, 0.65), (0.9, 23, 23, 0.8))):
            img, d = rink(18 + i, cheer=True)  # SPLAT on the ice
            splatter(d, 32, 25, r)
            octopus(d, 32, y, 0.85, i, spread, squash=squash)
            frames.append(img)
        for i, (y, spread, squash) in enumerate(((21, 0.4, 0.9), (19, 0.05, 1.1), (23, 0.2, 0.65), (23, 0.2, 0.65))):
            img, d = rink(21 + i)  # gathers itself: up, then down into a crouch
            octopus(d, 32, y, 0.9, 21 + i, spread, squash=squash)
            frames.append(img)
        for i, (s, spread) in enumerate(((1.2, 0.2), (1.8, 0.45), (2.5, 0.8))):  # leaps at the screen
            img, d = rink(25 + i)
            octopus(d, 32, 17 - i, s, 25 + i, spread, squash=1.1)
            frames.append(img)
        # and SPLATS on it: flat on the glass, every arm flung out, while the rink goes dark behind
        self._stuck = self._on_glass()
        for i, fade in enumerate((0.0, 0.0, 0.25, 0.55, 0.85, 1.0)):
            img, _ = rink(28 + i)
            img = Image.blend(img, kit.canvas(BACK), fade)
            img.paste(self._stuck, (0, 0), self._stuck)
            if i == 0:
                img = Image.blend(img, kit.canvas(WHITE), 0.45)
            frames.append(img)
        return frames

    def _on_glass(self):
        """The splatted octopus and its drips on their own see-through layer, so it can slide off the card."""
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        splatter(d, 32, 16, 27, 9)
        splatter(d, 32, 16, 19, 2)
        octopus(d, 32, 15, 1.35, 20, 1.0, squash=0.85)
        return layer

    def _slide(self, card, progress):
        dy = round((H + 14) * progress ** 1.5)  # it slides down the glass
        card.paste(self._stuck, (0, dy), self._stuck)
        if progress < 1:
            d = ImageDraw.Draw(card)
            for k in range(5):
                x = 12 + k * 10
                top, bottom = max(0, dy - 9 - (k * 3) % 5), min(H, dy + 4)
                if top < bottom:
                    d.line([(x, top), (x, bottom - 1)], fill=RED_LO)  # slime left on the glass

    # --- quick intro: throw and fly past ------------------------------------------------------------------------
    def _close(self, x, tick):
        img = kit.canvas(BACK); d = ImageDraw.Draw(img)
        rng = random.Random(4)
        for k in range(12):
            lx, ly = (rng.randrange(W) - tick * 11) % W, rng.randrange(H)
            d.line([(lx, ly), (lx + 8, ly)], fill=(104, 20, 34) if k % 2 else (96, 90, 104))
        flying(d, x, 16, 1.25, tick)
        return img

    def quick_intro(self):
        self.mode = "fling"
        frames = []
        for i, pose in enumerate((0, 1, 1, 2)):  # the throw
            img, d = rink(i, cheer=True)
            if pose < 2:
                throw(img, d, pose, i)
            else:
                hx, hy = fan(d, 26, 33, 1.2, pose, 1)
                octopus(d, hx + 9, hy, 0.5, i, 0.8)
            frames.append(img)
        frames += [self._close(x, 4 + i) for i, x in enumerate((-4, 14, 30, 42))]             # up close, left to right
        return frames

    def _follow(self, card, progress):
        x = 42 + progress * 70                                                                # the card shows behind it
        edge = round(x - 18)
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle([max(0, min(W, edge)), 0, W, H], fill=255)
        card.paste(self._close(x, 8 + int(progress * 4)), (0, 0), mask)

    def uncover(self, card, progress):
        if self.mode == "fling":
            self._follow(card, progress)
        else:
            self._slide(card, progress)
