"""Carolina Hurricanes: storm-warning flags in a rising gale (goal, win), the two-flag warning ripping away (power play, kill).

Long intro: a dusk coast, two hurricane-warning flags (red with a black square) and a palm; the wind rises, rain
streaks in, then a red, white and black cyclone grows from the middle and its eye opens on the card.
Quick intro: two flags fill the panel, unfurl, snap taut, then shatter into shards blown downwind.
Card: red letters with a silver outline over rain, with sea oats along the bottom.
"""
import math
import random
from PIL import Image, ImageDraw

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

RED, DARKRED, WHITE, SILVER = (214, 24, 40), (110, 8, 22), (240, 240, 246), (170, 178, 190)
SKY_TOP, SKY_BOT, SEA = (20, 16, 32), (74, 38, 52), (10, 18, 36)
CX, CY = 31.5, 15.5
FH = H // 2
QUICK_REVEAL = 8  # the rip needs more frames than the shared 4


def spiral(R, phase, keep=None):
    """A spinning cyclone of red, white and black arms out to radius R, with an optional eye of radius `keep`. Returns (image, mask)."""
    img = kit.canvas()
    mask = Image.new("L", (W, H), 0)
    px, mp = img.load(), mask.load()
    for y in range(H):
        for x in range(W):
            dx, dy = x - CX, y - CY
            r = math.hypot(dx, dy)
            if r > R or (keep is not None and r <= keep):
                continue
            band = (math.atan2(dy, dx) / (2 * math.pi) * 3 + r * 0.11 - phase) % 1.0
            px[x, y] = RED if band < 0.38 else BLACK if band < 0.5 else WHITE if band < 0.78 else DARKRED
            if r < 2.2:
                px[x, y] = BLACK
            mp[x, y] = 255
    return img, mask


def gradient_sky(d, y1):
    for y in range(y1):
        t = y / max(1, y1 - 1)
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(SKY_TOP, SKY_BOT)))


def rain(d, tick, count, slant=3):
    rng = random.Random(3)
    for k in range(count):
        x = (rng.randrange(W + 20) - tick * 3) % (W + 20) - 10
        y = (rng.randrange(H) + tick * 5) % H
        d.line([(x, y), (x - slant, y + 3)], fill=(120, 130, 160))


def pole_flag(d, px, py, w, h, wind, tick):
    """A warning flag (red, black square) on a pole at px: limp at wind 0, snapping flat at 1."""
    eff = max(2, round(w * (0.3 + 0.7 * wind)))
    for i in range(eff):
        sway = math.sin(i * 0.45 - tick * (1.0 + 1.6 * wind)) * wind * 2.2
        droop = (1 - wind) * i * 0.9
        top = round(py + sway + droop)
        for j in range(h):
            inner = 2 <= j < h - 2 and w // 2 - 2 <= i * w // eff < w // 2 + 2
            d.point((px + 1 + i, top + j), fill=BLACK if inner else RED)
        d.point((px + 1 + i, top), fill=(255, 150, 150))


