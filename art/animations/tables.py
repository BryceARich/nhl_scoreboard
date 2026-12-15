"""The app's team tables, read from the Ruby source so a team or colour is written down once."""

import re
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "lib" / "nhl_scoreboard"


def _table(file, constant, value):
    """The `"TRI" => value` pairs of one frozen Ruby hash, as tri-code to matched text."""
    source = (LIB / file).read_text()
    block = re.search(rf"^\s*{constant} = \{{(.*?)\}}\.freeze", source, re.S | re.M)
    if not block:
        raise ValueError(f"no {constant} table in {file}")
    return dict(re.findall(rf'"([A-Z]{{3}})" => {value}', block[1]))


def teams():
    """Every current team as {logo name: (r, g, b)}, from TeamLogos and TeamColors."""
    logos = _table("team_logos.rb", "FILES", r'"([a-z]+)"')
    colours = _table("team_colors.rb", "RGB", r"\[([\d, ]+)\]")
    if not logos or logos.keys() != colours.keys():
        raise ValueError(f"TeamLogos and TeamColors disagree: {sorted(logos.keys() ^ colours.keys())}")
    return {logos[code]: tuple(int(v) for v in colours[code].split(",")) for code in logos}
