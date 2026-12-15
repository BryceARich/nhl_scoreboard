# 0084. Read the GIF animations with a small pure-Ruby reader

- **Status:** Proposed
- **Date:** 2026-12-14
- **Issue:** #84

## Context

The team animations are committed as 64×32 GIFs ([0082](0082-draw-animations-with-a-python-art-tool.md)).
The app has to read their frames and delays on the Pi, where it must install without trouble.

## Decision

We will read the GIFs directly with our own reader in Ruby (`GifImage` and `LzwDecoder`), with no
new gem. It decodes a whole file when the file is first asked for, and keeps the frames.

## Alternatives considered

- **Convert to another format ahead of time** (such as PPM frames with a list of delays). Playing
  would need less code, but the repo would hold each animation twice, every art change would need
  the conversion run, and nothing would catch a stale copy.
- **A gem with a native library** (ImageMagick or libvips bindings). Adds system packages to the Pi
  setup for two small jobs.
- **A pure-Ruby GIF gem.** A dependency to pin and check, for a format that hasn't changed since
  1989.

## Consequences

The Pi needs nothing new, and the file that is approved is the file that plays. We own the decoder
and its specs. Decoding takes a moment in pure Ruby and pauses the render loop the first time a file
is played; if that shows on the panels, load the files when the app starts.
