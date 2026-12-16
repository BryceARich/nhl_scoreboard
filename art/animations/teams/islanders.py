"""New York Islanders: rough draft from the brief workshop (a starting point, not the finished art).

Long intro (goal, win): an original old-time fisherman hauls a fish out of the sea at sunset. It flips once on the deck, then
bounces toward us and sails past the camera, revealing the card.
Quick intro (power play, penalty kill): a lighthouse seen from sea level. Its beam pans away into the distance, then sweeps
back toward us as a glare that shrinks back into the lamp to reveal the card.
Card: orange letters, blue outline.
"""
import math
import random
from PIL import Image, ImageDraw
import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

ORANGE, BLUE, WHITE = (240, 120, 10), (0, 70, 200), (246, 246, 250)
SLICKER, BEARD, SKIN, ROPE = (232, 190, 40), (225, 225, 230), (226, 170, 130), (170, 130, 80)
SKY_TOP, SKY_BOT, SUN = (30, 50, 120), (240, 130, 40), (255, 210, 90)
SEA_A, SEA_B = (14, 40, 110), (26, 70, 160)
FISH_BACK, FISH_SIDE, FISH_BELLY = (28, 58, 130), (130, 170, 220), (245, 135, 30)
GLARE = (255, 232, 180)


def fisherman(d, x, y, lean, tick):
    """An original old-time fisherman (rain hat, white beard, yellow slicker) at x, y (top of the hat), leaning back `lean` px. Returns his hands."""
    hx = x - lean // 2
    d.rectangle([x - 1, y + 14, x + 2, y + 20], fill=(20, 28, 60))
    d.rectangle([x + 3, y + 14, x + 5, y + 20], fill=(20, 28, 60))
    d.rectangle([hx - 1, y + 6, hx + 6, y + 14], fill=SLICKER)
    d.rectangle([hx + 1, y + 2, hx + 4, y + 5], fill=SKIN)
    d.rectangle([hx + 1, y + 5, hx + 4, y + 8], fill=BEARD)
    d.rectangle([hx - 1, y + 1, hx + 6, y + 2], fill=SLICKER)
    d.rectangle([hx + 1, y - 1, hx + 4, y + 1], fill=SLICKER)
    d.line([(hx, y + 8), (hx - 5 - lean, y + 10)], fill=SLICKER, width=2)
    return hx - 5 - lean, y + 10


def sea(d, tick, y0=19):
    for y in range(y0, H):
        d.line([(0, y), (W - 1, y)], fill=SEA_A if (y - y0) % 4 < 2 else SEA_B)
    for x in range(W):
        d.point((x, y0 + round(1 + math.sin(x * 0.45 + tick * 0.9))), fill=(150, 190, 240))


def fish(d, cx, cy, length, angle=0.0, flip=1.0):
    """An original cartoon fish (blue back, silver side, orange belly, white eye), nose to the left, drawn with polygons.

    length: nose-to-tail in px; angle: degrees, counter-clockwise; flip: 1 normal, -1 mirrored top to bottom (the tail flip)."""
    L, Hh = length, length * 0.36

    def P(pts):
        a = math.radians(-angle)
        return [(cx + px * math.cos(a) + (-py * flip) * math.sin(a), cy + px * math.sin(a) + (py * flip) * math.cos(a)) for px, py in pts]
    d.polygon(P([(-0.5 * L, 0), (-0.3 * L, -0.5 * Hh), (0.05 * L, -0.55 * Hh), (0.3 * L, -0.25 * Hh), (0.32 * L, 0.25 * Hh), (0.05 * L, 0.55 * Hh), (-0.3 * L, 0.5 * Hh)]), fill=FISH_SIDE)
    d.polygon(P([(-0.5 * L, 0), (-0.3 * L, -0.5 * Hh), (0.05 * L, -0.55 * Hh), (0.3 * L, -0.25 * Hh), (0.32 * L, -0.05 * Hh), (-0.3 * L, -0.08 * Hh)]), fill=FISH_BACK)
    d.polygon(P([(-0.3 * L, 0.5 * Hh), (0.05 * L, 0.55 * Hh), (0.32 * L, 0.25 * Hh), (0.3 * L, 0.12 * Hh), (-0.3 * L, 0.18 * Hh)]), fill=FISH_BELLY)
    d.polygon(P([(0.3 * L, 0), (0.5 * L, -0.45 * Hh), (0.5 * L, 0.45 * Hh)]), fill=FISH_BACK)
    d.polygon(P([(-0.05 * L, -0.5 * Hh), (0.1 * L, -0.9 * Hh), (0.18 * L, -0.4 * Hh)]), fill=FISH_BACK)
    ex, ey = P([(-0.33 * L, -0.12 * Hh)])[0]
    r = max(1, round(L * 0.06))
    d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=WHITE)
    d.point((round(ex - r * 0.3), round(ey)), fill=BLACK)


