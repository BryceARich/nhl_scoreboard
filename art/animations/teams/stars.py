"""Dallas Stars: the Texas flag and a shooting star, in green and silver.

Long intro (goal, win): the Texas flag waves, its pixels swirl into a green star with a silver edge, the
star shoots a lap of the night sky with a fading comet tail, comes at the screen and bursts into small
green and silver stars around the card.
Quick intro (power play, penalty kill): shooting stars streak across, then one big green star drags the
card in from the left.
Card: green letters with a silver outline, faint stars floating behind them, a comet along the bottom.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

GREEN, GREEN_HI, GREEN_LO = (0, 170, 88), (110, 240, 160), (0, 84, 46)
SILVER, SILVER_LO, WHITE = (176, 184, 196), (96, 104, 118), (246, 246, 250)
NAVY, FLAG_BLUE, FLAG_RED, FLAG_WHITE = (3, 6, 22), (0, 44, 140), (200, 16, 40), (220, 220, 224)
# The floating stars stay well under the lettering's brightness.
FAINT_GREEN, FAINT_SILVER = (0, 62, 36), (50, 56, 70)

FLAG_W, FLAG_H, HOIST = 56, 28, 19
CLEAR = (0, 0, 0, 0)

# (row, starting x, pixels a frame) for the quick intro's shooting stars.
COMETS = ((5, 0, 9.5), (16, -14, 11), (27, -6, 10), (11, -30, 12), (22, -24, 11.5))
# Where the card's floating stars start, and which of them stay behind two-line words.
FLOATERS = ((3, 4), (60, 8), (6, 24), (57, 26), (31, 1), (17, 13), (47, 16), (34, 29))
FLOATERS_TWO_LINES = 5


def star_points(cx, cy, r, turn=0.0):
    points = []
    for k in range(10):
        a = math.radians(turn - 90 + k * 36)
        reach = r if k % 2 == 0 else r * 0.42
        points.append((cx + reach * math.cos(a), cy + reach * math.sin(a)))
    return points


def star(d, cx, cy, r, turn=0.0, fill=GREEN, edge=SILVER):
    d.polygon(star_points(cx, cy, r, turn), fill=fill, outline=edge)


def sky(tick):
    """A night sky whose stars twinkle."""
    img = kit.canvas(NAVY)
    d = ImageDraw.Draw(img)
    rng = random.Random(9)
    for k in range(34):
        x, y = rng.randrange(W), rng.randrange(H)
        d.point((x, y), fill=WHITE if (k + tick) % 7 == 0 else (110, 120, 156))
    return img, d


def flag_layer(tick):
    """The Texas flag, waving, on a clear layer in the middle of the panel."""
    flat = Image.new("RGBA", (FLAG_W, FLAG_H), FLAG_WHITE + (255,))
    d = ImageDraw.Draw(flat)
    d.rectangle([0, FLAG_H // 2, FLAG_W - 1, FLAG_H - 1], fill=FLAG_RED + (255,))
    d.rectangle([0, 0, HOIST - 1, FLAG_H - 1], fill=FLAG_BLUE + (255,))
    d.polygon(star_points(9, FLAG_H // 2 + 1, 8), fill=FLAG_WHITE + (255,))
    out = Image.new("RGBA", (W, H), CLEAR)
    for x in range(FLAG_W):
        wave = x / 7 - tick * 0.9
        dy = round(math.sin(wave) * 2 * min(1, x / 16))  # the hoist side hardly moves
        column = flat.crop((x, 0, x + 1, FLAG_H))
        if x > 8 and math.cos(wave) < -0.5:  # fold shading
            column = Image.blend(column, Image.new("RGBA", column.size, (0, 0, 0, 255)), 0.28)
        out.paste(column, ((W - FLAG_W) // 2 + x, (H - FLAG_H) // 2 + dy))
    return out


def star_layer(cx=32, cy=17, r=15, turn=0.0):
    """A green star with a two-pixel silver edge, on a clear layer."""
    out = Image.new("RGBA", (W, H), CLEAR)
    d = ImageDraw.Draw(out)
    star(d, cx, cy, r + 1, turn, fill=SILVER, edge=SILVER)
    star(d, cx, cy, r - 2, turn, fill=GREEN, edge=GREEN)
    return out


def pixels(layer):
    """The layer's lit pixels, ordered by their angle round the middle."""
    px = layer.load()
    lit = [(x, y, px[x, y]) for x in range(W) for y in range(H) if px[x, y][3]]
    return sorted(lit, key=lambda p: math.atan2(p[1] - 17, p[0] - 32))


