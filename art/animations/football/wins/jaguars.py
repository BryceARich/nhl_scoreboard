"""The Jaguars' win: two eyes glow in the dark, then a jaguar pounces, then the trophy lift (C1-105)."""

import math
import random

from PIL import Image, ImageDraw

import kit
import tables
from kit import W, H

MAIN, ACCENT = tables.football_teams()["nfl/jaguars"]
TEAL, GOLD, WHITE, BLACK = MAIN, ACCENT, (255, 255, 255), (0, 0, 0)
FUR, FAR, CREAM, SPOT, EYE, PINK = (240, 175, 40), (165, 110, 20), (250, 232, 190), (35, 20, 8), (190, 255, 60), (230, 90, 100)

def jungle(tick, light):
    """The jungle at frame `tick`."""
    img = kit.canvas(); d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W - 1, y)], fill=tuple(round(a + (b - a) * y / 31) for a, b in zip((0, 30, 38), (0, 90, 96))))
    rng = random.Random(6)
    for x in (2, 9, 55, 61):                              # trunks
        d.line([(x, 0), (x, H)], fill=(6, 38, 34), width=3)
    for _ in range(46):                                   # leaves along the top and sides
        x = rng.choice((rng.randrange(0, 14), rng.randrange(50, 64), rng.randrange(W)))
        y = rng.randrange(0, 6) if 14 <= x < 50 else rng.randrange(0, 24)
        d.ellipse([x - 3, y - 1, x + 3, y + 1], fill=(10, 100 + rng.randrange(60), 70))
    d.rectangle([0, 28, W - 1, H - 1], fill=(30, 55, 25))
    return Image.blend(kit.canvas(), img, light)

def rosette(d, x, y):
    """One of the jaguar's spots at (x, y)."""
    for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
        d.point((x + dx, y + dy), fill=SPOT)

def side(d, x, y, crouch, sway=0.0, stretch=0.0):
    """The whole jaguar in profile facing right, its middle at x, paws on row y when not leaping.
    crouch 0..1 drops the chest and lifts the rump; stretch 0..1 throws the legs out in a leap."""
    by = y - 10 + crouch * 2
    rx, ry = x - 11, by - crouch * 2 + sway * 0.5
    fx, fy = x + 8, by + crouch * 2
    d.line([(rx - 3, ry - 2), (rx - 9, ry - 1 + sway * 2), (rx - 13, ry - 6 - sway * 3), (rx - 10, ry - 9 - sway * 2)], fill=FUR, width=2)
    d.point((rx - 10, ry - 9 - sway * 2), fill=SPOT)
    def leg(a, mid, foot, color):
        """One jointed leg."""
        d.line([a, mid, foot], fill=color, width=3, joint="curve")
        d.ellipse([foot[0] - 2, foot[1] - 1, foot[0] + 2, foot[1] + 1], fill=CREAM if color == FUR else FAR)
    for off, color in ((3, FAR), (0, None)):
        if color is None:
            d.ellipse([rx - 6, ry - 5, rx + 6, ry + 5], fill=FUR)                     # haunch
            d.polygon([(rx, ry - 5), (fx, fy - 5), (fx, fy + 4), (rx, ry + 4)], fill=FUR)
            d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=FUR)                     # shoulder
            d.line([(rx + 3, ry + 4), (fx - 2, fy + 4)], fill=CREAM, width=2)
        c = color or FUR
        leg((rx + off, ry + 2), (rx + 5 + off - stretch * 12, ry + 5 - stretch * 2), (rx - 1 + off - stretch * 17, y - 1 - stretch * 9), c)
        leg((fx + off, fy + 2), (fx - 1 + off + stretch * 7, fy + 6 - stretch * 5), (fx + 4 + off + stretch * 14, y - 1 - stretch * 13), c)
    for px, py in ((rx - 1, ry - 1), (rx + 5, ry - 2), (x - 1, by), (x + 4, by - 2), (fx - 1, fy + 1), (x - 4, by - 3)):
        rosette(d, round(px), round(py))
    hx, hy = fx + 7, fy - 4 + crouch * 2 - stretch * 2
    for ex in (hx - 4, hx + 2):
        d.ellipse([ex - 1.5, hy - 7, ex + 1.5, hy - 4], fill=FUR); d.point((ex, hy - 5), fill=SPOT)
    d.ellipse([hx - 5, hy - 5, hx + 5, hy + 4], fill=FUR)
    d.ellipse([hx, hy, hx + 7, hy + 4], fill=CREAM)
    d.point((hx + 6, hy + 1), fill=PINK)
    d.line([(hx + 1, hy - 2), (hx + 2, hy - 2)], fill=EYE); d.point((hx + 2, hy - 2), fill=BLACK)
    d.line([(hx + 2, hy + 3), (hx + 6, hy + 3)], fill=SPOT)

