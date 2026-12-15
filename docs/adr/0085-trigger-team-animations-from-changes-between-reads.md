# 0085. Trigger team animations from changes between reads, and hold the board while one plays

- **Status:** Proposed
- **Date:** 2026-12-14
- **Issue:** #85

## Context

Animations play on a board index ([0084](0084-read-gif-animations-in-pure-ruby.md)). The feed gives
states, not events, the rotation moves games between boards, and the goal ticker uses the rows an
animation covers.

## Decision

- **Events come from comparing each delayed read with the one before** (`GameEvents`), so replays,
  live games and `--delay` share one path. A game's first read is history.
- A **goal** is a team's goal count going up with a period and clock not seen before, so a corrected
  scorer or a goal that flickers out of the feed doesn't replay.
- A **power play** is more skaters on one side, not counting a pulled goalie's extra attacker. It is
  **killed** when the short side gets a skater back and the other team's score hasn't risen.
- A game's events **play one after another**, in the order: goal, penalty kill, power play, win.
- An event for a game **not on a board is dropped**.
- A game with an animation playing or waiting **keeps its board**, past the rotation or a final
  game's dwell. A board can be left blank for a moment so it doesn't move.
- A **new goal waits to enter the ticker** until no board in its row is animating.

## Alternatives

- **Replace the playing animation with the newest:** an overtime goal would be cut off by the win.
- **Hold an offboard game's event until it rotates on:** it would play long after the moment.
- **Let the rotation carry on, and move or cancel the animation:** with more games than boards, many
  would be cut off, and a win usually is, since the picker prefers live games.
- **Run the ticker underneath as before:** on a one-board row the goal's text would pass unseen.
- **The ticker's goal list for penalty kills:** it is read apart from the score, so it can lag; the
  score comes from the same read as the skaters.

## Consequences

The rotation and the favorite's quick drop after a loss can run a few seconds late. A goal in a row
with an animation reaches the ticker late. A penalty that starts and is scored on between two reads
gives a goal only, and one already scored on before a restart can still show a kill after it. A skater
count that drops out of the feed for one read would show a false kill. A shootout recording takes its
final score from the play-by-play's teams, so the replay has a winner.
