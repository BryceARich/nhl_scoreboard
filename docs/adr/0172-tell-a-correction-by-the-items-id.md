# 0172. Tell a corrected item by its id

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #172

## Context

The ticker queued each item it had not seen, comparing whole items, so a goal the NHL corrected looked
like a new goal. To say it is a correction, the ticker needs to know which earlier item it replaces.

## Decision

- **Every item answers `id`,** which stays the same when its details change and belongs to no other item,
  in that game or a later one. `GameDisplay` keeps the last version seen of each id. A new id is news; the
  same id with other details scrolls again as a `Ticker::Correction`, which starts with `CORRECTION:`.
- **Hockey's id is the game's ID and the goal play's `eventId`.** The `eventId` alone repeats from game
  to game, and the display remembers games for as long as it runs. A goal with neither, from an older
  recording, is known by its team, period and clock.

## Alternatives considered

- **Match on team, period and clock only,** as the animation rules do. A corrected time would read as a new
  goal, which is the problem itself.
- **Have each sport say what was corrected.** Every sport would repeat the same bookkeeping.

## Consequences

- The animation rules are unchanged and keep their own ids.
- If a feed gave a corrected goal a new `eventId`, it would scroll unmarked, as it does today.
- A feed that flips between two versions of a goal scrolls a correction at each flip. Before, the older
  version never scrolled twice.
