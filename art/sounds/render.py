"""Writes every event's WAV under assets/sounds/<sport>/<event>.wav, the same bytes each run.

    python3 art/sounds/render.py [OUT_DIR]
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from recipes import RECIPES  # noqa: E402
from synth import normalize, write_wav  # noqa: E402

DEFAULT_OUT = os.path.join(HERE, "..", "..", "assets", "sounds")


def render(out_dir):
    """Writes the files and returns their paths."""
    paths = []
    for sport, events in RECIPES.items():
        os.makedirs(os.path.join(out_dir, sport), exist_ok=True)
        for event, recipe in events.items():
            path = os.path.join(out_dir, sport, event + ".wav")
            write_wav(path, normalize(recipe()))
            paths.append(path)
    return paths


if __name__ == "__main__":
    for p in render(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT):
        print(p)