def palm(d, x, base, wind, tick):
    lean = round(wind * 6)
    top = (x + lean, base - 15)
    d.line([(x, base), (x + lean // 2, base - 8), top], fill=(20, 14, 18), width=2)
    for ang in (-170, -135, -100, -60, -25, 10, 190):
        a = math.radians(ang + wind * 40 + 14 * math.sin(tick * 1.7 + ang))
        d.line([top, (top[0] + 8 * math.cos(a), top[1] + 5 * math.sin(a) + 2)], fill=(18, 52, 36), width=1)


def strip_flag(tick, reach, side, phase=0.0, shake=(0, 0)):
    """One 64x16 warning flag (red, black square) shown over `reach` columns, unfurling from the left or right. RGBA."""
    img = Image.new("RGBA", (W, FH), (0, 0, 0, 0))
    px = img.load()
    cols = range(min(W, reach)) if side == "L" else range(max(0, W - reach), W)
    for x in cols:
        for y in range(FH):
            shade = 1.0 + 0.24 * math.sin(x * 0.4 + tick * 1.7 + y * 0.18 + phase)
            inside = 22 <= x <= 41 and 4 <= y <= 11
            c = (10, 10, 12) if inside else tuple(min(255, round(v * shade)) for v in RED)
            px[x, y] = (*c, 255)
    if shake != (0, 0):
        s = Image.new("RGBA", (W, FH), (0, 0, 0, 0))
        s.paste(img, shake, img)
        img = s
    return img


def both(top, bottom):
    f = kit.canvas()
    f.paste(top, (0, 0), top)
    f.paste(bottom, (0, FH), bottom)
    return f


class Hurricanes(Team):
    name = "hurricanes"
    colors = Colors(primary=RED, secondary=(255, 120, 120), outline=SILVER, highlight=(225, 230, 238))

    def __init__(self):
        self.rng = random.Random(17)
        self.mode = "flags"

    def uncover_frames(self, event):
        """The rip takes 8 frames; the long intro's eye keeps the event's length."""
        return QUICK_REVEAL if event.quick else event.uncover

    # --- long intro: flags in a rising gale, then a cyclone ---------------------------------------------
    def _coast(self, tick, wind):
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        gradient_sky(d, 22)
        for k in range(5):
            x = 6 + k * 14 + round(3 * math.sin(tick * 0.2 + k)) - round(wind * 6)
            d.ellipse([x - 9, 1, x + 9, 6 + round(5 * wind)], fill=(54, 48, 70))
        d.rectangle([0, 22, W - 1, H - 1], fill=SEA)
        for x in range(W):
            d.point((x, 22 + round(1 + wind * 2 * math.sin(x * 0.5 + tick))), fill=(70, 90, 120))
        d.polygon([(0, 27), (10, 25), (24, 27), (40, 25), (63, 27), (63, 31), (0, 31)], fill=(52, 44, 40))
        d.line([(44, 2), (44, 27)], fill=(200, 200, 210))
        palm(d, 9, 27, wind, tick)
        pole_flag(d, 44, 3, 16, 9, wind, tick)
        pole_flag(d, 44, 13, 16, 9, wind, tick)
        rain(d, tick, round(wind * 26))
        return img, d

    def intro(self):
        self.mode = "flags"
        frames = [self._coast(i, 0.05)[0] for i in range(5)]
        frames += [self._coast(i + 5, 0.15 + 0.5 * (i + 1) / 6)[0] for i in range(6)]
        for i in range(5):
            f, d = self._coast(i + 11, 1.0)
            for k in range(4):
                d.point((round(10 + self.rng.randrange(40)), 8 + self.rng.randrange(14)), fill=(150, 130, 110))
            frames.append(f)
        base = frames[-1]
        for i, R in enumerate((8, 15, 22, 30, 38)):
            img, mask = spiral(R, i * 0.17)
            f = base.copy()
            f.paste(img, (0, 0), mask)
            frames.append(f)
        return frames + [spiral(46, 5 * 0.17)[0]] * 2

    # --- quick intro: the two-flag hurricane warning -----------------------------------------------------
    def quick_intro(self):
        self.mode = "flags2"
        top_reach = (14, 36, 64, 64, 64, 64, 64, 64)
        bot_reach = (0, 12, 34, 56, 64, 64, 64, 64)
        jolt_t = ((0, 0), (0, 0), (0, 0), (0, 0), (2, 0), (-2, 1), (1, 0), (0, 0))
        jolt_b = ((0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (2, -1), (-2, 0), (0, 0))
        return [both(strip_flag(i, top_reach[i], "L", 0, jolt_t[i]), strip_flag(i, bot_reach[i], "R", 2.0, jolt_b[i]))
                for i in range(8)]

    def _rip(self, card, src, y0, t, delay0, rng):
        """Shatter one flag strip into 8x8 shards blown downwind (right): the windward shards go first, from `delay0`."""
        T = 8
        for i in range(W // T):
            for j in range(FH // T):
                delay = delay0 + (i / (W // T)) * 0.42 + rng.random() * 0.1
                u = max(0.0, (t - delay) / (1 - delay))
                tile = src.crop((i * T, j * T, i * T + T, j * T + T))
                if u <= 0:
                    card.paste(tile, (i * T, y0 + j * T), tile)
                    continue
                tile = tile.rotate(rng.uniform(-75, 75) * u, resample=Image.NEAREST, expand=True)
                dx = i * T + 95 * u * u + rng.uniform(4, 24) * u
                dy = y0 + j * T + rng.uniform(-16, 16) * u * u + 5 * u
                if u < 0.97:
                    card.paste(tile, (round(dx), round(dy)), tile)

    def uncover(self, card, progress):
        if self.mode == "flags2":
            rng = random.Random(21)
            self._rip(card, strip_flag(8, 64, "L", 0), 0, progress, 0.0, rng)  # the top flag rips first...
            self._rip(card, strip_flag(8, 64, "R", 2.0), FH, progress, 0.28, rng)  # ...the bottom one a beat later
            return
        img, mask = spiral(46, 8 * 0.17 + progress * 0.5, keep=progress * 40)  # the eye opens and widens
        card.paste(img, (0, 0), mask)

    # --- the card ---------------------------------------------------------------------------------------
    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k in range(9):
            x = (k * 7 + 3 - tick * 2) % (W + 6) - 3
            y = (k * 11 + tick * 3) % H
            d.line([(x, y), (x - 2, y + 2)], fill=(70, 74, 96))

    def foreground(self, img, tick):
        d = ImageDraw.Draw(img)
        d.line([(0, H - 1), (W - 1, H - 1)], fill=(60, 52, 48))
        for x in range(2, W, 5):
            lean = round(1.2 * math.sin(tick * 0.6 + x))
            d.line([(x, H - 1), (x + lean, H - 4)], fill=(110, 96, 70))
