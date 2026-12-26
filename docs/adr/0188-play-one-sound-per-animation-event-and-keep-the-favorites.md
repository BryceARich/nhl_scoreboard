# 0188: Play one sound per animation event, one at a time, and keep the favorite's

- **Status:** Proposed
- **Date:** 2026-12-25
- **Issue:** #258 (C1-128); builds on [ADR 0070](0070-goal-sound-through-usb-and-aplay.md)

## Context

ADR 0070 plays one file for a goal. Every team animation event, NHL and NFL, should now be able to
sound as its animation starts, with sounds committed to the repo. Two sounds can start close
together, and the speaker plays one.

## Decision

- **Files:** `assets/sounds/<sport>/<event>.wav`, original and synthesized by `art/sounds/`
  (standard-library Python, same bytes each run). `--sounds` turns them on. `--sound-dir DIR`
  replaces files one by one, from a folder outside the repo. A missing file is silence. A team's own
  file will go beside them, under `<sport>/teams/<code>/`; nothing reads it yet.
- **When:** as the animation starts (`TeamAnimations`), so sounds follow `--delay` and the favorite
  rule that decides what animates. No animation, no sound. The one exception stays `--goal-sound FILE`,
  which replaces the NHL goal's sound and still plays from the ticker when there is no animation.
- **One at a time:** `SoundPlayer` holds the running `aplay`. A new sound ends it (`TERM`) and plays,
  unless a favorite's sound is playing and the new one isn't a favorite's: then the new one is dropped
  and its animation still plays.
- **Length:** each clip is no longer than the shortest
  animation for its event, which `art/sounds/tests` checks against the committed GIFs.
- A sound that was cut off isn't logged as a failure.

## Alternatives

- **Mix sounds together** (one `aplay` per sound, or a mixing daemon): more to run on the Pi, and
  several horns at once is mostly noise. Left as a follow-up to try.
- **Queue sounds:** a late sound would play after its board moved on.
- **Cut off always:** a favorite's horn would be lost to the opponent's win or a power play.

## Consequences

- A goal heard from the ticker with no animation (`--goal-sound`) counts as a non-favorite's, as it
  has no team at the time it plays.
- The placeholder clips are plain; each event's final sound has its own ticket.
- Hearing it on the Pi is for the maintainer.
