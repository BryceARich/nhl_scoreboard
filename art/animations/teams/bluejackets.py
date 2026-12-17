"""Columbus Blue Jackets: a field cannon, in blue and silver.

Long intro (goal, win): the cannon rolls in side on, its fuse burns down, it swings round to face us
and fires, and the ball flies out of the smoke until it fills the panel. It smashes a burning hole
that opens onto the card.
Quick intro (power play, penalty kill): the barrel head-on glows and fires, smoke fills the panel,
then blows apart to show the card.
Card: blue letters with a silver outline, thin smoke drifting behind, a red and silver line below.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

BLUE, BLUE_HI, BLUE_LO = (36, 96, 220), (110, 168, 255), (8, 26, 82)
SILVER, RED, WHITE = (186, 194, 208), (210, 30, 46), (246, 246, 250)
NIGHT, GROUND, STAR = (6, 10, 28), (30, 44, 34), (100, 112, 160)
IRON, IRON_HI, WOOD, WOOD_HI = (70, 76, 92), (150, 160, 184), (128, 76, 34), (176, 112, 56)
FIRE, FIRE_HI, ROPE = (255, 130, 16), (255, 226, 90), (200, 180, 140)
SMOKE, SMOKE_LO, SMOKE_MID = (148, 150, 166), (88, 92, 112), (116, 120, 140)
SMOKES = (SMOKE, SMOKE_LO, SMOKE_MID)
BALL = (20, 22, 34)

# The fuse, from its loose end down to the touch hole, with the cannon parked at x 24.
FUSE = [(9, 4), (7, 6), (7, 9), (9, 11), (12, 11), (14, 12), (16, 13), (17, 15)]


def field(tick):
    """The night sky with a few twinkling stars, over a dark field."""
    img = kit.canvas(NIGHT)
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    for k in range(22):
        d.point((rng.randrange(W), rng.randrange(18)), fill=WHITE if (k + tick) % 8 == 0 else STAR)
    d.rectangle([0, 29, W - 1, H - 1], fill=GROUND)
    return img, d


def wheel(d, cx, cy, rx, ry, turn):
    """A spoked wheel; a narrow `rx` is a wheel seen nearly edge on."""
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=WOOD, width=2)
    for k in range(8):
        a = math.radians(turn + k * 45)
        d.line([(cx, cy), (cx + (rx - 1) * math.cos(a), cy + (ry - 1) * math.sin(a))], fill=WOOD_HI)
    hub = min(2, rx / 2)
    d.ellipse([cx - hub, cy - 2, cx + hub, cy + 2], fill=IRON_HI)


def cannon(d, cx, yaw=0, scale=1.0, hub=22, turn=0, glow=0.0):
    """The cannon at `yaw` degrees: 0 is side on, pointing right, and 90 looks down the barrel.

    Returns the middle of the muzzle, where the fire comes out.
    """
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(u, v):
        """A point `u` along the barrel and `v` below the axle, as seen on the panel."""
        return (cx + u * c * scale, hub + v * scale)

    wheel_rx, wheel_ry = max(3.0 * scale, 8 * c * scale), (8 + 3 * s) * scale
    far, near = cx + 15 * s * scale, cx - 15 * s * scale

    if yaw < 45:
        d.polygon([at(-2, -3), at(2, 1), at(-17, 8), at(-20, 7)], fill=WOOD)  # trail
    else:
        wheel(d, far, hub, wheel_rx, wheel_ry, turn)
        d.line([(near, hub + 2 * scale), (far, hub + 2 * scale)], fill=WOOD, width=max(2, round(3 * scale)))

    breech, muzzle = at(-8, -3), at(17, -10 + 6 * s)
    r0, r1 = (4 + 3 * s) * scale, (3 + 6 * s) * scale  # half widths at each end
    d.polygon(
        [(breech[0], breech[1] - r0), (muzzle[0], muzzle[1] - r1), (muzzle[0], muzzle[1] + r1), (breech[0], breech[1] + r0)],
        fill=IRON,
    )
    d.line([(breech[0], breech[1] - r0), (muzzle[0], muzzle[1] - r1)], fill=IRON_HI)
    knob = 2 * scale
    if yaw < 45:
        d.ellipse([breech[0] - 5 * scale, breech[1] - knob, breech[0] - 1 * scale, breech[1] + knob], fill=IRON)

    mx, my = muzzle
    lip = r1 + scale
    face = max(1.5, lip * s)  # the muzzle ring opens into a circle as it swings round
    d.ellipse([mx - face, my - lip, mx + face, my + lip], fill=IRON_HI)
    if face > 3:
        d.ellipse([mx - face * 0.8, my - lip * 0.8, mx + face * 0.8, my + lip * 0.8], fill=IRON)
        d.ellipse([mx - face * 0.55, my - lip * 0.55, mx + face * 0.55, my + lip * 0.55], fill=BLACK)
    if glow > 0:
        r = lip * 0.55 * glow
        d.ellipse([mx - r, my - r, mx + r, my + r], fill=FIRE)
        d.ellipse([mx - r / 2, my - r / 2, mx + r / 2, my + r / 2], fill=FIRE_HI)

    wheel(d, near, hub, wheel_rx, wheel_ry, turn)
    return muzzle


def spark(d, x, y, tick):
    """The burning end of the fuse."""
    for k in range(7):
        a = math.radians(k * 51 + tick * 37)
        r = 2 + (tick + k) % 3
        d.line([(x, y), (x + r * math.cos(a), y + r * math.sin(a))], fill=FIRE_HI if k % 2 else FIRE)
    d.rectangle([x - 1, y - 1, x, y], fill=WHITE)


def puffs(d, cx, cy, n, spread, size, seed):
    """A cloud of round puffs of smoke."""
    rng = random.Random(seed)
    for k in range(n):
        a = rng.random() * math.tau
        r = rng.random() ** 0.6 * spread
        s = size * (0.6 + rng.random() * 0.7)
        x, y = cx + r * math.cos(a), cy + r * 0.6 * math.sin(a)
        d.ellipse([x - s, y - s, x + s, y + s], fill=SMOKES[k % len(SMOKES)])


def smoke_wall(img, progress):
    """Smoke over the whole panel (progress 0), blowing apart and thinning until it's gone (1)."""
    if progress >= 1:
        return
    d = ImageDraw.Draw(img)
    rng = random.Random(21)
    spots = [(x, y) for y in range(0, H + 6, 6) for x in range(0, W + 6, 6)]
    rng.shuffle(spots)
    for k, (x, y) in enumerate(spots):
        dx, dy = x - 32 + rng.uniform(-2, 2), y - 16 + rng.uniform(-2, 2)
        away = 1 + progress * 2.4
        r = (5.5 + rng.random() * 2) * (1 - progress * 0.75)
        px, py = 32 + dx * away, 16 + dy * away
        d.ellipse([px - r, py - r, px + r, py + r], fill=SMOKES[k % len(SMOKES)])


