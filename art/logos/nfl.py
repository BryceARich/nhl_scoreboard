"""Draws the NFL logos at 20×20 into assets/logos/nfl/ (C1-77, ADR 0160).

Most are resized from one PNG per team, named by its code (ARI.png, ...), kept outside the repo. The teams in
PIXELS don't survive that and are drawn here by hand.

    art/animations/.venv/bin/python art/logos/nfl.py SOURCE_DIR
    art/animations/.venv/bin/python art/logos/nfl.py --drawn-only   # just the hand-drawn ones, no source needed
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

COLORS = {
    "w": (255, 255, 255),
    "s": (165, 172, 180),  # silver
    "G": (25, 170, 95),    # Jets green
    "b": (0, 140, 230),    # Panthers blue
    "p": (95, 55, 190),    # Ravens purple
    "g": (205, 165, 40),   # Ravens gold
    "r": (225, 20, 45),    # red
    "n": (25, 70, 165),    # navy, lifted so it shows on black
    "l": (105, 210, 40),   # Seahawks green
}

PIXELS = {
    # The wordmark in upright letters, two LEDs wide where it can be, under the jet.
    "NYJ": """
        ....................
        ....................
        ....................
        ....................
        .......ww...........
        ........www.........
        .....wwwwwwwwwwwww..
        ....................
        wwww.wwww.wwww.wwww.
        ..ww.ww....ww..ww...
        ..ww.ww....ww..ww...
        ..ww.www...ww..wwww.
        ..ww.ww....ww....ww.
        w.ww.ww....ww....ww.
        wwww.wwww..ww..wwww.
        .ww..wwww..ww..wwww.
        ....................
        GGGGGGGGGGGGGGGGGGG.
        ....................
        ....................
    """,
    # The leaping head, facing right, with a white rim so it stands off the black.
    "CAR": """
        ....................
        ....................
        .........ww.........
        ........wbbwwwwww...
        .......wbbbbbbbbbww.
        ......wbbbbbbbbbbbbw
        .....wbbbbbbbbbbbbbw
        ....wbbbbbwwwbbbbbbw
        ...wbbbbbbbwwbbbbbbw
        ..wbbbbbbbbbbbbbbwww
        .wbbbbbbbbbbbwwwwww.
        .wbbbbbbbbbbw.w..w..
        wbbbwbbbbbbbw.......
        wbbw.wbbbbbbw.......
        wbw...wbbbbbbw.w..w.
        ww.....wbbbbbbwwwww.
        w.......wwbbbbbbbw..
        ..........wwbbbww...
        ............www.....
        ....................
    """,
    # A raven's head, facing right: purple, a gold crest, a red eye and a heavy pale beak.
    "BAL": """
        ....................
        ....................
        ....................
        ......gggggg........
        ....ggppppppgg......
        ..ggppppppppppgg....
        gggpppppppppppppg...
        ..ggppggggpppprrww..
        ....gppgppgpprrpwwww
        ..ggpppggggpppppsssw
        .gpppppgppgpppppwwww
        ..ggpppggggppppsssww
        ....ggpppppppp......
        .....gppppppg.......
        ......ggppg.........
        ........gg..........
        ....................
        ....................
        ....................
        ....................
    """,
    # The patriot in flight: red and white streamers, a blue hat with a star, a silver face.
    "NE": """
        ....................
        ....................
        ....................
        ....................
        ..........wwwwww....
        ......wwwwnnnnnnwwww
        rrrrrrrrrrnnnnwnnnnw
        ..rrrrrrrrnnnwwwnnnw
        wwwwwwwwwwnnwwwwwnw.
        .....rrrrrnnnwwwnnw.
        ........wwnnnwnwnw..
        ..........wwnnnnnw..
        ............wwsssw..
        .............wssw...
        ..............wssw..
        ...............ww...
        ....................
        ....................
        ....................
        ....................
    """,
    # The hawk's head, facing right: navy crown, white brow, green eye, silver jaw and a hooked beak.
    "SEA": """
        ....................
        ....................
        ....................
        ....................
        .wwwwwwwwwwwww......
        wnnnnnnnnnnnnnww....
        wnnnnnnnnwwwwnnnw...
        wnnnnnnnwnnllwnnnw..
        wwwwwwwwwwwwwwnnnnw.
        wssssssssnnnnnnnnnnw
        wsssssssswwwwwwwnnnw
        wsssssssssnnnnnwwnnw
        .wwwwwwwwwwwwww.wnnw
        .................wnw
        ..................w.
        ....................
        ....................
        ....................
        ....................
        ....................
    """,
}


def codes():
    """The 32 teams' codes and logo names, from the Ruby table so there is one list."""
    ruby = (ROOT / "lib/scoreboard/nfl/team_logos.rb").read_text()
    return dict(re.findall(r'"([A-Z]{2,3})" => "(nfl/[a-z0-9]+)"', ruby))


def drawn(code):
    rows = [row.strip() for row in PIXELS[code].strip().splitlines()]
    if len(rows) != SIZE or any(len(row) != SIZE for row in rows):
        raise SystemExit(f"{code}: hand-drawn logos are {SIZE}x{SIZE}")
    image = Image.new("RGB", (SIZE, SIZE), TRANSPARENT)
    image.putdata([TRANSPARENT if key == "." else COLORS[key] for row in rows for key in row])
    return image


def resized(path):
    source = Image.open(path).convert("RGBA")
    source = source.crop(source.getchannel("A").getbbox())
    scale = SIZE / max(source.size)
    width, height = (max(1, round(side * scale)) for side in source.size)
    # Premultiplied, so transparent pixels don't bleed their hidden color into the edges.
    small = source.convert("RGBa").resize((width, height), Image.Resampling.BOX).convert("RGBA")
    image = Image.new("RGB", (SIZE, SIZE), TRANSPARENT)
    for y in range(height):
        for x in range(width):
            *color, alpha = small.getpixel((x, y))
            if alpha >= CUT:
                strength = min(1, alpha / SOLID)
                image.putpixel(((SIZE - width) // 2 + x, (SIZE - height) // 2 + y),
                               tuple(round(channel * strength) for channel in color))
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", nargs="?", type=Path, help="folder with one PNG per team")
    parser.add_argument("--drawn-only", action="store_true", help="write only the hand-drawn logos")
    args = parser.parse_args()
    teams = codes()
    if not args.drawn_only:
        if args.source is None:
            parser.error("give SOURCE_DIR, or --drawn-only")
        missing = [code for code in teams if code not in PIXELS and not (args.source / f"{code}.png").is_file()]
        if missing:
            parser.error(f"no PNG for {', '.join(missing)} in {args.source}")
    out = ROOT / "assets/logos"
    (out / "nfl").mkdir(parents=True, exist_ok=True)
    written = 0
    for code, name in teams.items():
        if args.drawn_only and code not in PIXELS:
            continue
        image = drawn(code) if code in PIXELS else resized(args.source / f"{code}.png")
        image.save(out / f"{name}.ppm")
        written += 1
    print(f"wrote {written} logos to {out / 'nfl'}")


if __name__ == "__main__":
    main()
