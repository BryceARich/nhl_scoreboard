# 0082. Draw team animations with a Python tool and commit the GIFs

- **Status:** Proposed
- **Date:** 2026-12-14
- **Issue:** #82

## Context

Every team gets 64×32 animations. The repo is Ruby, and whatever runs on the Pi must install there
without trouble. Drawing shapes and writing GIFs needs a drawing library.

## Decision

We will draw them with a small Python and Pillow tool in `art/animations/`, and commit the GIFs it
writes to `assets/animations/`. The app never runs the tool.

## Alternatives considered

- **Ruby.** Would need our own shape drawing and GIF encoder, or a gem with a native extension.
- **Draw at run time in the app.** More code on the Pi, and the art couldn't be approved as a file.
- **Hand-made GIFs only.** No shared lettering or cards, so each team repeats the work.

## Consequences

The Pi needs nothing new. Changing art needs Python and Pillow, pinned by version and file hash in
`art/animations/requirements.txt`. CI checks the committed files but
doesn't run the tool, so a changed script with stale GIFs isn't caught.
