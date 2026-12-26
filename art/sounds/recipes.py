"""One original sound per event, by sport. Each is a function returning samples.

Every clip is shorter than the shortest animation for its event (tests/test_sounds.py checks).
Nothing here imitates a team's horn, song or a broadcast. A team's own sound goes in its own recipe later.
"""

from synth import join, mix, noise, silence, tone

# Notes, in Hz.
C4, E4, G4, C5, E5, G5, C6 = 262, 330, 392, 523, 659, 784, 1047


def _fanfare(notes, step=0.16, last=0.5):
    parts = [tone(f, step, "square", 0.35) for f in notes[:-1]]
    parts.append(mix(tone(notes[-1], last, "square", 0.35), tone(notes[-1] / 2, last, "saw", 0.25)))
    return join(*parts)


def nhl_goal():
    return mix(join(_fanfare([C5, E5, G5, C6, G5, C6], 0.14, 0.7)), join(silence(0.3), noise(0.9, 0.12, release=0.6)))


def nhl_win():
    return _fanfare([C5, G4, C5, E5, G5, E5, G5, C6], 0.17, 0.8)


def nhl_power_play():
    return join(tone(C4, 0.5, "saw", 0.4, glide_to=G4), tone(G4, 0.4, "saw", 0.4, glide_to=C5), tone(C5, 0.3, "square", 0.3))


def nhl_penalty_kill():
    return join(tone(G4, 0.15, "square", 0.35), tone(E4, 0.15, "square", 0.35), tone(C4, 0.5, "saw", 0.4, glide_to=C4 / 2))


def nfl_touchdown():
    return _fanfare([C5, C5, G4, C5, E5, G5, C6, G5, C6], 0.14, 0.9)


def nfl_field_goal():
    return join(tone(G4, 0.12, "square", 0.35), tone(C5, 0.12, "square", 0.35), tone(E5, 0.12, "square", 0.35), tone(G5, 0.6, "square", 0.35, glide_to=G5 * 1.02))


def nfl_two_point():
    return join(tone(E5, 0.12, "square", 0.35), tone(E5, 0.12, "square", 0.35), tone(G5, 0.5, "square", 0.35))


def nfl_safety():
    return join(tone(C5, 0.2, "saw", 0.35), tone(G4, 0.2, "saw", 0.35), tone(C4, 0.6, "saw", 0.4, glide_to=C4 * 0.9))


def nfl_interception():
    return join(tone(C6, 0.5, "sine", 0.45, glide_to=C4), noise(0.2, 0.2, release=0.15), tone(G4, 0.3, "square", 0.3))


def nfl_fumble_recovery():
    return join(noise(0.12, 0.35, release=0.1), silence(0.05), tone(E4, 0.15, "square", 0.35), tone(G4, 0.15, "square", 0.35), tone(C5, 0.5, "square", 0.35))


def nfl_win():
    return _fanfare([G4, C5, E5, G5, E5, G5, C6, E5, G5, C6], 0.17, 1.2)


# {sport: {event: recipe}}; the events are each sport's, as in Sport#events.
RECIPES = {
    "nhl": {"goal": nhl_goal, "win": nhl_win, "power_play": nhl_power_play, "penalty_kill": nhl_penalty_kill},
    "nfl": {
        "touchdown": nfl_touchdown, "field_goal": nfl_field_goal, "two_point": nfl_two_point, "safety": nfl_safety,
        "interception": nfl_interception, "fumble_recovery": nfl_fumble_recovery, "win": nfl_win,
    },
}
