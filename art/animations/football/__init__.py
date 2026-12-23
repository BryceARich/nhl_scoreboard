"""Football's animations: one set of scenes, drawn in each team's two colors."""

import kit
from football import scenes

EVENTS = {
    "touchdown": scenes.touchdown,
    "field_goal": scenes.field_goal,
    "two_point": scenes.two_point,
    "safety": scenes.safety,
    "interception": scenes.interception,
    "fumble_recovery": scenes.fumble_recovery,
    "win": scenes.win,
}


def build(colors, event):
    """The finished frames for one team's (main, accent) colors and one event."""
    return [kit.cap(frame) for frame in EVENTS[event](scenes.Kit(*colors))]