def front(d, cx, cy, s, leap=1.0):
    """Facing us. leap 0: crouched flat, haunches up behind the head, paws together on the ground.
    leap 1: stretched out in the pounce, forepaws wide with claws out, hind legs trailing behind."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, fill: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)
    mix = lambda a, b: a + (b - a) * leap
    width = lambda v: max(1, round(v * s))
    d.line(at([(3, -9), (10, -15), (15, -13), (14, -7)]), fill=FUR, width=width(2.2), joint="curve")   # tail up behind
    oval(0, mix(-6, -9), mix(10, 7), mix(7, 8), FAR)                                                   # rump, behind
    for side_ in (-1, 1):                                                                              # hind legs
        hip, knee, foot = (side_ * 6, mix(-5, -7)), (side_ * mix(13, 9), mix(0, 3)), (side_ * mix(11, 7), mix(10, 13))
        d.line(at([hip, knee, foot]), fill=FAR, width=width(4), joint="curve")
        oval(foot[0], foot[1], 2.8, 1.8, FAR)
    oval(0, -3, 8, 7, FUR)                                                                             # chest
    for side_ in (-1, 1):                                                                              # forelegs
        paw = (side_ * mix(5, 14), mix(10, 9))
        d.polygon(at([(side_ * 3, -1), (side_ * 8, -4), (paw[0] + side_ * 3.5, paw[1] - 1), (paw[0] - side_ * 3, paw[1] + 1)]), fill=FUR, outline=FAR)
        r = mix(3, 4.8)
        oval(paw[0], paw[1], r, r * 0.78, CREAM)
        for k in (-0.55, 0, 0.55):
            x = paw[0] + k * r
            if leap > 0.5:
                d.polygon(at([(x - 0.8, paw[1] + r * 0.6), (x + 0.8, paw[1] + r * 0.6), (x, paw[1] + r * 1.3)]), fill=WHITE)
            else:
                d.line(at([(x, paw[1]), (x, paw[1] + r * 0.6)]), fill=FAR)
        rosette(d, *[round(v) for v in at([(side_ * mix(6, 10), 3)])[0]])
    face(d, cx, cy, s, roar=leap)

def face(d, cx, cy, s, roar=0.0, yaw=0.0):
    """yaw 1 is turned to the right, 0 straight at us."""
    at = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    oval = lambda x, y, rx, ry, fill: d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=fill)
    for side_ in (-1, 1):                                                   # pointed ears
        d.polygon(at([(side_ * 7.5 - yaw, -4), (side_ * 7 - yaw * 1.5, -11), (side_ * 2.5 - yaw, -7.5)]), fill=FUR, outline=FAR)
        d.line(at([(side_ * 6.3 - yaw * 1.3, -9), (side_ * 5.3 - yaw, -7)]), fill=SPOT)
    d.ellipse([cx - 7.5 * s, cy - 8 * s, cx + 7.5 * s, cy + 6.5 * s], fill=FUR, outline=FAR)
    for px, py in ((-3, -6), (3, -6), (0, -7), (-6, 0)) + (((6, 0),) if yaw < 0.5 else ()):
        rosette(d, *[round(v) for v in at([(px + yaw, py)])[0]])
    for side_ in (-1, 1):
        ex = yaw * 2.2
        d.polygon(at([(side_ * 1.5 + ex, -2), (side_ * 5.3 + ex * 0.6, -3.8), (side_ * 4.5 + ex * 0.6, -1)]), fill=EYE)
        d.line(at([(side_ * 3.2 + ex * 0.8, -3), (side_ * 3.2 + ex * 0.8, -1.4)]), fill=BLACK)
    m = yaw * 4
    oval(m, 3, 3.4, 2.7, CREAM)
    d.polygon(at([(m - 1.5, 0.6), (m + 1.5, 0.6), (m, 2.2)]), fill=PINK)
    for side_ in (-1, 1):
        for dy in (0, 2):
            d.line(at([(m + side_ * 3, 3 + dy * 0.6), (m + side_ * 9, 2 + dy * 1.6)]), fill=WHITE)
    if roar > 0.3:
        oval(m, 4.2, 2.4, 2 * roar, (120, 10, 20))
        for side_ in (-1, 1):
            d.polygon(at([(m + side_ * 2, 2.8), (m + side_ * 0.8, 2.8), (m + side_ * 1.4, 5.2)]), fill=WHITE)
    else:
        d.line(at([(m - 1.8, 4.4), (m, 3.4), (m + 1.8, 4.4)]), fill=SPOT)

def turning(d, t):
    """We swing round in front of the crouching jaguar. t 0 is the side view, 1 the front crouch:
    every part slides from where it was to where it will be, the rump going away behind the head."""
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    num = lambda a, b: a + (b - a) * t
    def oval(c, rx, ry, fill, outline=None):
        """A filled, outlined oval centred on c."""
        d.ellipse([c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry], fill=fill, outline=outline)
    rump, chest, head = mix((11, 20), (32, 15)), mix((30, 23), (32, 18)), mix((37, 21), (32, 20))
    d.line([mix((8, 18), (34, 13)), mix((2, 19), (40, 9)), mix((0, 14), (43, 10)), mix((1, 11), (43, 15))], fill=FUR, width=2, joint="curve")
    for hip, knee, foot, to_hip, to_knee, to_foot in (((14, 22), (19, 25), (13, 29), (36, 15), (42, 22), (40, 28)),
                                                     ((11, 22), (16, 25), (10, 29), (27, 15), (22, 22), (24, 28))):
        d.line([mix(hip, to_hip), mix(knee, to_knee), mix(foot, to_foot)], fill=FAR, width=3, joint="curve")
        oval(mix(foot, to_foot), 2.2, 1.3, FAR)
    oval(rump, num(6, 7.6), num(5, 6), FUR if t < 0.5 else FAR)
    d.polygon([(rump[0], rump[1] - 5), (chest[0], chest[1] - 5), (chest[0], chest[1] + 4), (rump[0], rump[1] + 4)], fill=FUR if t < 0.5 else FAR)
    oval(chest, num(5, 6), num(5, 5.5), FUR)
    for k in ((-0.1, -0.1), (0.3, 0.2), (0.6, -0.2), (0.85, 0.3)):
        rosette(d, round(rump[0] + (chest[0] - rump[0]) * k[0]), round(rump[1] + (chest[1] - rump[1]) * k[0] + k[1] * 8))
    for shoulder, foot, to_shoulder, to_foot in (((33, 24), (37, 29), (36, 20), (36, 28)), ((30, 24), (34, 29), (28, 20), (28, 28))):
        a, b = mix(shoulder, to_shoulder), mix(foot, to_foot)
        d.line([a, b], fill=FUR, width=4)
        oval(b, 2.3, 1.7, CREAM)
    face(d, head[0], head[1], num(0.68, 0.76), roar=0, yaw=1 - t)

def eyes(img, x, y, open_):
    """The jaguar's eyes at (x, y), opened by `open_`."""
    d = ImageDraw.Draw(img)
    for side_ in (-1, 1):
        cx = x + side_ * 3
        if open_:
            d.rectangle([cx - 1, y - (open_ > 1), cx + 1, y], fill=EYE); d.point((cx, y), fill=BLACK)
        else:
            d.line([(cx - 1, y), (cx + 1, y)], fill=(60, 90, 20))


