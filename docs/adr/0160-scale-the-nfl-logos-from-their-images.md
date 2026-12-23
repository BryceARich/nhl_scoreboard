# 0160. Scale the NFL logos from their own images, with no redrawing

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #160

## Context

The NFL boards need a 20×20 logo for each of the 32 teams. The maintainer supplied one PNG per team in the
project on 2026-12-23, kept outside the repo. After a plain scale some read poorly on black, among them the
Jets, Panthers, Texans, Ravens, Patriots and Seahawks. The ticket suggested touching those up.

## Decision

- Every logo is its own image with the empty margin cropped off, scaled to fit 20×20 by `art/logos/nfl.py`.
  It box-averages with premultiplied alpha, and a pixel under alpha 110 is transparent, which keeps thin
  edges from turning into a dim halo.
- Nothing is redrawn, recolored or outlined. The maintainer chose the real logos over touch-ups.
- The Panthers are the exception to a transparent background: the maintainer asked for their blue in those
  cells, since the black head didn't show on black. `BACKGROUNDS` in the script lists such teams.
- The output is committed to `assets/logos/nfl/` as P6 PPM, as [ADR 0004](0004-ppm-logos-presized.md) does for
  hockey.
- The script is Python with the art tool's pinned Pillow ([ADR 0082](0082-draw-animations-with-a-python-art-tool.md);
  [setup](../ANIMATIONS.md#drawing-them)).

## Alternatives considered

- **Draw the weak ones by hand.** Tried and rejected by the maintainer: they looked worse than the rest.
- **Store 128×128 and scale on the board.** Rejected: the panel shows the same 20×20 pixels, and the app
  would repeat the scaling on every run.
- **Extend `script/import_logos`.** Rejected: it reads PPM with no dependencies, and reading PNG in Ruby needs
  a decoder or an image gem.
- **Commit the source PNGs.** Rejected: the repo only needs the 20×20 files.

## Consequences

- The logos are trademarks of their teams and the NFL, committed as the hockey ones are.
- A new logo needs its PNG and a rerun.
- The other weak logos stay weak until the maintainer asks for something else.