def fireball(d, cx, cy, r, tick):
    """A spiked burst: red round orange round yellow round white."""
    for color, k, spikes in ((RED, 1.0, 14), (FIRE, 0.75, 11), (FIRE_HI, 0.48, 9), (WHITE, 0.2, 7)):
        points = []
        for i in range(spikes * 2):
            a = math.radians(i * 180 / spikes + tick * 23)
            rr = r * k * (1.0 if i % 2 == 0 else 0.55)
            points.append((cx + rr * math.cos(a), cy + rr * 0.75 * math.sin(a)))
        d.polygon(points, fill=color)


def ball(d, cx, cy, r):
    """The cannonball: near black with a bright rim and a shine, so it stands out from the smoke."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BALL, outline=SILVER, width=max(1, r // 6))
    d.ellipse([cx - r * 0.65, cy - r * 0.65, cx + r * 0.15, cy + r * 0.15], fill=IRON)
    d.ellipse([cx - r * 0.55, cy - r * 0.55, cx - r * 0.2, cy - r * 0.2], fill=WHITE)


class BlueJackets(Team):
    """The Blue Jackets' art; see the module docstring."""

    name = "bluejackets"
    colors = Colors(primary=BLUE, secondary=BLUE_HI, outline=SILVER, highlight=WHITE)

    def __init__(self):
        """Start with no intro drawn yet."""
        self.smash_from = None  # the long intro's last frame, which the ball smashes through

    def two_line_colors(self, flash):
        """Light blue and silver letters over a dark blue shadow."""
        return (SILVER if flash else BLUE_HI), BLUE_LO

    # --- long intro: the goal cannon ---------------------------------------------------------------

    def intro(self):
        """Roll in, burn the fuse, swing round, fire, and the ball comes at us."""
        frames = []
        for i in range(9):  # rolls in
            img, d = field(i)
            x = -16 + 40 * min(1, i / 7)
            cannon(d, x, turn=i * 30)
            frames.append(img)
        for i in range(8):  # the fuse burns down to the touch hole
            img, d = field(9 + i)
            cannon(d, 24, turn=240)
            rest = FUSE[i:]
            if len(rest) > 1:
                d.line(rest, fill=ROPE)
            spark(d, *rest[0], i)
            frames.append(img)
        for i, (yaw, scale, x) in enumerate(((20, 1.0, 25), (40, 1.02, 27), (58, 1.05, 29), (75, 1.1, 31), (90, 1.15, 32))):
            img, d = field(17 + i)  # swings round to face us
            cannon(d, x, yaw, scale, hub=21, turn=240)
            frames.append(img)
        frames += [frames[-1]]  # a beat, staring down the barrel
        for i, glow in enumerate((0.5, 1.0)):
            img, d = field(22 + i)
            cannon(d, 32, 90, 1.15, hub=21, glow=glow)
            frames.append(img)
        for i, r in enumerate((22, 46)):  # boom
            img, d = field(24 + i)
            mx, my = cannon(d, 32, 90, 1.2, hub=21 + i, glow=1.0)
            fireball(d, mx, my, r, i)
            frames.append(img)
        frames.append(kit.canvas(WHITE))
        for i, r in enumerate((3, 4, 6, 8, 11, 15, 20, 27)):  # the ball comes out of the smoke at us
            img, d = field(26 + i)
            if i < 3:
                cannon(d, 32, 90, 1.15, hub=21)
            puffs(d, 32, 17, 44, 12 + i * 4, 5, 40 + i // 3)
            if i < 2:
                fireball(d, 32, 16, r + 9 - i * 4, i)
            ball(d, 32, 16, r)
            frames.append(img)
        self.smash_from = frames[-1]
        return frames

    def _smash(self, card, progress):
        """A ragged hole with a burning edge opens through the ball, and chips fly off it."""
        if progress >= 1:
            return
        radius = 3 + progress * 45
        rng = random.Random(6)
        points = []
        for i in range(24):
            a = math.radians(i * 15)
            r = radius * (1.0 if i % 2 == 0 else 0.72) * (0.85 + rng.random() * 0.3)
            points.append((32 + r * math.cos(a), 16 + r * 0.72 * math.sin(a)))
        mask = Image.new("L", (W, H), 255)
        ImageDraw.Draw(mask).polygon(points, fill=0)
        layer = self.smash_from.copy()
        d = ImageDraw.Draw(layer)
        d.line(points + points[:2], fill=RED, width=5)
        d.line(points + points[:2], fill=FIRE, width=3)
        d.line(points + points[:2], fill=FIRE_HI)
        card.paste(layer, (0, 0), mask)
        d = ImageDraw.Draw(card)
        for i in range(1, 24, 3):
            x, y = points[i]
            x, y = x + (x - 32) * 0.25, y + (y - 16) * 0.25
            d.rectangle([x, y, x + 1, y + 1], fill=FIRE if i % 2 else IRON_HI)

    # --- quick intro: muzzle flash -----------------------------------------------------------------

    def quick_intro(self):
        """The barrel head-on glows and fires, and the smoke fills the panel."""
        self.smash_from = None
        frames = []
        for i, (scale, glow) in enumerate(((0.85, 0), (1.05, 0), (1.2, 0.5), (1.3, 1.0))):
            img, d = field(i)
            cannon(d, 32, 90, scale, hub=21, glow=glow)
            frames.append(img)
        for i, r in enumerate((20, 40)):
            img, d = field(4 + i)
            mx, my = cannon(d, 32, 90, 1.35, hub=21, glow=1.0)
            fireball(d, mx, my, r, i)
            frames.append(img)
        for i, (spread, size) in enumerate(((24, 6), (32, 8))):
            img, d = field(6 + i)
            puffs(d, 32, 17, 46, spread, size, 21)
            fireball(d, 32, 17, 20 - i * 9, 3 + i)
            frames.append(img)
        img = kit.canvas(SMOKE_LO)
        smoke_wall(img, 0.0)
        return frames + [img]

    def uncover(self, card, progress):
        """Smash through after the long intro; blow the smoke apart after the quick one."""
        if self.smash_from:
            self._smash(card, progress)
        else:
            smoke_wall(card, progress)

    # --- card --------------------------------------------------------------------------------------

    def background(self, img, tick):
        """Thin wisps of smoke drifting behind, and the red and silver line along the bottom."""
        d = ImageDraw.Draw(img)
        for k, (y, color) in enumerate(((3, (34, 38, 54)), (12, (20, 30, 58)), (21, (34, 38, 54)), (27, (20, 30, 58)))):
            start = (k * 23 + tick) % (W + 30) - 24
            d.line([(start + x, y + round(1.6 * math.sin((x + tick) / 3 + k))) for x in range(22)], fill=color)
        for x in range(W):
            d.point((x, H - 1), fill=RED if (x - tick) % 16 < 8 else SILVER)