def morph(a, b, t):
    """Every pixel of `a` swirls in to a pixel of `b`, changing color on the way."""
    pa, pb = pixels(a), pixels(b)
    out = Image.new("RGBA", (W, H), CLEAR)
    d = ImageDraw.Draw(out)
    e = t * t * (3 - 2 * t)
    swirl = math.sin(math.pi * e) * 0.9
    n = max(len(pa), len(pb))
    for i in range(n):
        start, goal = pa[i * len(pa) // n], pb[i * len(pb) // n]
        x = start[0] + (goal[0] - start[0]) * e - 32
        y = start[1] + (goal[1] - start[1]) * e - 17
        x, y = 32 + x * math.cos(swirl) - y * math.sin(swirl), 17 + x * math.sin(swirl) + y * math.cos(swirl)
        color = tuple(round(start[2][c] + (goal[2][c] - start[2][c]) * e) for c in range(3))
        d.point((round(x), round(y)), fill=color + (255,))
    return out


def over(img, layer):
    img.paste(layer, (0, 0), layer)
    return img


def orbit(u):
    """Where the shooting star is, and its size, a fraction `u` of the way round its lap."""
    a = math.pi / 2 + u * 2 * math.pi
    near = max(0.0, 1 - 5 * min(u, 1 - u))  # big as it leaves and as it comes back
    return 32 + 25 * math.cos(a), 17 + 9 * math.sin(a), 6 + 7 * near


class Stars(Team):
    name = "stars"
    colors = Colors(primary=GREEN, secondary=GREEN_HI, outline=SILVER, highlight=WHITE)
    mode = "flag"
    floaters = len(FLOATERS)

    def intro_frames(self, event):
        """Keeps fewer stars floating behind two-line words, which fill most of the panel."""
        if len(event.lines) > 1:
            self.floaters = FLOATERS_TWO_LINES
        return super().intro_frames(event)

    def two_line_colors(self, flash):
        """Green letters that flash silver, over a dark green shadow."""
        return (SILVER if flash else GREEN), GREEN_LO

    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k, (x, y) in enumerate(FLOATERS[: self.floaters]):
            yy = (y - tick // 3 + 2) % (H + 4) - 2  # they float slowly upward
            xx = x + round(math.sin((tick + k * 5) * 0.25))
            star(d, xx, yy, 3, fill=FAINT_GREEN if k % 2 else FAINT_SILVER, edge=None)

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        head = (tick * 5) % (W + 14)
        for k in range(12):
            d.point((head - k, H - 1), fill=WHITE if k == 0 else GREEN if k < 7 else SILVER_LO)

    # --- long intro: flag to shooting star -----------------------------------------------------------

    def intro(self):
        self.mode = "flag"
        frames = [over(sky(i)[0], flag_layer(i)) for i in range(10)]  # the flag waves
        flag, big = flag_layer(9), star_layer()
        frames += [over(sky(i + 10)[0], morph(flag, big, (i + 1) / 8)) for i in range(7)]  # swirls into a star
        frames += [over(sky(17)[0], big), over(sky(18)[0], star_layer(r=16)), over(sky(19)[0], star_layer(r=14))]
        for i in range(11):  # one smooth lap of the sky
            u = (i + 1) / 12
            img, d = sky(i + 20)
            for k in range(36, 0, -1):  # a fading comet tail
                v = u - k * 0.006
                if v < 0:
                    continue
                x, y, _ = orbit(v)
                half = 2.6 * (1 - k / 38)
                color = WHITE if k < 4 else GREEN_HI if k < 10 else GREEN if k < 22 else SILVER_LO
                d.ellipse([x - half, y - half, x + half, y + half], fill=color)
            x, y, r = orbit(u)
            frames.append(over(img, star_layer(x, y, r, u * 720)))
        frames.append(over(sky(31)[0], star_layer(32, 17, 17)))  # it comes at the screen
        frames.append(over(sky(32)[0], star_layer(32, 18, 25)))
        self._last = frames[-1]
        return frames

    def _burst(self, card, progress):
        """The big star bursts into small ones that fly off the card."""
        r = progress * 44
        cover = Image.new("L", (W, H), 255)
        ImageDraw.Draw(cover).ellipse([32 - r, 16 - r * 0.7, 32 + r, 16 + r * 0.7], fill=0)
        card.paste(self._last, (0, 0), cover)
        d = ImageDraw.Draw(card)
        for k in range(12):
            a = math.radians(k * 30 + 10)
            far = r * (0.8 if k % 2 else 1.0) + 3
            color = GREEN if k % 2 else SILVER  # solid: at this size an outline would be the whole star
            star(
                d,
                32 + far * math.cos(a),
                16 + far * math.sin(a) * 0.7,
                3.5 if k % 2 else 4.5,
                k * 20 + progress * 120,
                fill=color,
                edge=color,
            )

    # --- quick intro: comet streaks ------------------------------------------------------------------

    def _streaks(self, tick, push=0):
        img, d = sky(tick)
        for k, (row, x0, speed) in enumerate(COMETS):
            x = x0 + speed * tick + push
            y = row + (x - 32) * 0.12
            for t in range(18, 0, -1):
                color = GREEN if t < 8 else GREEN_LO if t < 13 else SILVER_LO
                d.line([(x - t, y - t * 0.12), (x - t + 1, y - t * 0.12)], fill=color, width=2 if t < 8 else 1)
            head = SILVER if k % 2 else GREEN
            star(d, x, y, 4.5, tick * 40 + k * 20, fill=head, edge=head)
            d.point((round(x), round(y)), fill=WHITE)
        return img

    def quick_intro(self):
        self.mode = "comets"
        return [self._streaks(i) for i in range(9)]

    def _drag(self, card, progress):
        """One big star crosses from the left, the card trailing behind it."""
        edge = round(-6 + progress * 80)
        cover = Image.new("L", (W, H), 0)
        ImageDraw.Draw(cover).rectangle([max(0, min(W, edge)), 0, W, H], fill=255)
        card.paste(self._streaks(9, progress * 30), (0, 0), cover)
        star(ImageDraw.Draw(card), edge, 16, 11, progress * 300, fill=GREEN, edge=SILVER)

    def uncover(self, card, progress):
        if self.mode == "comets":
            self._drag(card, progress)
        else:
            self._burst(card, progress)
