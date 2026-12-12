# 0066. Size the canvas in Ruby from the pixel mapper, and check it against the library's

- **Status:** Proposed
- **Date:** 2026-12-08
- **Issue:** #66

## Context

A wall of panels is one or more chains that librgbmatrix rearranges with `--led-pixel-mapper`. The
boards are laid out from the canvas size, which the scripts need before the matrix opens: to reject a
grid that doesn't fit, and so `script/pi/provision` can check the settings. The library only reports
that size (`led_canvas_get_size`) after opening the GPIO as root on a Pi. It also doesn't fail on a
bad mapper string: it prints a warning and carries on unmapped.

## Decision

We will work out the mapped size and validate the mapper string in Ruby (`PixelMapper`), following
`lib/pixel-mapper.cc` at the pinned commit, for each of the library's six mappers. After the matrix
opens, `Matrix.open` compares that size with the library's and stops if they differ. The flags keep
the library's names (`--led-*`).

## Alternatives considered

- **Only ask the library after opening.** No rules to keep in step, but a bad mapper shows up as a
  scrambled wall, nothing can be checked on the Mac or at provision time, and specs couldn't cover it.
- **Take the wall's width and height as flags.** Simple, but a second copy of what the mapper already
  says, free to disagree with it.
- **Remap pixels in Ruby with our own canvas wrapper.** Works for any wiring, but costs a lookup per
  pixel on the Pi and repeats what the library does in C.
- **Support only `U-mapper`.** It folds a chain once, so one chain of 16 gives 512×64. A single
  chain needs `Remap` to make 4×4.

## Consequences

- A typo fails with a message, on the Mac or the Pi, before anything is drawn or installed.
- Moving the librgbmatrix pin means rechecking `PixelMapper`; the check on open catches a size change,
  not a change in where panels land.
- `PixelMapper` is stricter than the library: a `Remap` panel must sit wholly inside the wall without
  overlapping another, and stray parameters are errors.
- Multiplexing mappers and a custom mapper registered in C aren't modelled; neither is exposed.
