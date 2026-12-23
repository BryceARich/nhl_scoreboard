"""Scales the NFL logos to 20×20 into assets/logos/nfl/ (C1-77, ADR 0160).

Each is the team's own PNG, named by its code (ARI.png, ...) and kept outside the repo, with its empty margin
cropped off and scaled down. Nothing is redrawn or recolored. The teams in BACKGROUNDS get a color behind the
logo, where it would otherwise be transparent. It needs the art tool's environment, set up as in
docs/ANIMATIONS.md ("Drawing them").

    art/animations/.venv/bin/python art/logos/nfl.py SOURCE_DIR
"""

import argparse
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SIZE = 20
TRANSPARENT = (255, 0, 255)
# Alpha, out of 255: below CUT a pixel is transparent, so thin edges don't turn into a dim halo.
CUT = 110
# Alpha at which a kept pixel is drawn at full strength; between CUT and this it is dimmed to smooth the edge.
SOLID = 220
# Teams whose logo is hard to see on black, and the color that fills the cells behind it.
BACKGROUNDS = {"CAR": (0, 133, 202)}  # Panthers blue

def codes():
    """The 32 teams' codes and logo names, from the Ruby table so there is one list."""
    ruby = (ROOT / "lib/scoreboard/nfl/team_logos.rb").read_text()
    return dict(re.findall(r'"([A-Z]{2,3})" => "(nfl/[a-z0-9]+)"', ruby))


def resized(path, background=None):
    """A team's PNG, cropped to its art, scaled to fit SIZE by SIZE and centered.

    Around it is transparent, or with a background color, every cell is filled and the edges blend into it.
    """
    source = Image.open(path).convert("RGBA")
    source = source.crop(source.getchannel("A").getbbox())
    scale = SIZE / max(source.size)
    width, height = (max(1, round(side * scale)) for side in source.size)
    # Premultiplied, so transparent pixels don't bleed their hidden color into the edges.
    small = source.convert("RGBa").resize((width, height), Image.Resampling.BOX).convert("RGBA")
    left, top = (SIZE - width) // 2, (SIZE - height) // 2
    if background:
        canvas = Image.new("RGBA", (SIZE, SIZE), (*background, 255))
        canvas.alpha_composite(small, (left, top))
        return canvas.convert("RGB")
    image = Image.new("RGB", (SIZE, SIZE), TRANSPARENT)
    for y in range(height):
        for x in range(width):
            *color, alpha = small.getpixel((x, y))
            if alpha >= CUT:
                strength = min(1, alpha / SOLID)
                image.putpixel((left + x, top + y),
                               tuple(round(channel * strength) for channel in color))
    return image


def main():
    """Writes the logos to assets/logos/nfl/. Checks that every PNG it needs is there before writing any."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="folder with one PNG per team")
    args = parser.parse_args()
    teams = codes()
    missing = [code for code in teams if not (args.source / f"{code}.png").is_file()]
    if missing:
        parser.error(f"no PNG for {', '.join(missing)} in {args.source}")
    out = ROOT / "assets/logos"
    (out / "nfl").mkdir(parents=True, exist_ok=True)
    for code, name in teams.items():
        resized(args.source / f"{code}.png", BACKGROUNDS.get(code)).save(out / f"{name}.ppm")
    print(f"wrote {len(teams)} logos to {out / 'nfl'}")


if __name__ == "__main__":
    main()
