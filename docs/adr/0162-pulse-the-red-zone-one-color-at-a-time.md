# 0162. Pulse the red zone one color at a time

- Status: Proposed

## Context

Inside the 20 the field position bar pulses through the team's color, red and white (#162). Orange
may appear only for orange teams.

## Decision

Each color fades up and down in turn (0.8 s each, down to 30%), and two colors are never mixed.

## Alternatives

- **Crossfade from color to color.** Smoother, but gold or yellow fading into red passes through
  orange, and red into white through pink.
- **Hard switches with no fade.** Never mixes, but blinks rather than pulses.

## Consequences

The bar dips between colors. Whether the speed and depth read well on the panels is for the
maintainer to check.
