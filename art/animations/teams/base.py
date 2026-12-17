"""What a team supplies. Subclass Team in a new file and override what should look different.

A new instance is made for every animation, so a team may keep a seeded random generator.
"""

from dataclasses import dataclass

from PIL import ImageDraw

import kit


@dataclass(frozen=True)
class Colors:
    primary: tuple  # letter fill
    secondary: tuple  # letter fill while flashing
    outline: tuple  # letter outline
    highlight: tuple  # glint, and outline while flashing


class Team:
    name = None  # folder name for this team's files
    colors = None

    # Required: how the team gets from nothing to a full panel, then uncovers the card.

    def intro(self):
        """Frames for the big events (goal, win). The last one hides the whole panel."""
        raise NotImplementedError

    def quick_intro(self):
        """Frames for events during play (power play, kill). Keep it short."""
        raise NotImplementedError

    def intro_frames(self, event):
        """The intro for one event. Override to give events of the same length different art."""
        return self.quick_intro() if event.quick else self.intro()

    def uncover(self, card, progress):
        """Draw what is left of the intro's cover over `card`; progress goes from 0 to 1."""
        raise NotImplementedError

    # Optional styling behind and in front of the words.

    def uncover_frames(self, event):
        """How many frames the reveal takes. Override to ask for longer or shorter than the event's."""
        return event.uncover

    def two_line_colors(self, flash):
        """(fill, drop shadow) for a two-line card's letters; `flash` is true while they flash."""
        return (self.colors.outline if flash else self.colors.highlight), self.colors.primary

    def background(self, img, tick):
        pass

    def foreground(self, img, tick):
        pass

    def sparkle(self, img, tick, x0, x1, y0, y1):
        """A few highlight pixels in a box, used by the kill card."""
        d = ImageDraw.Draw(img)
        for n in range(6):
            x = x0 + (n * 17 + tick // 2 * 11) % (x1 - x0)
            y = y0 + (n * 7 + tick // 2 * 5) % (y1 - y0)
            if 0 <= x < kit.W and 0 <= y < kit.H:
                d.point((x, y), fill=self.colors.highlight)
