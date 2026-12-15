# 0083. Draw default animations from the Ruby team tables, and find custom art by file

- **Status:** Proposed
- **Date:** 2026-12-14
- **Issue:** #83

## Context

Every team needs the four animations before it has its own art. The team list and colors are in
Ruby (`TeamLogos`, `TeamColors`), and the art tool is Python (ADR 0082). `TeamColors` has one color
per team, and some are too dark or too pale for lettering as they are.

## Decision

We will have the art tool read the two Ruby tables from their source, and work out the other card
colors from the team's one color. It will use any `Team` subclass with a name under `teams/`, and
the default for every other team. The default's GIFs are saved with their exact colors.

## Alternatives considered

- **A second color table in Python.** Two real colors per team would look closer to the jerseys,
  but the tables could drift apart, and a team's own file can pick its colors.
- **Run Ruby from the tool to dump the tables.** Sturdier than matching text, but the machine that
  draws would need the right Ruby set up too.
- **A list of custom teams in `render.py`.** Every team's ticket would edit the same line.

## Consequences

A color is written once. Reformatting either table can break the tool, which then stops with an
error. A changed color needs the GIFs drawn again, and CI doesn't notice if they weren't. Default
teams look alike apart from color, including teams that share a color.
