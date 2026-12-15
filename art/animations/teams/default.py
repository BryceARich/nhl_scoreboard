"""The art a team gets until it has its own file: a slanted wipe in its colors."""

import kit
from kit import BLACK, H, W
from teams.base import Colors, Team

WHITE = (255, 255, 255)
# Letters dimmer than this are lifted: navy and deep red barely show on the panels.
MIN_LUMA = 75
# Fills brighter than this get a darker outline, since a pale one would merge with them.
LIGHT_LUMA = 140
# How far the slanted edge has to travel to cross the panel.
SPAN = W + H // 2


def luma(color):
    """How bright a color looks, 0..255."""
    r, g, b = color
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def mix(color, other, amount):
    return tuple(round(a + (b - a) * amount) for a, b in zip(color, other))


def lift(color):
    """The color, made bright enough to read: brighter in its own hue first, then paler."""
    if luma(color) >= MIN_LUMA:
        return color
    scale = min(MIN_LUMA / max(luma(color), 1), 255 / max(max(color), 1))
    brighter = tuple(min(255, round(v * scale)) for v in color)
    if luma(brighter) >= MIN_LUMA:
        return brighter
    return mix(brighter, WHITE, (MIN_LUMA - luma(brighter)) / (255 - luma(brighter)))


def colors_for(rgb):
    """The four colors of the card, all worked out from the team's one color."""
    fill = lift(rgb)
    outline = mix(fill, BLACK, 0.5) if luma(fill) > LIGHT_LUMA else mix(fill, WHITE, 0.65)
    return Colors(primary=fill, secondary=mix(fill, BLACK, 0.4), outline=outline, highlight=WHITE)


class DefaultTeam(Team):
    exact_colors = True  # the letters are meant to be the color in TeamColors

    def __init__(self, name, rgb):
        self.name = name
        self.colors = colors_for(rgb)
        # Stripes behind the leading edge, as (width, color); the team color follows them.
        self.stripes = [(3, WHITE), (7, mix(self.colors.primary, WHITE, 0.45)), (8, self.colors.secondary)]
        self.depth = sum(width for width, _ in self.stripes)

    def intro(self):
        """Two passes: a stripe cluster on black, then the team color filling the panel."""
        dark = kit.canvas()
        first = [self._sweep(dark, (i + 1) / 9, tail=True) for i in range(9)]
        return first + [self._sweep(dark, (i + 1) / 9) for i in range(9)] + [self._sweep(dark, 1.0)] * 2

    def quick_intro(self):
        return [self._sweep(kit.canvas(), (i + 1) / 5) for i in range(5)]

    def uncover(self, card, progress):
        """The back of the wipe crosses the panel, leaving the card behind it."""
        edge = (SPAN + self.depth) * progress
        px = card.load()
        for y in range(H):
            for x in range(W):
                ahead = self._position(x, y) - edge
                if ahead >= 0:
                    px[x, y] = self.colors.primary
                elif ahead >= -self.depth:
                    px[x, y] = self._stripe(ahead + self.depth)

    def _sweep(self, base, progress, tail=False):
        """The wipe's front, part of the way across `base`. With `tail`, only the stripes show."""
        img = base.copy()
        front = (SPAN + self.depth) * progress
        px = img.load()
        for y in range(H):
            for x in range(W):
                behind = front - self._position(x, y)
                if 0 < behind <= self.depth:
                    px[x, y] = self._stripe(behind)
                elif behind > self.depth and not tail:
                    px[x, y] = self.colors.primary
        return img

    def _position(self, x, y):
        """Where a pixel lies along the wipe: the edge leans like a skate blade."""
        return x + (H - 1 - y) // 2

    def _stripe(self, behind):
        for width, color in self.stripes:
            if behind <= width:
                return color
            behind -= width
        return self.colors.primary
