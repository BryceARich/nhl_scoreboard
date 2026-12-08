# 0063: Show a game's situation in its part of the idle band

- **Status:** Proposed
- **Date:** 2026-12-04
- **Issue:** #63 (C1-27)

## Context

The idle band rotates through team stats ([ADR 0060](0060-rotate-team-stats-in-the-idle-band.md)).
While a game isn't at five-on-five, that matters more. `sports_ingest` has it on the score, and each
play-by-play play has a `situationCode`.

## Decision

- A goal takes the whole row's band. Next, a game's situation takes its own board's part. Otherwise
  the stats rotate. A board showing a situation pauses its game's rotation, as a goal does.
- `GameState` stores the skaters and goalies per side (`situation`, nil or absent at five-on-five),
  not the text to draw. `SituationLine` decides what shows.
- Nothing shows outside regulation and overtime play, or when a side has no skaters (a penalty shot).
- Three-on-three with both goalies in shows nothing in any overtime: it's normal play in the regular
  season. The state doesn't say whether a game is a playoff game.
- The strength reads `away-home`, each number on the same side as its team's logo and score.
- `PP` goes under the side with more skaters while both goalies are in. With a net empty, `EN` goes
  under that side instead.
- No penalty time: it would only move when a read arrives.

## Alternatives

- **Larger side first, or the empty net's side first, as the issue proposed:** a home power play
  read `5v4` with `PP` under the home logo, so the 5 sat on the short-handed team's side. The
  maintainer rejected it on seeing the renders.
- **Store the `situationCode`:** compact, but a hand-written state would be cryptic, and the live
  and replay sources would both be read through its digits.
- **Store the labels and strength:** changing the display would make old recordings stale.
- **Use the NHL's `PP` and `EN` descriptions:** the play-by-play has none.
- **Alternate the situation with the stats:** a short power play could be missed.
- **Show 3v3 in playoff overtime:** needs the game type in the state, for a case that takes two
  penalties on each side.

## Consequences

- Replays change the situation only when a play happens, so a penalty that ends between plays stays
  up until the next one.
- A live situation lasts until the next read of the scores.
