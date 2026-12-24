# 0186. Join a team's win scene to the trophy lift when drawing

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #186

## Context

Each NFL team gets its own short scene ahead of the shared trophy lift on a win. A team's `win.gif` is
what `bin/play_animation` plays today and what live games will play.

## Decision

The art tool joins the two: one file a team in `art/animations/football/wins/`, and `win.gif` is that
scene's frames followed by the shared ones. The scene is handed the shared frames and returns the whole
win, because the approved drafts reveal the lift while it is already moving and carry on from there.

## Alternatives considered

- **A second GIF, played before `win.gif`.** The app would have to know which teams have one and play
  two files for one event.
- **Always append the whole lift after the scene.** The lift a reveal had already shown would start over.
- **Each team draws its whole `win.gif`.** The trophy lift and card would be copied 32 times.

## Consequences

Playback doesn't change. A team with a scene has a longer `win.gif`, which holds its own copy of the lift.
