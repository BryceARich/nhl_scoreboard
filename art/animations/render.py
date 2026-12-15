"""Write every team's GIFs.

    python3 art/animations/render.py                    # 64x32 files into assets/animations/<team>/
    python3 art/animations/render.py --preview DIR      # also enlarged LED-style previews into DIR

Needs Pillow. Only the machine that draws the art needs it, not the Pi.
"""

import argparse
from pathlib import Path

import events
import kit
from teams.avalanche import Avalanche

TEAMS = [Avalanche]


def main():
    """Render each team's events, as named by TeamLogos so the scoreboard can find them."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "assets" / "animations")
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()

    for team_class in TEAMS:
        folder = args.out / team_class.name
        folder.mkdir(parents=True, exist_ok=True)
        for name, event in events.EVENTS.items():
            frames = events.build(team_class(), event)
            kit.save(frames, folder / f"{name}.gif")
            if args.preview:
                args.preview.mkdir(parents=True, exist_ok=True)
                kit.save([kit.led(f) for f in frames], args.preview / f"{team_class.name}_{name}_preview.gif")
            print(f"{team_class.name}/{name}: {len(frames)} frames, {len(frames) * kit.FRAME_MS / 1000:.1f} s")


if __name__ == "__main__":
    main()