def scene(tick):
    """Sunset, sea and the boat's bow."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(19):
        t = y / 18
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_BOT)))
    d.ellipse([8, 11, 22, 25], fill=SUN)
    sea(d, tick)
    d.polygon([(34, 28), (62, 28), (63, 22), (56, 24), (36, 24), (31, 22)], fill=(80, 50, 30))
    d.line([(31, 22), (63, 22)], fill=(130, 90, 50))
    return img, d


def arc(t, p0, p1, h):
    """A point a fraction t along a hop from p0 to p1 that peaks h px above the straight line."""
    return p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - h * 4 * t * (1 - t)


class Islanders(Team):
    name = "islanders"
    colors = Colors(primary=ORANGE, secondary=(255, 170, 70), outline=BLUE, highlight=WHITE)
    mode = "fisher"
    LX, LY = 44, 6                                                                      # the lamp of the quick intro's lighthouse

    # --- long intro: the fisherman's catch ------------------------------------------------------------------
    def intro(self):
        self.mode = "fisher"
        frames, DECK = [], (38, 20)
        for i in range(4):                                                              # the line is taut, the sea churns
            img, d = scene(i); hx, hy = fisherman(d, 46, 3, 1, i)
            d.line([(hx, hy), (14, 25)], fill=ROPE); frames.append(img)
        for i in range(6):                                                              # a fish is hauled out of the water in an arc
            t = (i + 1) / 6
            img, d = scene(i + 4); hx, hy = fisherman(d, 46, 3, round(3 * (1 - t)), i)
            fx, fy = arc(t, (14, 26), DECK, 12)
            d.line([(hx, hy), (fx, fy)], fill=ROPE)
            fish(d, fx, fy, 10, angle=-40 + 70 * t); frames.append(img)
        for i, (ang, flip) in enumerate(((0, 1), (30, 1), (60, -1), (0, -1), (0, 1))):   # it lands, then flips once on the deck
            img, d = scene(i + 10); fisherman(d, 46, 3, 0, i)
            fish(d, DECK[0], DECK[1] - (3 if i in (1, 2, 3) else 0), 10, angle=ang, flip=flip); frames.append(img)
        for i, (length, t) in enumerate(((14, 0.2), (22, 0.45), (36, 0.65), (58, 0.85), (92, 1.0))):   # then it bounces at us
            img, d = scene(i + 15); fisherman(d, 46, 3, 0, i)
            fx, fy = arc(t, DECK, (32, 16), 16)
            fish(d, fx, fy, length, angle=10 * (1 - t)); frames.append(img)
        return frames

    def _fish_pass(self, card, progress):
        """The fish sails past the camera, up and to the right, throwing spray: the card is revealed behind it."""
        fish(ImageDraw.Draw(card), 32 + 80 * progress ** 1.3, 16 - 40 * progress, 92 + 40 * progress, angle=15 * progress)
        d = ImageDraw.Draw(card)
        rng = random.Random(3)
        for k in range(14):
            x = 32 + 60 * progress + rng.randrange(-30, 30) * (0.3 + progress)
            y = 16 - 30 * progress + rng.randrange(-14, 24)
            if 0 <= x < W and 0 <= y < H:
                d.point((x, y), fill=(190, 225, 255))

    # --- quick intro: a lighthouse seen from sea level ----------------------------------------------------------
    def _lighthouse(self, d):
        d.rectangle([0, 25, W - 1, H - 1], fill=(8, 16, 44))
        for x in range(0, W, 3):
            d.point((x, 27), fill=(24, 44, 100)); d.point((x + 1, 29), fill=(24, 44, 100))
        d.polygon([(34, 26), (40, 24), (48, 24), (55, 26), (56, 27), (33, 27)], fill=(36, 30, 34))
        for y in range(8, 25):
            half = 2 + (y - 8) * 2 // 16
            d.line([(self.LX - half, y), (self.LX + half, y)], fill=ORANGE if ((y - 8) // 4) % 2 else (236, 236, 240))
        d.rectangle([self.LX - 4, 7, self.LX + 4, 7], fill=BLUE)
        d.rectangle([self.LX - 2, 4, self.LX + 2, 6], fill=(255, 236, 160))
        d.polygon([(self.LX - 3, 4), (self.LX, 1), (self.LX + 3, 4)], fill=BLUE)

    def _beam(self, img, tail, spread, power):
        """Blend a warm beam from the lamp: `tail` = (dx, dy) of its far end, `spread` = half-width there, `power` 0..1 its brightness."""
        mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
        ex, ey = self.LX + tail[0], self.LY + 1 + tail[1]
        nx, ny = -tail[1], tail[0]; n = math.hypot(nx, ny) or 1
        md.polygon([(self.LX, self.LY + 1), (ex + nx / n * spread, ey + ny / n * spread), (ex - nx / n * spread, ey - ny / n * spread)], fill=round(255 * power))
        img.paste(Image.new("RGB", (W, H), (255, 214, 130)), (0, 0), mask)

    def quick_intro(self):
        self.mode = "beam"
        frames = []
        plan = [((-70, 3), 2, 0.9), ((-70, 3), 2, 0.9), ((-46, 1), 1.5, 0.7), ((-22, 0), 1, 0.45), ((-8, 0), 0.6, 0.3),    # the beam pans away
                ((8, 1), 1.5, 0.5), ((20, 6), 5, 0.7), ((30, 14), 12, 0.85), ((40, 30), 30, 0.95), ((50, 50), 70, 1.0)]       # then sweeps back at us
        for tail, spread, power in plan:
            img = kit.canvas(); d = ImageDraw.Draw(img)
            for y in range(25):
                d.line([(0, y), (W - 1, y)], fill=(6 + y // 2, 10 + y // 2, 34 + y))
            rng = random.Random(2)
            for k in range(14):
                d.point((rng.randrange(W), rng.randrange(14)), fill=(170, 180, 220))
            self._lighthouse(d)
            self._beam(img, tail, spread, power)
            frames.append(img)
        return frames + [Image.new("RGB", (W, H), GLARE)] * 2

    def _glare_clear(self, card, progress):
        r = (1 - progress) * 80
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse([self.LX - r, self.LY - r, self.LX + r, self.LY + r], fill=255)   # the glare shrinks back into the lamp
        card.paste(Image.new("RGB", (W, H), GLARE), (0, 0), mask)

    def uncover(self, card, progress):
        if self.mode == "beam":
            self._glare_clear(card, progress)
        else:
            self._fish_pass(card, progress)

    # --- the card --------------------------------------------------------------------------------------------
    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k in range(5):
            d.point(((k * 13 + 5) % W, (k * 7 + tick) % 12), fill=(40, 60, 120))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        for x in range(W):
            d.point((x, H - 1), fill=BLUE if (x + tick) % 6 < 3 else (60, 120, 220))
