# 0070: Play the goal sound with aplay when the goal starts on the ticker

- **Status:** Proposed
- **Date:** 2026-12-11
- **Issue:** #70 (C1-30)

## Context

The boards can make a noise on a goal. The Pi's panels use the GPIO and PWM hardware that onboard
audio and I2S boards need, and Bluetooth shares a Pi 3's Wi-Fi radio. The render loop must never
wait on audio, and a speaker that is unplugged mid-game must not stop the boards.

## Decision

- Sound goes through a USB card only, chosen by its ALSA name (`plughw:CARD=name`), which doesn't
  change between boots as an index does. Without a name, the ALSA default.
- `GoalSound` spawns `aplay -q` and returns at once. A thread waits on each process and logs a
  failed exit, so a card that vanishes after the start is reported too.
- `GameDisplay` calls it, for items that answer `sound?` (hockey goals), the first frame a queued goal's start step is reached. The main loop hands
  the display delayed states (ADR 0030), so the sound follows `--delay` and the board. A goal queued
  behind another sounds when it starts scrolling, once per goal.
- A failure is logged once, until a play works again. The next goal tries again.
- Sound files stay outside the repo, like fonts; no NHL or team horns are committed.

## Alternatives

- **Play when the feed reports the goal:** ahead of the board when `--delay` is set.
- **A Ruby audio library:** a native extension on the Pi for something `aplay` does.
- **Play in the render loop:** a slow or stuck device would stall the ticker.
- **Check the card at startup and refuse to run:** a missing speaker would stop the scoreboard.

## Consequences

- Goals close together can overlap, as each `aplay` runs on its own.
- Hearing it on the Pi's speaker is the maintainer's check.
