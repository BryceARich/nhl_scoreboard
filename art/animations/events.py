"""The events every team gets. A new event is one entry here; no team file changes."""

from dataclasses import dataclass

import kit


@dataclass(frozen=True)
class Event:
    lines: tuple  # one word, or two shorter ones
    quick: bool  # use the team's short intro, for events during play
    uncover: int  # frames spent revealing the card
    hold: int  # frames the card stays up
    flash: int = 0  # flash the colours for this many hold frames
    fireworks: bool = False
    rise: bool = False  # letters pop up from below and bounce, with sparkles


EVENTS = {
    "goal": Event(("GOAL",), quick=False, uncover=9, hold=30, flash=12),
    "win": Event(("WIN",), quick=False, uncover=9, hold=54, flash=18, fireworks=True),
    "power_play": Event(("POWER", "PLAY"), quick=True, uncover=4, hold=16, flash=12),
    "penalty_kill": Event(("1-UP",), quick=True, uncover=4, hold=20, rise=True),
}

# (x, y, start frame) for the win's fireworks, kept to the sides of the word.
BURSTS = [(6, 8, 4), (57, 7, 9), (10, 22, 15), (54, 21, 19), (5, 12, 24), (59, 14, 28)]
# How far below its resting place a rising word is, frame by frame.
BOUNCE = [22, 15, 9, 4, 0, -4, -5, -3, 0, 1, 0]


def _card(team, event, tick, hold_tick):
    """One frame of the card. hold_tick is negative while the cover is still coming off."""
    colours = team.colours
    img = kit.canvas()
    team.background(img, tick)
    flash = 0 <= hold_tick < event.flash and (hold_tick // 3) % 2 == 1
    dy = BOUNCE[min(tick, len(BOUNCE) - 1)] if event.rise else 0
    mask = kit.word_mask(event.lines, dy)
    if len(event.lines) > 1:
        kit.draw_small_word(img, mask, fill=colours.outline if flash else colours.highlight, shadow=colours.primary)
    else:
        kit.draw_word(
            img,
            mask,
            fill=colours.secondary if flash else colours.primary,
            outline=colours.highlight if flash else colours.outline,
            glint=colours.highlight,
            tick=tick,
        )
    if event.fireworks and hold_tick >= 0:
        kit.fireworks(img, hold_tick, BURSTS, [colours.highlight, colours.outline, colours.primary])
    if event.rise and tick >= 6:
        team.sparkle(img, tick, 0, kit.W, 0, 7)
    if len(event.lines) == 1:  # two lines fill the panel, leaving no room in front
        team.foreground(img, tick)
    return img


def build(team, event):
    """The finished frames for one team and event."""
    frames = list(team.quick_intro() if event.quick else team.intro())
    for i in range(event.uncover):
        img = _card(team, event, i, -1)
        team.uncover(img, (i + 1) / event.uncover)
        frames.append(img)
    frames += [_card(team, event, i + event.uncover, i) for i in range(event.hold)]
    return [kit.cap(f) for f in frames]
