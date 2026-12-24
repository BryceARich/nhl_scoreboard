# 0164. Read an NFL game's plays only when something may have happened

- Status: Proposed

## Context

The NFL scores don't say how points were scored or that the ball changed hands (#164). The plays do,
but each read is about half a megabyte, a play can show after the score does, and the live feed
hasn't been seen yet.

## Decision

- Plays are read when the score or possession changes, a new set of downs starts (a muffed punt can
  leave possession where it was), the game ends, or a minute passes. Each change is read on three
  polls, and reads go on while the plays are behind the score, up to 30.
- Plays already made when a game is first seen under way are dropped, so a restart replays nothing.
- Plays are read on a thread for each game, and a poll waits at most a second for them all, so a
  stuck read never holds up a score.
- A final game's win waits for the plays to reach the final score. Until then the game keeps its
  board, and its time on it starts once they do, or after 30 seconds.
- The events are part of the game's state, so `--delay`, the ticker and the animations follow the
  same read as the score. An event's id is its play's ID and kind.

## Alternatives

- **Read plays on every poll.** Simplest and soonest, but about 3 MB a minute for each live game.
- **Read only on score or possession changes.** Would miss a muffed punt, or anything the
  unverified situation fields don't show.

## Consequences

An event can show a poll or two after the score. What happens between a restart and the first good
read of the plays is never shown, and neither is a mark a play from before then gains later, such as
a turnover ruled on review. A player named only after an event first showed stays unnamed.
