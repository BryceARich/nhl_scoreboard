# 0083. Draw default animations from the Ruby team tables, and find custom art by file

- **Status:** Proposed
- **Date:** 2026-12-14
- **Issue:** #83

## Context

Every team needs the four animations before it has its own art. The team list and colours are in
Ruby (`TeamLogos`, `TeamColors`), and the art tool is Python (ADR 0082). `TeamColors` has one colour
per team, and some are too dark or too pale for lettering as they are.

## Decision

We will have the art tool read the two Ruby tables from their source, and work out the other card
colours from the team's one colour. It will use any `Team` subclass with a name under `teams/`, and
the default for every other team. The default's GIFs are saved with their exact colours.

## Alternatives considered

- **A second colour table in Python.** Two real colours per team would look closer to the jerseys,
  but the tables could drift apart, and a team's own file can pick its colours.
- **Run Ruby from the tool to dump the tables.** Sturdier than matching text, but the machine that
  draws would need the right Ruby set up too.
- **A list of custom teams in `render.py`.** Every team's ticket would edit the same line.

## Consequences

A colour is written once. Reformatting either table can break the tool, which then stops with an
error. A changed colour needs the GIFs drawn again, and CI doesn't notice if they weren't. Default
teams look alike apart from colour, including teams that share a colour.
