"""Football's animations: one set of scenes in each team's two colors, and teams' own win scenes."""

import kit
from football import scenes, wins

EVENTS = {
    "touchdown": scenes.touchdown,
    "field_goal": scenes.field_goal,
    "two_point": scenes.two_point,
    "safety": scenes.safety,
    "interception": scenes.interception,
    "fumble_recovery": scenes.fumble_recovery,
    "win": scenes.win,
}


WIN_SCENES = wins.all_scenes()


def build(name, colors, event):
    """The finished frames for one team (nickname and (main, accent) colors) and one event."""
    team = scenes.Kit(*colors)
    frames = [kit.cap(frame) for frame in EVENTS[event](team)]
    if event == "win" and name in WIN_SCENES:
        frames = [kit.cap(frame) for frame in WIN_SCENES[name](team, frames)]
    return frames
