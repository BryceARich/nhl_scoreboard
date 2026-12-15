"""Write every team's GIFs.

    python3 art/animations/render.py                    # 64x32 files into assets/animations/<team>/
    python3 art/animations/render.py --preview DIR      # also enlarged LED-style previews into DIR

Needs Pillow. Only the machine that draws the art needs it, not the Pi.
"""

import argparse
import importlib
import pkgutil
from functools import partial
from pathlib import Path

from PIL import Image, ImageDraw

import events
import kit
import tables
import teams
from teams.base import Team
from teams.default import DefaultTeam

SHEET_SCALE = 4
LABEL = 90  # width of the sheet's team names


def custom_teams():
    """The teams with their own art: every Team subclass with a name, in any file under teams/."""
    found = {}
    for module in pkgutil.iter_modules(teams.__path__):
        for value in vars(importlib.import_module(f"teams.{module.name}")).values():
            if isinstance(value, type) and issubclass(value, Team) and value.name:
                if found.setdefault(value.name, value) is not value:
                    raise ValueError(f"two files supply art for {value.name}")
    return found


def all_teams():
    """A maker for every current team, by logo name: its own art, or else the default."""
    colours = tables.teams()
    custom = custom_teams()
    if custom.keys() - colours.keys():
        raise ValueError(f"art for a team TeamLogos doesn't know: {sorted(custom.keys() - colours.keys())}")
    return {name: custom.get(name) or partial(DefaultTeam, name, rgb) for name, rgb in sorted(colours.items())}


def sheet(cards, path):
    """One PNG of every team's finished cards, in two columns of teams, to look over in one go.

    The pixels are solid squares, not round LEDs: dots wash the colours out when shown small.
    """
    width, height, gap = kit.W * SHEET_SCALE, kit.H * SHEET_SCALE, 8
    rows = (len(cards) + 1) // 2
    column_width = LABEL + len(events.EVENTS) * (width + gap) + gap
    img = Image.new("RGB", (2 * column_width, rows * (height + gap)), (40, 40, 40))
    d = ImageDraw.Draw(img)
    for n, (name, frames) in enumerate(cards.items()):
        left, y = n // rows * column_width, n % rows * (height + gap)
        d.text((left + 4, y + height // 2 - 6), name, fill=(230, 230, 230))
        for i, frame in enumerate(frames):
            img.paste(frame.resize((width, height), Image.NEAREST), (left + LABEL + i * (width + gap), y))
    img.save(path)


def main():
    """Render each team's events, as named by TeamLogos so the scoreboard can find them."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[2] / "assets" / "animations")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--sheet", type=Path, help="a PNG of every team's cards, outside the repo")
    args = parser.parse_args()

    cards = {}
    for team_name, make_team in all_teams().items():
        folder = args.out / team_name
        folder.mkdir(parents=True, exist_ok=True)
        for name, event in events.EVENTS.items():
            frames = events.build(make_team(), event)
            exact = make_team().exact_colours
            kit.save(frames, folder / f"{name}.gif", exact=exact)
            cards.setdefault(team_name, []).append(frames[-1])
            if args.preview:
                args.preview.mkdir(parents=True, exist_ok=True)
                preview = args.preview / f"{team_name}_{name}_preview.gif"
                kit.save([kit.led(f) for f in frames], preview)
            print(f"{team_name}/{name}: {len(frames)} frames, {len(frames) * kit.FRAME_MS / 1000:.1f} s")
    if args.sheet:
        sheet(cards, args.sheet)


if __name__ == "__main__":
    main()
