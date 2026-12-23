# 0163. One set of football scenes in each team's two colors, from the app's own color table

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #163

## Context

All 32 NFL teams need seven animations each. `sports_ingest` has every team's real colors, but the
pinned commit predates them, several primaries are black or near black on the panels, and the art tool
is Python, which can't ask a Ruby gem. Football has no `Sport` yet, so nothing could look up its files.

## Decision

- **One scene per event, drawn in two colors.** No team gets its own art yet. Each event has its own
  action, card and reveal, so they read apart without the words.
- **The app keeps two panel colors per team** in `NFL::TeamColors`, picked by hand, as hockey's
  one color is (ADR 0083). Black primaries give way to the other color, as the maintainer asked for the
  field bar, and dark ones are brightened. The art tool reads the table from the Ruby source.
- **`NFL::ANIMATIONS` answers only what the player asks**: teams, folder names and events. It becomes a
  `Sport` when football has a board.

## Alternatives considered

- **Lift the real colors by formula.** Nothing to keep in step, but the result is muddy for browns and
  navies, and black needs a hand-picked stand-in anyway.
- **Card-only animations, like hockey's default wipe.** Far less to draw, but seven events would differ
  only in their words.
- **A full football `Sport` with a placeholder board.** #161 would have to replace it.

## Consequences

The 224 GIFs add about 4 MB to the repo. A change to a scene redraws all 32 teams. Teams with close
colors look alike.
