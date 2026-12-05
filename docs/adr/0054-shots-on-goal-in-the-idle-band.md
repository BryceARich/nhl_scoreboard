# 0054: Show shots on goal under each board while its row's ticker band is idle

- **Status:** Proposed
- **Date:** 2026-12-04
- **Issue:** #54 (C1-22)

## Context

The 8-row band under the boards is empty most of the time. It belongs to a row of boards, not to
one board: a goal's text scrolls across the whole row ([ADR 0007](0007-board-grid-and-row-tickers.md)).
Shots on goal are per game.

## Decision

- While a row's goal queue is empty, each board's 64 columns of the band show its game's shots:
  the away count centred under the away logo, `SOG` in the middle, the home count under the home logo.
- A goal takes the whole row's band until the row's queue is empty again.
- The band is empty before the game starts, in a shootout, and when either count is unknown. A
  finished game keeps showing its shots.
- Counts live on `GameState::Team#shots`. Live games take them from `sports_ingest`; `PlayByPlay`
  counts `shot-on-goal` and `goal` plays outside the shootout.
- Replays get room between goals from the existing `--step`; the ticker's speed is unchanged.

## Alternatives

- **`SOG 12  18` or `12 SHOTS 18`:** one run of text doesn't line each number up with its logo.
- **Keep shots under the boards the ticker text hasn't reached:** the text crosses every board, so
  shots would blink in and out around it.
- **A new replay option to slow or pause the ticker:** `--step` already makes the gaps as long as
  wanted, and the live ticker needs no change.

## Consequences

- In a wide row with several busy games, one goal hides every board's shots while it crosses.
