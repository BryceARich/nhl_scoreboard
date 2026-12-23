# 0160. Resize most NFL logos and draw the weak ones by hand

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #160

## Context

The NFL boards need a 20×20 logo for each of the 32 teams. The maintainer supplied one PNG per team in the
project on 2026-12-23, kept outside the repo. A plain resize reads well for most, but the Jets wordmark becomes
unreadable, the Panthers and the Texans nearly vanish on black, and the Ravens, Patriots and Seahawks are weak.

## Decision

- `art/logos/nfl.py` box-averages the other 26 from the PNGs, with premultiplied alpha. A pixel under alpha 110
  is transparent, which keeps thin edges from turning into a dim halo.
- The six weak ones are drawn by hand, as 20×20 grids of letters in the same script, so they can be redrawn
  and reviewed without the PNGs.
- The output is committed to `assets/logos/nfl/` as P6 PPM, as [ADR 0004](0004-ppm-logos-presized.md) does for
  hockey.
- The script is Python with the art tool's pinned Pillow ([ADR 0082](0082-draw-animations-with-a-python-art-tool.md);
  [setup](../ANIMATIONS.md#drawing-them)).

## Alternatives considered

- **Brighten or outline the six automatically.** Rejected: brightness doesn't make a 20-pixel wordmark
  readable, and an automatic outline thickens shapes that are already smeared.
- **Extend `script/import_logos`.** Rejected: it reads PPM with no dependencies, and reading PNG in Ruby needs
  a decoder or an image gem.
- **Commit the source PNGs.** Rejected: the repo only needs the 20×20 files.

## Consequences

- The logos are trademarks of their teams and the NFL, committed as the hockey ones are.
- A new logo for one of the 26 needs its PNG and a rerun. A change to one of the six is an edit to its grid.
