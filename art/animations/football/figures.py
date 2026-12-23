"""Original players, ball and props, drawn from joints so a pose is a handful of points."""

import math

from PIL import ImageDraw

SKIN = (200, 135, 90)
PANTS = (210, 210, 215)
MASK = (150, 150, 160)
LEATHER = (185, 90, 30)
LACE = (255, 255, 255)

# Joints as (x, y) from the hips, facing right: head (helmet centre), neck, then knee and foot for
# each leg, elbow and hand for each arm. The first leg and arm are the far ones.
POSES = {
    "run1": dict(head=(3, -10), neck=(2, -7), legs=[((-3, 3), (-7, 3)), ((4, 2), (4, 7))], arms=[((5, -5), (7, -8)), ((-2, -4), (-4, -1))]),
    "run2": dict(head=(3, -10), neck=(2, -7), legs=[((1, 4), (-2, 7)), ((2, 3), (0, 7))], arms=[((2, -3), (5, -4)), ((0, -3), (2, -1))]),
    "run3": dict(head=(3, -10), neck=(2, -7), legs=[((4, 2), (6, 6)), ((-3, 3), (-6, 5))], arms=[((-2, -5), (-5, -4)), ((5, -3), (7, -6))]),
    "stand": dict(head=(0, -11), neck=(0, -8), legs=[((-2, 4), (-3, 8)), ((2, 4), (3, 8))], arms=[((-4, -4), (-4, 0)), ((4, -4), (4, 0))]),
    "spike_up": dict(head=(0, -11), neck=(0, -8), legs=[((-3, 4), (-4, 8)), ((3, 4), (4, 8))], arms=[((-4, -5), (-5, -1)), ((4, -10), (5, -15))]),
    "spike_down": dict(head=(2, -9), neck=(1, -6), legs=[((-3, 4), (-4, 8)), ((3, 4), (4, 8))], arms=[((-4, -5), (-6, -4)), ((6, -3), (8, 1))]),
    "leap": dict(head=(1, -11), neck=(0, -8), legs=[((-2, 3), (-6, 5)), ((3, 3), (1, 7))], arms=[((-4, -6), (-5, -2)), ((4, -12), (6, -16))]),
    "dive": dict(head=(10, -2), neck=(7, -1), legs=[((-4, 1), (-9, 0)), ((-4, 2), (-8, 4))], arms=[((9, 2), (12, 3)), ((11, -1), (15, -2))]),
    "crouch": dict(head=(5, -5), neck=(3, -3), legs=[((-3, 2), (-3, 6)), ((3, 2), (2, 6))], arms=[((3, 1), (4, 6)), ((6, 0), (8, 4))]),
    "hit": dict(head=(6, -6), neck=(4, -5), legs=[((-2, 3), (-6, 6)), ((1, 4), (-2, 7))], arms=[((8, -6), (11, -6)), ((7, -2), (11, -2))]),
    "arms_up": dict(head=(0, -11), neck=(0, -8), legs=[((-2, 4), (-3, 8)), ((2, 4), (3, 8))], arms=[((-5, -10), (-4, -15)), ((5, -10), (4, -15))]),
}


def player(img, x, y, pose, colors, flip=False):
    """Draw a player with hips at (x, y). `colors` is (jersey and helmet, stripe)."""
    main, accent = colors
    d = ImageDraw.Draw(img)
    p = POSES[pose]
    side = -1 if flip else 1
    at = lambda pt: (x + side * pt[0], y + pt[1])
    dim = lambda c: tuple(v * 3 // 5 for v in c)

    def leg(joints, shade):
        knee, foot = at(joints[0]), at(joints[1])
        d.line([(x, y), knee], fill=shade(PANTS), width=3)
        d.line([knee, foot], fill=shade(main), width=2)
        d.line([foot, (foot[0] + side, foot[1])], fill=shade(LACE), width=2)

    def arm(joints, shade):
        shoulder, elbow, hand = at((p["neck"][0], p["neck"][1] + 1)), at(joints[0]), at(joints[1])
        d.line([shoulder, elbow], fill=shade(main), width=3)
        d.line([elbow, hand], fill=shade(SKIN), width=2)

    leg(p["legs"][0], dim)
    arm(p["arms"][0], dim)
    d.line([(x, y), at(p["neck"])], fill=main, width=6)
    mid = at((p["neck"][0] / 2, p["neck"][1] / 2 - 1))
    d.line([(mid[0] - 1, mid[1]), (mid[0] + 1, mid[1])], fill=accent, width=1)
    leg(p["legs"][1], lambda c: c)
    hx, hy = at(p["head"])
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=main)
    d.line([(hx - side * 2, hy - 2), (hx + side, hy - 3)], fill=accent)
    d.rectangle([min(hx + side, hx + side * 2), hy, max(hx + side, hx + side * 2), hy + 1], fill=SKIN)
    d.line([(hx + side * 3, hy), (hx + side * 3, hy + 2)], fill=MASK)
    d.point((hx + side * 4, hy + 1), fill=MASK)
    arm(p["arms"][1], lambda c: c)
    return at(p["arms"][1][1])


def ball(img, x, y, angle=0.0, length=4.0):
    """A football centred at (x, y), its long axis turned `angle` radians."""
    d = ImageDraw.Draw(img)
    cos, sin = math.cos(angle), math.sin(angle)
    wide = length * 0.55
    point = lambda u, v: (x + u * cos - v * sin, y + u * sin + v * cos)
    outline = [(length, 0), (length * 0.5, wide * 0.85), (0, wide), (-length * 0.5, wide * 0.85),
               (-length, 0), (-length * 0.5, -wide * 0.85), (0, -wide), (length * 0.5, -wide * 0.85)]
    d.polygon([point(u, v) for u, v in outline], fill=LEATHER)
    d.line([point(-length * 0.4, -0.3), point(length * 0.4, -0.3)], fill=LACE)


def goalposts(img, x=32, color=(255, 215, 0), top=1, crossbar=17, half=15, foot=28):
    d = ImageDraw.Draw(img)
    for edge in (x - half, x + half):
        d.line([(edge, top), (edge, crossbar)], fill=color, width=2)
    d.line([(x - half, crossbar), (x + half, crossbar)], fill=color, width=2)
    d.line([(x, crossbar), (x, foot)], fill=color, width=2)
