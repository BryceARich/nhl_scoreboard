"""Utah Mammoth: a mammoth stampede in ice blue and black.

The sprites are drawn from shapes at whatever size a frame needs, so none of them is resampled.
"""

import random

from PIL import Image, ImageChops, ImageDraw

import kit
from kit import H, W
from teams.base import Colors, Team

ICEB, ICEB_DK, ICEB_LT = (105, 211, 220), (30, 100, 125), (200, 242, 248)
# The full-panel ice is deeper than ICEB so the frame brightness cap leaves it alone.
ICE, ICE_HI, ICE_EDGE = (20, 116, 162), (52, 156, 196), (214, 248, 252)
FUR, FUR_HI, FUR_DK, RIM = (24, 34, 58), (50, 76, 112), (10, 14, 26), (96, 164, 190)
TRUNK, TRUNK_HI = (62, 92, 128), (92, 128, 164)
TUSK, TUSK_SH = (246, 250, 255), (150, 184, 204)
SKY_T, SKY_B = (16, 28, 66), (90, 146, 188)
SNOW, SNOW_DK = (192, 216, 232), (124, 160, 192)
RIDGE_Y = 21
CLEAR = (0, 0, 0, 0)


def _outline(im, color):
    """A one-pixel line all the way round a sprite, on a sprite two pixels larger."""
    big = Image.new("RGBA", (im.width + 2, im.height + 2), CLEAR)
    big.paste(im, (1, 1), im)
    px, out = big.load(), big.copy()
    o = out.load()
    for y in range(big.height):
        for x in range(big.width):
            if not px[x, y][3] and any(
                0 <= x + i < big.width and 0 <= y + j < big.height and px[x + i, y + j][3]
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ):
                o[x, y] = color + (255,)
    return out


