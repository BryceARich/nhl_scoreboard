# 0159. Each sport supplies its own parts, and the shared classes ask for them

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #159

## Context

Football needs the loop, grid, rotation, delay, ticker, animation player, preview and replay clock as
they are, but its own board, text and events. Those classes named goals, power plays and the NHL, and
the loop had one source of games, so a second one could only be read with the first and fail with it.

## Decision

- **A `Sport` is built from parts** ([0158](0158-a-team-code-belongs-to-a-sport.md) gave it the teams):
  its game state, board layout, bottom line, ticker text, event rules, event names and play-by-play
  conversion. Every game answers `sport`, and the shared classes ask that object.
- **Hockey's parts are in `NHL`** (`lib/scoreboard/nhl/`). The classes one level up don't mention
  hockey, and a spec checks that.
- **A state is the sport's own class.** The shared classes read only its sport, teams, scores, `live?`,
  `final?` and `ticker_items`.
- **A `Feed` is one sport's games and how often to read them.** The loop gives each feed its own
  `FeedReader`, with its own thread, poll time, backoff and delay buffer, and shows all their games
  together. The log line ends with the feed's name.
- **Shared event rules stay in `GameEvents`:** the first read is history, each event plays once, nothing
  plays for the favorite's opponent, and a game off the boards waits. A sport's `EventRules` say what changed,
  and give an id to anything that can only happen once.

## Alternatives considered

- **A `case` on the sport in each shared class.** Quick for two sports, but every football ticket would
  edit the classes hockey runs on.
- **One subclass of the display and the loop per sport.** Two sports couldn't then share a grid and a ticker,
  which C1-83 needs.
- **One feed that reads both sports.** No change to the loop, but a slow or failing read of one would
  hold up the other.

## Consequences

- A new sport is a folder, a `Sport` and a `Feed`. No shared class should need to change to show it.
- Two feeds can read at the same moment. [0062](0062-read-the-nhl-on-a-separate-thread.md) still holds inside one
  feed, but anything two feeds share, such as the `sports_ingest` cache, has to be safe from two threads.
- A failed or hung read touches only its own feed. A hung read whose thread can't be stopped still ends
  the process, both sports included, because only a restart frees it.
