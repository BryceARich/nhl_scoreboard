# 0060: Rotate each row's idle band through the team stats

- **Status:** Proposed
- **Date:** 2026-12-04
- **Issue:** #60 (C1-25)

## Context

[ADR 0054](0054-shots-on-goal-in-the-idle-band.md) put shots on goal in the idle band.
`sports_ingest` now gives every team stat for a game. A goal still takes the whole row's band.

## Decision

- Each row has its own rotation position, which moves on every `--stat-seconds` (5). It's timed by
  the display's own clock, not the ticker's scroll step, so demos that draw once a second rotate too.
- After a goal, the row resumes at the next stat, with a full interval.
- Each board counts the position through its own game's stats, the ones both teams have. A missing
  stat is skipped.
- Missed shots and shot attempts are left out: `sports_ingest` doesn't give them.
- `PlayByPlay` counts every stat but power plays. A `blocked-shot` play belongs to the shooter, so the
  block goes to the other team, and teammate blocks don't count. Checked against the NHL's team stats
  for four finished games: shots, hits, faceoffs, giveaways, takeaways and penalty minutes matched.
- Live, a failed stats read is logged and keeps that game's last stats; the scores still update. A
  final game's stats are read once.

## Alternatives

- **Start over at `SOG` after a goal:** on a busy night the later stats would rarely show.
- **One stat list per row:** boards would stay in step, but a game lacking a stat would show a blank
  or repeat its neighbour.
- **Time the rotation by the scroll step:** ties it to the loop's tick rate, and demos don't pass one.
- **Count power plays from the penalties:** coincidental and overlapping penalties make it error-prone.
- **Let a failed stats read fail the whole read:** a secondary line would freeze the scores.

## Consequences

- Boards in a row usually show the same stat, but can differ when their games have different stats.
- Replays never show `PP`.
- Each live game costs one more request every 30 s (about 0.5 s from the Mac), and the loop, ticker
  included, waits while it reads.
