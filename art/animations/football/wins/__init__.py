"""The teams' own win scenes: one file a team, named for its logo, such as bills.py or 49ers.py.

Each file has a `scene(team, lift)`. `team` is the team's scenes.Kit and `lift` is the frames of the
shared trophy lift and card. It returns the whole win: its own frames, then the lift from wherever
its reveal left off, so the lift doesn't start twice. A team with no file gets the lift alone.
A file whose name starts with `_` holds helpers that scenes share.
"""

import importlib
import pkgutil


def all_scenes():
    """Every team's scene maker, by nickname."""
    return {
        module.name: importlib.import_module(f"{__name__}.{module.name}").scene
        for module in pkgutil.iter_modules(__path__)
        if not module.name.startswith("_")
    }
