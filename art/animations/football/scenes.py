"""The seven events. Each takes a team's Kit and returns its frames, 80 ms apiece.

Every event has its own action, card and reveal, so they can be told apart without the words.
Touchdown and win are long; the rest are short.
"""

import math
import random

from PIL import Image, ImageDraw

import kit
from football import figures, letters
from kit import BLACK, H, W

WHITE = (255, 255, 255)
GOLD = (255, 200, 0)
TURF = (0, 70, 20)
LINE = (120, 150, 120)
OFFICIAL = ((225, 225, 225), (40, 40, 40))
# The other side in a scene, so the team's own players stand out.
RIVAL = ((105, 105, 115), (170, 170, 175))


def mix(color, other, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(color, other))


class Kit:
    """One team's colors, and the shades the scenes make from them."""

    def __init__(self, main, accent):
        self.main, self.accent = tuple(main), tuple(accent)
        self.players = (self.main, self.accent)
        self.deep = mix(self.main, BLACK, 0.65)
        self.pale = mix(self.main, WHITE, 0.55)


def words(img, mask, fill, edge=BLACK):
    kit.draw_word(img, mask, fill=fill, outline=edge)


def shaded(img, mask, fill, shadow=BLACK):
    kit.draw_small_word(img, mask, fill=fill, shadow=shadow)


