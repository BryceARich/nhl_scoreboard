"""The teams' own win scenes: one file a team, named for its logo, such as bills.py or 49ers.py.

Each file has a `scene(team)` that takes the team's scenes.Kit and returns about 3 to 4 seconds of
frames. They play before the shared trophy lift. A team with no file gets the trophy lift alone.
"""

import importlib
import pkgutil


def all_scenes():
    """Every team's scene maker, by nickname."""
    return {
        module.name: importlib.import_module(f"{__name__}.{module.name}").scene
        for module in pkgutil.iter_modules(__path__)
    }