def _tufts(im, seed):
    """Lighter strokes through the fur, so a big dark shape reads as shaggy."""
    px, rng = im.load(), random.Random(seed)
    for _ in range(im.width * im.height // 14):
        x, y = rng.randrange(im.width), rng.randrange(im.height - 1)
        if px[x, y] == FUR + (255,) and px[x, y + 1] == FUR + (255,):
            px[x, y] = px[x, y + 1] = FUR_HI + (255,)


def side(scale, step):
    """A mammoth in profile charging to the right, 46x28 at scale 1. `step` is the gait, 0 to 3."""
    im = Image.new("RGBA", (round(46 * scale) + 1, round(28 * scale) + 1), CLEAR)
    d = ImageDraw.Draw(im)
    p = lambda pts: [(round(x * scale), round(y * scale)) for x, y in pts]
    w = lambda n: max(1, round(n * scale))

    def leg(hip, swing, lift, color):
        foot = hip + swing
        d.polygon(p([(hip - 2, 17), (hip + 3, 17), (foot + 2.5, 27 - lift), (foot - 2, 27 - lift)]), fill=color)

    gait = ((3, 0), (0, 2), (-3, 0), (0, 0))  # (swing, lift) of a foot through one stride
    for hip, at in ((14, 2), (32, 3)):  # far legs
        leg(hip, *gait[(step + at) % 4], FUR_DK)
    # sloping back, high shoulder hump, domed head: the outline that says "mammoth"
    d.polygon(p([(4, 14), (7, 9), (14, 7), (20, 4), (25, 1), (30, 2), (33, 5), (35, 14), (32, 21), (10, 21), (5, 19)]), fill=FUR)
    for x in range(8, 33, 4):  # shaggy belly fringe
        d.polygon(p([(x - 1, 19), (x + 4, 19), (x + 1, 24 - (x // 4) % 2 * 2)]), fill=FUR)
    for hip, at in ((10, 0), (28, 1)):  # near legs
        leg(hip, *gait[(step + at) % 4], FUR)
    d.ellipse(p([(30, 2), (42, 17)]), fill=FUR)  # head
    d.line(p([(5, 12), (2, 15), (2, 19)]), fill=FUR, width=w(2))  # tail
    _tufts(im, 4)
    d.line(p([(40, 10), (43, 15), (43, 22), (41, 26), (38, 26)]), fill=TRUNK, width=w(4))
    d.line(p([(31, 8), (29, 11), (30, 14), (32, 15)]), fill=RIM)  # ear
    d.line(p([(34, 15), (35, 20), (39, 23), (44, 21), (46, 16), (45, 12)]), fill=TUSK, width=w(2), joint="curve")
    d.line(p([(35, 18), (38, 22)]), fill=TUSK_SH, width=w(1))
    d.line(p([(37, 8), (38, 8)]), fill=ICEB_LT, width=w(1.6))  # eye
    return _outline(im, RIM)


def front(scale):
    """A mammoth head on, charging at the viewer, 42x32 at scale 1."""
    size = (round(42 * scale) + 1, round(32 * scale) + 1)
    im = Image.new("RGBA", size, CLEAR)
    d = ImageDraw.Draw(im)
    p = lambda pts: [(round((21 + x) * scale), round(y * scale)) for x, y in pts]
    w = lambda n: max(1, round(n * scale))

    d.ellipse(p([(-15, 11), (15, 36)]), fill=FUR)  # shoulders and forelegs, behind
    d.polygon(p([(-5, 36), (0, 24), (5, 36)]), fill=FUR_DK)  # the gap between the legs
    for sgn in (-1, 1):  # ears, set off from the head
        d.ellipse(p([(min(sgn * 9, sgn * 18), 6), (max(sgn * 9, sgn * 18), 19)]), fill=FUR, outline=RIM)
    head = [(-11, 9), (-9, 3), (-4, 0), (0, 1), (4, 0), (9, 3), (11, 9), (10, 17), (6, 22), (-6, 22), (-10, 17)]
    d.polygon(p(head), fill=FUR)
    _tufts(im, 11)
    d.line(p(head[:7]), fill=RIM)
    for sgn in (-1, 1):
        d.line(p([(sgn * 9, 8), (sgn * 3, 10)]), fill=FUR_DK, width=w(2))  # heavy brow
        d.polygon(p([(sgn * 7, 10), (sgn * 4, 11), (sgn * 4, 12.5), (sgn * 7, 11.5)]), fill=ICEB_LT)  # eye
    d.polygon(p([(-3, 11), (3, 11), (3, 20), (2, 27), (4, 30), (-2, 31), (-3, 25)]), fill=TRUNK)
    d.line(p([(-1, 12), (-1, 29)]), fill=TRUNK_HI, width=w(1))
    for y in (16, 20, 24, 28):
        d.line(p([(-2, y), (2, y)]), fill=FUR_DK)
    for sgn in (-1, 1):  # tusks: thick at the root, out, down, then curling up to a point
        pts = [(sgn * 4, 18), (sgn * 6, 24), (sgn * 10, 28), (sgn * 15, 28), (sgn * 18, 24), (sgn * 18, 19), (sgn * 15, 16)]
        d.line(p([(x, y + 1) for x, y in pts[:5]]), fill=TUSK_SH, width=w(2.6), joint="curve")
        d.line(p(pts[:5]), fill=TUSK, width=w(2), joint="curve")
        d.line(p(pts[4:]), fill=TUSK, width=w(1.3), joint="curve")
    return _outline(im, ICEB)


def calf(step):
    """A tiny mammoth for the bottom edge of the card, 13x6, hand-placed pixels below the letters."""
    rows = [
        "...ooooo.....",
        ".oo#####ooo..",
        "o########o#o.",
        "o########e##t",
        ".########.ttt",
    ]
    legs = (".#.#..#.#....", "..##...##....")[step % 2]
    colors = {"o": RIM, "#": ICEB_DK, "e": ICEB_LT, "t": TUSK}
    im = Image.new("RGBA", (13, 6), CLEAR)
    for y, row in enumerate(rows + [legs]):
        for x, ch in enumerate(row):
            if ch in colors:
                im.putpixel((x, y), colors[ch] + (255,))
    return im


def paste(img, sprite, cx, bottom):
    """Paste a sprite centred on cx with its lowest row at `bottom`."""
    img.paste(sprite, (round(cx - sprite.width / 2), round(bottom - sprite.height + 1)), sprite)


def scene(tick):
    """A snowy ridge at dusk with a crescent moon and falling snow."""
    img = kit.canvas()
    d = ImageDraw.Draw(img)
    for y in range(RIDGE_Y):
        k = y / RIDGE_Y
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * k) for a, b in zip(SKY_T, SKY_B)))
    d.ellipse([50, 2, 56, 8], fill=ICEB_LT)
    d.ellipse([52, 1, 58, 7], fill=SKY_T)
    d.polygon([(0, 17), (10, 11), (21, 18), (30, 13), (42, 19), (52, 12), (63, 17), (63, 21), (0, 21)], fill=(54, 90, 132))
    for peak in (10, 52):  # snow caps
        y = 11 if peak == 10 else 12
        d.polygon([(peak - 3, y + 2), (peak, y), (peak + 3, y + 2)], fill=(150, 188, 214))
    d.rectangle([0, RIDGE_Y, W - 1, H - 1], fill=SNOW)
    d.line([(0, RIDGE_Y), (W - 1, RIDGE_Y)], fill=ICEB_LT)
    for x in range(-18 + (tick * 5) % 18, W, 18):  # ruts sliding past
        d.line([(x, RIDGE_Y + 8), (x + 5, RIDGE_Y + 8)], fill=SNOW_DK)
    rng = random.Random(5)
    for _ in range(16):
        d.point(((rng.randrange(W) - tick) % W, (rng.randrange(H) + tick * 2) % RIDGE_Y), fill=(235, 248, 252))
    return img


def puffs(img, x, ground, rng, n):
    """Clumps of kicked-up snow trailing behind a running mammoth whose tail is at x."""
    d = ImageDraw.Draw(img)
    for _ in range(n):
        px, py = x - rng.randrange(0, 13), ground - rng.randrange(0, 6)
        d.rectangle([px, py, px + rng.randrange(2), py + rng.randrange(2)], fill=(250, 252, 255))


def ice(x, y):
    """The color of the ice sheet at a pixel: deep blue with diagonal facets."""
    return ICE_HI if (x + y) % 11 < 2 else ICE


def slab_cover(img, progress, seed=9):
    """Ice slabs that slide down off the panel at different speeds (progress 0 covers, 1 clears)."""
    rng = random.Random(seed)
    speeds = [rng.random() for _ in range(W // 8 + 1)]
    px = img.load()
    for x in range(W):
        drop = progress * (H + 4) * (1.0 + 0.8 * speeds[x // 8]) + (x % 8 in (0, 7))  # chipped corners
        for y in range(H):
            if y >= drop:
                seam = x % 8 == 0
                px[x, y] = ICE_EDGE if y - drop < 2 else (ICEB_DK if seam else ice(x, y))


def sheet_of_ice():
    img = kit.canvas()
    slab_cover(img, 0.0)
    return img


class Mammoth(Team):
    name = "mammoth"
    colors = Colors(primary=ICEB, secondary=(240, 252, 255), outline=ICEB_DK, highlight=(240, 252, 255))

    def __init__(self):
        self.rng = random.Random(67)

    # --- intros --------------------------------------------------------------------------------
    def intro(self):
        """One charges across the ridge, then another comes head on and breaks through into ice."""
        frames = []
        for i in range(7):  # across the ridge
            f = scene(i)
            x = -20 + round(104 * (i + 1) / 7)
            puffs(f, x - 14, 29, self.rng, 12)
            paste(f, side(0.82, i), x, 29 - (i % 2))
            frames.append(f)
        for i, scale in enumerate((0.42, 0.54)):  # a second one, far off, turns toward us
            f = scene(i + 7)
            paste(f, front(scale), 32, 24 + i * 2)
            puffs(f, 30, 25 + i * 2, self.rng, 4)
            puffs(f, 46, 25 + i * 2, self.rng, 4)
            frames.append(f)
        for i, (scale, bottom) in enumerate(((0.68, 29), (0.8, 30), (0.92, 31), (1.0, 32))):  # charging in
            f = Image.blend(scene(i + 9), kit.canvas(SKY_T), 0.35)  # dusk deepens, so the tusks stand out
            d = ImageDraw.Draw(f)
            for grow, color in ((10, (30, 66, 112)), (5, (56, 112, 158))):  # a glow to stand against
                rx, ry = 21 * scale + grow, 16 * scale + grow
                d.ellipse([32 - rx, 15 - ry, 32 + rx, 15 + ry], fill=color)
            paste(f, front(scale), 32, bottom)
            for _ in range(12):
                x, y = self.rng.randrange(W), self.rng.randrange(RIDGE_Y, H)
                if abs(x - 32) > 14:
                    d.rectangle([x, y, x + 1, y], fill=(255, 255, 255))
            frames.append(ImageChops.offset(f, (1, -1, 1, -1)[i], (0, 1, -1, 0)[i]))
        base = frames[-1]
        frames += [self._crack(base, i) for i in range(3)]  # it hits the glass
        return frames + [sheet_of_ice()] * 2

    def _crack(self, base, i):
        """Cracks spreading out from where the mammoth hit; the third frame starts to frost over."""
        f = base.copy()
        if i == 2:
            f = Image.blend(f, sheet_of_ice(), 0.6)
        d = ImageDraw.Draw(f)
        rng = random.Random(3)
        for n in range(9):
            x, y = 32, 15
            dx, dy = (1, 1, 0, -1, -1, -1, 0, 1, 1)[n], (0, 1, 1, 1, 0, -1, -1, -1, 0)[n]
            for seg in range(2 + i * 2):
                nx = x + dx * rng.randrange(3, 8) + rng.randrange(-3, 4)
                ny = y + dy * rng.randrange(2, 5) + rng.randrange(-2, 3)
                d.line([(x, y), (nx, ny)], fill=ICE_EDGE if seg < 3 else ICEB)
                x, y = nx, ny
        return f

    def quick_intro(self):
        """Three mammoths in a V run left to right, the ice wiping in behind them."""
        frames = []
        steps = 9
        for i in range(steps):
            f = scene(i * 2)
            lead = -8 + 126 * (i + 1) / steps
            px = f.load()
            edge = lead - 46
            for y in range(H):
                for x in range(W):
                    jag = edge - abs(y % 12 - 6) // 2
                    if x < jag:
                        px[x, y] = ICE_EDGE if x >= jag - 2 else ice(x, y)
            # wingmen first, leader in front: (behind, ground line, size)
            for n, (dx, bottom, scale) in enumerate(((-27, 14, 0.5), (-31, 31, 0.52), (0, 24, 0.62))):
                x = round(lead + dx)
                puffs(f, x - round(18 * scale), bottom, self.rng, 6)
                paste(f, side(scale, i + n), x, bottom - (i + n) % 2)
            frames.append(f)
        return frames + [sheet_of_ice()]

    def uncover(self, card, progress):
        """The ice breaks into slabs that slide off the bottom."""
        slab_cover(card, progress)

    # --- card ----------------------------------------------------------------------------------
    def background(self, img, tick):
        d = ImageDraw.Draw(img)
        for k in range(10):
            d.point(((k * 13 - tick) % W, (k * 7 + tick) % H), fill=(40, 74, 96))

    def foreground(self, img, tick):
        """A small one trots along the bottom edge."""
        x = (tick * 2) % (W + 20) - 10
        ImageDraw.Draw(img).line([(0, H - 1), (W - 1, H - 1)], fill=(60, 100, 125))
        paste(img, calf(tick // 2), x, H - 1)