def scene(team, lift):
    """The whole Jaguars win: the team's own scene, then the shared lift and card.

    Returns 64x32 frames. For example, `scene(team, lift)[-1]` is `lift[-1]`.
    """
    shared = lift
    frames = []
    for i, o in enumerate((0, 0, 1, 2, 2, 2, 0, 2, 2)):      # only the eyes, and a blink
        img = kit.canvas((0, 6, 8)); eyes(img, 29, 18, o); frames.append(img)
    for i in range(8):                                        # the jungle lights up round a crouching jaguar
        t = (i + 1) / 8
        img = jungle(i, t); d = ImageDraw.Draw(img)
        side(d, 22, 30, 1.0, sway=math.sin(i * 0.8))
        frames.append(img)
    for i in range(8):                                        # it wiggles its haunches
        img = jungle(8 + i, 1); d = ImageDraw.Draw(img)
        side(d, 22 + (i % 2), 30, 1.0, sway=(-1) ** i)
        frames.append(img)
    from PIL import ImageChops

    def shadow(d, width):
        """The shadow under the jaguar."""
        d.ellipse([32 - width, 28, 32 + width, 31], fill=(8, 22, 10))

    def woods(tick, pan):
        """The jungle slides past as we move round it; the same pan holds afterwards."""
        img = jungle(tick, 1)
        return ImageChops.offset(img, -pan, 0) if pan else img

    for i, t in enumerate((0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0)):              # swings round to face us
        img = woods(16 + i, round(14 * t)); d = ImageDraw.Draw(img)
        shadow(d, 18 - round(4 * t))
        turning(d, t)
        frames.append(img)
    for i, (y, sc) in enumerate(((20, 0.76), (20, 0.76), (21, 0.76), (22, 0.76), (22, 0.76))):   # stares, sinks lower
        img = woods(24 + i, 14); d = ImageDraw.Draw(img)
        shadow(d, 15)
        front(d, 32 + (i % 2 if i > 2 else 0), y, sc, leap=0)
        frames.append(img)
    # one smooth arc: up off the ground, then down onto us, growing faster all the way
    for i, (y, sc, leap) in enumerate(((18, 0.82, 0.3), (14, 0.9, 0.6), (11, 1.0, 0.85), (10, 1.12, 1), (10, 1.28, 1),
                                       (11, 1.5, 1), (12, 1.8, 1), (14, 2.2, 1))):
        img = woods(29 + i, 14); d = ImageDraw.Draw(img)
        shadow(d, max(3, 14 - i * 3))
        front(d, 32, y, sc, leap)
        frames.append(img)
    GOLDEN, LIP, PAD = (200, 118, 6), (25, 8, 4), (188, 155, 105)

    def lips(gap):
        """The two curved gum lines: a snarl, tall in the middle and pinched at the corners."""
        bow = lambda x: max(0.0, 1 - ((x - 32) / 29) ** 2)
        up = lambda x: round(17 - gap / 2 - 6 * bow(x))
        low = lambda x: round(17 + gap / 2 + 7 * bow(x))
        return up, low

    def teeth(d, gap, fill, outline):
        """Both rows of teeth with the jaws `gap` apart."""
        up, low = lips(gap)
        for edge, way, fangs, small in ((up, 1, (19, 45), (25, 29, 33, 37)), (low, -1, (24, 40), (28, 31, 34))):
            for x in small:
                d.polygon([(x - 1, edge(x) - way), (x + 2, edge(x) - way), (x + 0.5, edge(x) + way * 3)], fill=fill)
            for x in fangs:
                d.polygon([(x - 3, edge(x - 3) - way), (x + 3, edge(x + 3) - way), (x, edge(x) + way * 10)], fill=fill, outline=outline)

    def jaws(img, gap):
        """Its face up against the glass, mouth filling the middle."""
        d = ImageDraw.Draw(img)
        up, low = lips(gap)
        top, bottom = 17 - gap / 2, 17 + gap / 2
        upper = [(x, up(x)) for x in range(W)]
        lower = [(x, low(x)) for x in range(W)]
        for line, way, mid in ((upper, -1, top), (lower, 1, bottom)):
            d.polygon(line + [(W - 1, mid + way * 40), (0, mid + way * 40)], fill=(2, 26, 18))         # jungle at the corners
            half = [(32 + 33 * math.cos(a), mid + way * 27 * math.sin(a)) for a in (k * math.pi / 24 for k in range(25))]
            d.polygon(half, fill=GOLDEN)
        d.polygon(upper + lower[::-1], fill=MAW) if gap <= 34 else None
        for x in (-13, 13):                                             # whisker pads, under the nose
            d.ellipse([32 + x - 13, top - 13, 32 + x + 13, top - 2], fill=PAD)
        d.ellipse([15, bottom + 5, 49, bottom + 17], fill=PAD)          # chin
        for line in (upper, lower):                                     # the mouth cut out again over them
            pass
        d.polygon(upper + lower[::-1], fill=MAW) if gap <= 34 else None
        d.line(upper, fill=LIP, width=2); d.line(lower, fill=LIP, width=2)
        d.polygon([(26, top - 14), (38, top - 14), (33, top - 9), (31, top - 9)], fill=PINK)
        d.line([(32, top - 9), (32, up(32) - 1)], fill=LIP)
        for side_ in (-1, 1):
            for k in range(3):
                for n in range(2):
                    d.point((32 + side_ * (9 + k * 4), top - 10 + n * 3 + k % 2), fill=LIP)
                d.line([(32 + side_ * 20, top - 8 + k * 2), (32 + side_ * 31, top - 11 + k * 4)], fill=WHITE)
            ex = 32 + side_ * 18                                        # eyes above the muzzle
            d.polygon([(ex - side_ * 6, top - 15), (ex + side_ * 5, top - 20), (ex + side_ * 3, top - 14)], fill=EYE)
            d.line([(ex, top - 18), (ex, top - 15)], fill=BLACK)
            rosette(d, 32 + side_ * 28, round(top - 6)); rosette(d, 32 + side_ * 27, round(bottom + 6)); rosette(d, 32 + side_ * 21, round(bottom + 12))
        teeth(d, gap, WHITE, (150, 140, 120))
        return img

    near = frames[-1]
    MAW = (90, 6, 16)

    lift = shared

    for i, gap in enumerate((12, 20, 28, 31, 31)):                     # the mouth opens wide around us
        img = near.copy()
        d = ImageDraw.Draw(img)
        rx, ry = 16 + i * 10, 8 + i * 7
        d.ellipse([32 - rx, 16 - ry, 32 + rx, 16 + ry], fill=MAW)
        frames.append(jaws(img, gap) if i else img)
    for gap in (20, 6, -3):                                            # SNAP
        frames.append(jaws(kit.canvas(MAW), gap))
    bite = frames[-1]
    for i in range(4):                                                 # teeth sink in: the screen cracks and shakes
        img = kit.canvas(); img.paste(bite, ((-1) ** i * max(0, 2 - i), 0))
        d = ImageDraw.Draw(img)
        for x in (19, 24, 40, 45):
            rng = random.Random(x)
            y = 16 + (5 if x in (19, 45) else -5)
            for k in range(5):
                a = rng.uniform(0, math.tau); r = 3 + i * 2.5
                d.line([(x, y), (x + math.cos(a) * r, y + math.sin(a) * r)], fill=WHITE)
        frames.append(img)
    for i, gap in enumerate((0, 5, 12, 20, 29, 39, 50, 66)):          # and the jaws tear it open onto the trophy
        img = lift[i].copy()
        jawed = jaws(kit.canvas(), gap)
        mask = Image.new("L", (W, H), 255); md = ImageDraw.Draw(mask)
        up, low = lips(gap)
        if gap > 0:
            md.polygon([(x, up(x) + 1) for x in range(W)] + [(x, low(x) - 1) for x in range(W - 1, -1, -1)], fill=0)
        teeth(md, gap, 255, 255)
        img.paste(jawed, (0, 0), mask)
        frames.append(img)
    frames += lift[8:]
    return frames
