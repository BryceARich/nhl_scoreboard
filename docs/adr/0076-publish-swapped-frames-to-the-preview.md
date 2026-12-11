# 0076. Publish the frames the display swaps in, to a preview bound to this machine by default

- **Status:** Proposed
- **Date:** 2026-12-11
- **Issue:** #76

## Context

The maintainer can't see the panels from another room. `PreviewServer` (ADR 0003) already serves a
frame to a browser, but only for the fake matrix on a Mac. On the Pi the panels' canvas can't be read
back, the CPU is shared with librgbmatrix (which flickers when starved), and the page has no
authentication.

## Decision

- **Publish the swapped frame.** `MirroredMatrix` wraps the matrix, and `MirroredCanvas` repeats each
  drawing call on a shadow `FakeCanvas`. The swap hands a copy of the shadow on. The preview shows the
  frame `GameDisplay` drew, with the delay, ticker and rotation, by construction.
- **Only while someone looks, at most `--preview-fps` a second (default 4).** `PreviewServer#watched?`
  is true for 3 s after a page or frame request. A frame starts being recorded only if a viewer is
  watching and 1/fps s have passed; other frames cost one flag check per drawing call.
- **Encoding on its own thread.** The render thread only copies pixels and signals; a low-priority
  thread encodes the newest copy to a PNG. The server runs on a third thread. None of it is waited on.
- **Same page.** The page polls `/frame.png` every 250 ms as before; the rate cap limits how often the
  picture changes, not whether the page refreshes.
- **Bind `127.0.0.1` unless `--preview-bind ADDR`.** The page has no authentication, so a LAN address or
  `0.0.0.0` is an explicit choice, for a trusted home network only, and the port is never forwarded
  through the router. The log says so when it starts.
- **Failures are logged once and never stop the boards:** a port in use (the boards run without a
  preview), a dropped client, a frame that fails to encode.
- Without `--preview`, no object is built and no socket opens.

## Alternatives considered

- **A second renderer for the preview.** It could drift from the panels, repeat the layout work, and
  show neither the delay nor the rotation unless it copied them.
- **Read the panel's pixels back.** The C library has no read back.
- **Encode every swapped frame.** About ten PNGs a second on a Pi 3 would compete with the panels.
- **Bind `0.0.0.0` by default.** It would open an unauthenticated page to the whole network on a flag
  that only says "preview".
- **A password.** More to build and to get wrong; a trusted network and the bind default are enough here.

## Consequences

- While watched, a recorded frame draws twice (about a quarter of frames at the defaults). Ruby runs one
  thread's code at a time, so encoding can still delay a draw a little. This is unmeasured on the Pi;
  watching for flicker with a viewer connected is for the maintainer.
- The shadow draws text with a `BdfFont` of the same file, so `bin/scoreboard` loads the font twice
  when `--preview` is on.
- The server handles one connection at a time, as `fake_panels` does, so a connection that never sends a
  request holds up the preview, not the boards.
