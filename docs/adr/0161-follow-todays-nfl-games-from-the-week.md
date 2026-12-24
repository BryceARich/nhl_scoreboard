# 0161. Follow today's games out of the NFL's week

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #161

## Context

The NHL feed reads one day. `sports_ingest` gives the NFL's whole week, so a board showing everything
it returns would open on Wednesday with Sunday's games, and on Monday with finals from the day before.

## Decision

The NFL feed keeps the games that start today, on the machine's clock, and any game still being played,
so one that runs past midnight stays up. This is the NHL's rule
([0029](0029-follow-todays-games.md)).

## Alternatives considered

- **Show the whole week.** The boards would have something on every day, but a favorite's game days
  away would hold the first board, and old finals would come back after each restart.

## Consequences

- With no game today the boards are blank, as for hockey.
- A final leaves at midnight, a favorite's kept win included.
- The machine's time zone decides the day. A Pi set to another zone splits a Sunday's games.