def field(img, scroll=0, top=26):
    """Turf along the bottom with yard lines; `scroll` moves them left as a runner goes right."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, top, W - 1, H - 1], fill=TURF)
    d.line([(0, top), (W - 1, top)], fill=LINE)
    for x in range(-(scroll % 12), W, 12):
        d.line([(x, top + 2), (x, H - 1)], fill=LINE)


def reveal(old, new, keep):
    """`new` wherever `keep(x, y)` says the old frame is gone."""
    img = old.copy()
    px, src = img.load(), new.load()
    for y in range(H):
        for x in range(W):
            if keep(x, y):
                px[x, y] = src[x, y]
    return img


RUN = ["run1", "run2", "run3", "run2"]


# --- Touchdown: a sprint into the end zone, a spike, and the card bursts from the ball ------------


def touchdown(team):
    def endzone(img, left):
        d = ImageDraw.Draw(img)
        if left < W:
            d.rectangle([left, 26, W - 1, H - 1], fill=team.main)
            for x in range(left + 3, W + 6, 6):
                d.line([(x, 26), (x - 5, H - 1)], fill=team.accent)
            d.line([(left, 25), (left, H - 1)], fill=WHITE, width=2)
            d.rectangle([left - 1, 22, left, 25], fill=(255, 110, 0))

    frames = []
    for i in range(20):  # the run: the field scrolls past, then the goal line arrives
        img = kit.canvas()
        field(img, i * 4)
        endzone(img, max(34, W + 10 - max(0, i - 8) * 4))
        x = 14 + max(0, i - 10) * 3
        for n in range(3):
            ImageDraw.Draw(img).line([(x - 16 - n * 2, 10 + n * 6), (x - 10, 10 + n * 6)], fill=team.deep)
        hand = figures.player(img, x, 18 - (i % 2), RUN[i % 4], team.players)
        figures.ball(img, hand[0] - 2, hand[1] + 1, -0.5, 3)
        frames.append(img)
    for i, pose in enumerate(["stand", "spike_up", "spike_up", "spike_up", "spike_down", "spike_down"]):
        img = kit.canvas()
        field(img)
        endzone(img, 34)
        hand = figures.player(img, 44, 18, pose, team.players)
        if pose != "spike_down":
            figures.ball(img, hand[0] + 1, hand[1] - 2, -1.0, 3.5)
        else:
            figures.ball(img, 54, 24 - (i - 4) * 5, 1.2 + i, 3.5)
        frames.append(img)
    last = frames[-1]

    def card(tick):
        img = kit.canvas(team.deep)
        d = ImageDraw.Draw(img)
        for x in range(-40 + (tick * 2) % 14, W + 14, 14):
            d.polygon([(x, H), (x + 6, H), (x + 22, 0), (x + 16, 0)], fill=mix(team.main, BLACK, 0.35))
        flash = tick < 18 and (tick // 3) % 2 == 1
        fill, edge = (team.accent if flash else WHITE), BLACK
        words(img, letters.tall("TOUCH", 1), fill, edge)
        words(img, letters.tall("DOWN!", 17), fill, edge)
        return img

    for i in range(6):  # a ring from the ball
        radius = (i + 1) * 11
        img = reveal(last, card(i), lambda x, y: math.hypot(x - 52, y - 24) <= radius)
        ImageDraw.Draw(img).ellipse([52 - radius, 24 - radius, 52 + radius, 24 + radius], outline=WHITE, width=2)
        frames.append(img)
    return frames + [card(i + 6) for i in range(30)]


# --- Field goal: the kick tumbles between the uprights --------------------------------------------


def field_goal(team):
    frames = []
    for i in range(16):
        img = kit.canvas()
        field(img, top=28)
        through = i >= 11
        figures.goalposts(img, color=WHITE if through and i % 2 else GOLD, top=1, crossbar=18, half=14, foot=28)
        t = min(i / 12, 1.0)
        length = 4.5 - 2 * t
        if i < 2:
            figures.ball(img, 19, 26, -1.2, length)
        else:
            figures.ball(img, 14 + t * 18, 30 - 36 * t + 17 * t * t, i * 1.3, length)
        if i < 4:
            figures.player(img, 8, 20, "run3" if i < 2 else "leap", team.players)
        if through:
            for x, flip in ((7, False), (57, True)):  # the officials signal that it's good
                figures.player(img, x, 19, "arms_up", OFFICIAL, flip=flip)
        frames.append(img)

    def card(tick):
        img = kit.canvas()
        figures.goalposts(img, color=mix(GOLD, BLACK, 0.55), top=0, crossbar=29, half=30, foot=31)
        flash = tick < 12 and (tick // 3) % 2 == 1
        fill, shadow = (WHITE, team.main) if flash else (team.main, team.pale)
        shaded(img, letters.tall("FIELD", 1), fill, shadow)
        shaded(img, letters.tall("GOAL", 17), fill, shadow)
        return img

    for i in range(4):  # opens from the middle of the posts
        half = (i + 1) * 8
        img = reveal(frames[15], card(i), lambda x, y: abs(x - 32) <= half)
        ImageDraw.Draw(img).line([(32 - half, 0), (32 - half, H)], fill=team.accent)
        ImageDraw.Draw(img).line([(32 + half, 0), (32 + half, H)], fill=team.accent)
        frames.append(img)
    return frames + [card(i + 4) for i in range(18)]


# --- Two-point try: a dive over the pile, then +2 slams down --------------------------------------


def two_point(team):
    frames = []
    for i in range(14):
        img = kit.canvas()
        field(img)
        d = ImageDraw.Draw(img)
        d.line([(48, 26), (48, H - 1)], fill=WHITE, width=2)
        d.rectangle([47, 21, 49, 25], fill=(255, 110, 0))
        figures.player(img, 24, 24, "crouch", RIVAL)
        figures.player(img, 38, 24, "crouch", RIVAL, flip=True)
        t = i / 13
        x, y = round(4 + 42 * t), round(20 - 44 * t + 40 * t * t)
        hand = figures.player(img, x, y, "dive", team.players)
        figures.ball(img, hand[0] + 2, hand[1], 0.2, 3)
        frames.append(img)

    def card(tick):
        img = kit.canvas(mix(team.accent, BLACK, 0.8))
        d = ImageDraw.Draw(img)
        for ring in range(3):
            r = (tick * 3 + ring * 14) % 42
            d.ellipse([32 - r * 1.4, 12 - r, 32 + r * 1.4, 12 + r], outline=team.deep)
        # A plus and a two, 20 px high with 4 px strokes.
        big = Image.new("1", (W, H), 0)
        b = ImageDraw.Draw(big)
        for box in [(14, 9, 27, 12), (19, 4, 22, 17), (35, 1, 49, 4), (46, 1, 49, 12), (35, 9, 49, 12),
                    (35, 9, 38, 20), (35, 17, 49, 20)]:
            b.rectangle(box, fill=1)
        words(img, big, team.main if (tick // 3) % 2 == 0 or tick > 11 else WHITE, WHITE if tick > 11 else team.deep)
        shaded(img, letters.small("2 POINTS", 23), WHITE)
        return img

    for i in range(5):  # slams down and shakes the panel
        first = card(i)
        if i < 3:
            img = frames[13].copy()
            img.paste(first, (0, (-24, -14, -5)[i]))
        else:
            img = kit.canvas()
            img.paste(first, ((2, -2)[i - 3], (1, -1)[i - 3]))
        frames.append(img)
    return frames + [card(i + 5) for i in range(18)]


# --- Safety: the carrier is swallowed in his own end zone, and the jaws close ---------------------


def safety(team):
    def zone(img):
        d = ImageDraw.Draw(img)
        field(img)
        d.rectangle([0, 27, 40, H - 1], fill=mix(RIVAL[0], BLACK, 0.55))
        d.line([(41, 26), (41, H - 1)], fill=WHITE, width=2)

    frames = []
    for i in range(12):
        img = kit.canvas()
        zone(img)
        close = min(i, 7)
        down = i >= 8
        if down:
            figures.player(img, 24, 24, "dive", RIVAL, flip=True)
        else:
            figures.player(img, 24, 18, "run2", RIVAL, flip=True)
        figures.player(img, close * 2, 18 if not down else 21, "hit", team.players)
        figures.player(img, 56 - close * 3 - 2, 18 if not down else 21, "hit", team.players, flip=True)
        if i in (7, 8):
            d = ImageDraw.Draw(img)
            for n in range(10):
                a = n * math.pi / 5
                d.line([(24 + 6 * math.cos(a), 12 + 6 * math.sin(a)), (24 + 13 * math.cos(a), 12 + 13 * math.sin(a))], fill=GOLD)
        frames.append(img)

    def card(tick):
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        for y0 in (0, 27):  # warning chevrons top and bottom, running opposite ways
            shift = (tick if y0 == 0 else -tick) % 10
            for x in range(-10 + shift, W + 10, 10):
                d.polygon([(x, y0), (x + 4, y0), (x + 8, y0 + 4), (x + 4, y0 + 4)], fill=team.main)
        flash = (tick // 3) % 2 == 1 and tick < 12
        shaded(img, letters.tall("SAFETY", 6), team.accent if flash else WHITE, team.deep)
        if tick > 8:
            shaded(img, letters.small("+2", 20), WHITE)
        return img

    closed = []
    for i in range(4):  # jaws bite shut from top and bottom
        img = frames[11].copy()
        d = ImageDraw.Draw(img)
        depth = (i + 1) * 4
        for edge, way in ((0, 1), (H - 1, -1)):
            d.rectangle([0, min(edge, edge + way * (depth - 5)), W - 1, max(edge, edge + way * (depth - 5))], fill=team.main) if depth > 5 else None
            base = edge + way * max(depth - 5, 0)
            for x in range(0 if way == 1 else -4, W, 8):
                d.polygon([(x, base), (x + 8, base), (x + 4, base + way * 7)], fill=team.main)
        closed.append(img)
    frames += closed
    shut = closed[-1]
    for i in range(4):  # and part again on the card
        half = (i + 1) * 5
        frames.append(reveal(shut, card(i), lambda x, y: abs(y - 15.5) <= half))
    return frames + [card(i + 4) for i in range(18)]


# --- Interception: a defender leaps into the pass and takes it back the other way -----------------


def interception(team):
    frames = []
    for i in range(16):
        img = kit.canvas()
        catch = 7
        if i <= catch:  # the pass comes in from the left as the defender goes up for it
            field(img)
            t = i / catch
            figures.player(img, 54, 18, "run1" if i < 5 else "arms_up", RIVAL, flip=True)
            figures.player(img, 38, 18 - round(5 * math.sin(t * math.pi / 2)), "leap", team.players, flip=True)
            for n in range(1, 4):
                u = max(t - n * 0.09, 0)
                ImageDraw.Draw(img).point((u * 32, 16 - 18 * u + 12 * u * u), fill=(150, 150, 150))
            figures.ball(img, t * 32, 16 - 18 * t + 12 * t * t - 9 * t * t * 0.6, -0.5 + t, 3.5)
        else:  # and runs it back
            field(img, -(i - catch) * 4)
            x = 38 - (i - catch) * 4
            for n in range(4):
                ImageDraw.Draw(img).line([(x + 12 + n * 3, 7 + n * 5), (x + 26 + n * 3, 7 + n * 5)], fill=team.main)
            hand = figures.player(img, x, 18 - (i % 2), RUN[i % 4], team.players, flip=True)
            figures.ball(img, hand[0] + 2, hand[1] + 1, 0.5, 3)
        if i == catch:
            ImageDraw.Draw(img).ellipse([22, -4, 40, 12], outline=WHITE, width=2)
        frames.append(img)

    def card(tick):
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        rng = random.Random(11)
        for _ in range(16):
            y, x, length = rng.choice([0, 16, 31]), rng.randrange(96), rng.randrange(6, 18)
            x = (x - tick * 7) % 96 - 16
            d.line([(x, y), (x + length, y)], fill=team.main)
        flash = (tick // 3) % 2 == 1 and tick < 12
        shaded(img, letters.tall("PICKED", 2), WHITE if flash else team.main, team.main if flash else team.pale)
        shaded(img, letters.tall("OFF!", 17), WHITE, team.main)
        return img

    for i in range(4):  # swiped on from the right, behind a team-color blade
        edge = W + 8 - (i + 1) * 20
        img = reveal(frames[15], card(i), lambda x, y: x >= edge + y // 3 + 6)
        ImageDraw.Draw(img).polygon([(edge, 0), (edge + 6, 0), (edge + 16, H), (edge + 10, H)], fill=team.main)
        frames.append(img)
    return frames + [card(i + 4) for i in range(18)]


# --- Fumble recovery: the ball squirts loose, bounces, and our player smothers it -----------------


BOUNCES = [(30, 12), (33, 15), (36, 19), (39, 24), (41, 19), (43, 16), (45, 19), (46, 24), (47, 21), (48, 23), (48, 24)]


def fumble_recovery(team):
    frames = []
    for i in range(17):
        img = kit.canvas()
        field(img)
        figures.player(img, 24 - max(0, i - 3) // 2, 18 if i < 4 else 21, "run2" if i < 4 else "crouch", RIVAL)
        if i < len(BOUNCES):
            x, y = BOUNCES[i]
            figures.ball(img, x, y, i * 1.7, 3.5)
        dive = i - 7
        if dive >= 0:
            t = min(dive / 4, 1.0)
            figures.player(img, round(2 + 34 * t), round(12 + 11 * t - 6 * math.sin(t * math.pi)), "dive", team.players)
        if i >= 11:
            figures.ball(img, 51, 24, 0.1, 3)
            d = ImageDraw.Draw(img)
            rng = random.Random(i)
            for _ in range((i - 10) * 7):
                x, y, r = 46 + rng.randint(-20, 18), 26 + rng.randint(-6, 3), rng.choice([0, 1, 1, 2])
                d.ellipse([x - r, y - r, x + r, y + r], fill=rng.choice([(150, 130, 90), (110, 95, 70)]))
        frames.append(img)

    def card(tick):
        img = kit.canvas(mix(team.main, BLACK, 0.8))
        flash = (tick // 3) % 2 == 1 and tick < 12
        shaded(img, letters.tall("FUMBLE", 2), WHITE if flash else team.main, team.main if flash else team.pale)
        shaded(img, letters.small("OUR BALL", 20), WHITE)
        d = ImageDraw.Draw(img)
        d.line([(0, 30), (W - 1, 30)], fill=team.accent)
        x = (tick * 4) % 80 - 8
        figures.ball(img, x, 29 - abs(math.sin(tick * 0.9)) * 2, tick * 1.1, 2.5)
        return img

    order = list(range(W * H // 16))
    random.Random(5).shuffle(order)
    rank = {cell: n for n, cell in enumerate(order)}
    for i in range(4):  # breaks up in blocks, like turf thrown up
        share = (i + 1) / 4 * len(order)
        frames.append(reveal(frames[16], card(i), lambda x, y: rank[(y // 4) * 16 + x // 4] < share))
    return frames + [card(i + 4) for i in range(18)]


# --- Win: the trophy goes up under confetti, then WIN with fireworks ------------------------------


def _confetti(img, tick, team, rows=H, count=46):
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    for n in range(count):
        x, start, speed = rng.randrange(W), rng.randrange(-40, rows), rng.choice([1, 1, 2])
        y = (start + tick * speed + 40) % (rows + 40) - 40
        if y >= 0:
            x += round(math.sin(tick * 0.5 + n) * 1.5)
            color = (team.main, team.accent, WHITE, GOLD)[n % 4]
            d.line([(x, y), (x + (n + tick) % 2, y + 1 - (n + tick) % 2)], fill=color)


def _trophy(img, x, y):
    """A plain cup, its rim at `y`."""
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        d.ellipse([x + side * 7 - 3, y + 1, x + side * 7 + 3, y + 6], outline=GOLD)
    d.polygon([(x - 6, y), (x + 6, y), (x + 4, y + 6), (x + 1, y + 8), (x - 1, y + 8), (x - 4, y + 6)], fill=GOLD)
    d.line([(x - 3, y + 1), (x - 2, y + 5)], fill=(255, 245, 180))
    d.rectangle([x - 1, y + 8, x + 1, y + 10], fill=GOLD)
    d.rectangle([x - 4, y + 11, x + 4, y + 12], fill=GOLD)


def win(team):
    frames = []
    for i in range(26):
        img = kit.canvas()
        d = ImageDraw.Draw(img)
        lift = min(max(i - 6, 0), 8)
        for side, x in ((-1, 6), (1, 58)):  # beams sweeping the night
            swing = round(math.sin(i * 0.35) * 10) * side
            d.polygon([(x - 2, H), (x + 2, H), (x - side * 14 + swing + 5, 0), (x - side * 14 + swing - 5, 0)], fill=mix(team.main, BLACK, 0.7))
        field(img, top=29)
        for x, flip in ((11, False), (53, True)):
            figures.player(img, x, 21 - (1 if (i + (x > 30) * 2) % 6 < 3 and i > 10 else 0), "arms_up" if i > 9 else "stand", team.players, flip=flip)
        figures.player(img, 32, 22, "arms_up" if i > 5 else "stand", team.players)
        _trophy(img, 32, 17 - lift - (3 if i > 5 else 0))
        if i > 11:
            _confetti(img, i - 12, team)
        frames.append(img)

    def card(tick):
        img = kit.canvas()
        _confetti(img, tick + 14, team)
        flash = tick < 18 and (tick // 3) % 2 == 1
        kit.draw_word(img, kit.word_mask(("WIN",)), fill=team.accent if flash else team.main,
                      outline=WHITE, glint=GOLD, tick=tick)
        kit.fireworks(img, tick, [(6, 8, 0), (57, 7, 5), (10, 22, 11), (54, 21, 15), (5, 12, 20), (59, 14, 24),
                                  (7, 7, 32), (56, 23, 36)], [WHITE, team.main, GOLD, team.accent])
        return img

    for i in range(6):  # the card comes down like a curtain of color
        front = (i + 1) * 9
        img = reveal(frames[25], card(i), lambda x, y: y < front - 10 - (x // 4 % 2) * 3)
        d = ImageDraw.Draw(img)
        for x in range(0, W, 4):
            y = front - (x // 4 % 2) * 3
            d.rectangle([x, y - 10, x + 3, y - 1], fill=team.main if x // 4 % 2 else team.accent)
        frames.append(img)
    return frames + [card(i + 6) for i in range(48)]
