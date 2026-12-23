"""The app's team tables, read from the Ruby source so a team or color is written down once."""

import re
from pathlib import Path

SPORTS = Path(__file__).resolve().parents[2] / "lib" / "scoreboard"
LIB, FOOTBALL = SPORTS / "nhl", SPORTS / "nfl"


def _table(file, constant, value, lib=LIB):
    """The `"TRI" => value` pairs of one frozen Ruby hash, as tri-code to matched text."""
    source = (lib / file).read_text()
    block = re.search(rf"^\s*{constant} = \{{(.*?)\}}\.freeze", source, re.S | re.M)
    if not block:
        raise ValueError(f"no {constant} table in {file}")
    found = re.findall(rf'"([A-Z]{{2,3}})" => {value}', block[1])
    # A value with several groups comes back flat after its code.
    return {row[0]: row[1] if len(row) == 2 else row[1:] for row in found}


def teams():
    """Every current team as {logo name: (r, g, b)}, from TeamLogos and TeamColors."""
    logos = _table("team_logos.rb", "FILES", r'"([a-z]+)"')
    colors = _table("team_colors.rb", "RGB", r"\[([\d, ]+)\]")
    if not logos or logos.keys() != colors.keys():
        raise ValueError(f"TeamLogos and TeamColors disagree: {sorted(logos.keys() ^ colors.keys())}")
    return {logos[code]: tuple(int(v) for v in colors[code].split(",")) for code in logos}


def football_teams():
    """Every current NFL team as {logo name: (main, accent)}, from NFL::TeamLogos and NFL::TeamColors."""
    logos = _table("team_logos.rb", "FILES", r'"(nfl/[a-z0-9]+)"', FOOTBALL)
    colors = _table("team_colors.rb", "PAIRS", r"\[\[([\d, ]+)\], \[([\d, ]+)\]\]", FOOTBALL)
    if not logos or logos.keys() != colors.keys():
        raise ValueError(f"NFL TeamLogos and TeamColors disagree: {sorted(logos.keys() ^ colors.keys())}")
    return {logos[code]: tuple(tuple(int(v) for v in rgb.split(",")) for rgb in colors[code]) for code in logos}
