# Team animations

64×32 GIFs a team gets for special events, one board's whole block. The scoreboard doesn't play
them yet (C1-39 and C1-40).

## Files

`assets/animations/<logo name>/<event>.gif`, with the logo name from `TeamLogos`. Events are `goal`,
`win`, `power_play` and `penalty_kill`. Frames are 80 ms, and identical neighbours are stored as one
longer frame. Later frames hold only what changed, so read them in order.

Every current team has all four. A team without its own file gets the default: a slanted wipe in its
colour, long for `goal` and `win`, quick for the others, then the same cards.

## Drawing them

The GIFs are committed, so only the machine that draws them needs Python and Pillow
([ADR 0082](adr/0082-draw-animations-with-a-python-art-tool.md)):

```bash
python3 art/animations/render.py                  # rewrite assets/animations/
python3 art/animations/render.py --preview DIR    # also enlarged LED-style copies, outside the repo
python3 art/animations/render.py --sheet FILE     # also one PNG of every team's cards, outside the repo
```

| File in `art/animations/` | Holds |
|---|---|
| `kit.py` | Lettering, effects, the frame brightness cap, file writing |
| `events.py` | One entry per event: words, lengths and effects |
| `teams/base.py` | What a team supplies: colours, long and quick intros, how they clear |
| `teams/default.py` | The art for teams without their own file, and how its colours are picked |
| `tables.py` | Reads the teams and colours from `TeamLogos` and `TeamColors` |
| `teams/avalanche.py` | The Avalanche: mountain slide, snow gust, drifts |

A team gets its own art with a file in `teams/` holding a `Team` subclass whose `name` is its logo
name; `render.py` finds it and uses it instead of the default. No other file changes. After changing
`TeamColors` or `TeamLogos`, draw again and commit the GIFs
([ADR 0083](adr/0083-default-animations-from-the-ruby-team-tables.md)).

The default lifts colours too dim to read, and gives letters a darker outline when the colour is
light and a pale one otherwise. It also saves its GIFs with exactly its own colours
(`exact_colours` on a team); without that, Pillow rounds them to a generic 216 and speckles them.

## A team's ticket

The brief agrees the direction. Final tweaks and approval happen in the session that works the
ticket, which can also be given draft files saved from the briefing.

1. **The maintainer's brief comes first**, in the issue's description or a comment from them: what they envision, or
   "your choice". The maintainer then removes the `needs-brief` label, which until then keeps
   `/spawn_unblocked` and `/work_issue` off the issue. `/brief` finds the ticket, asks for it,
   writes it into the description and removes the label. Don't draw anything without a brief.
2. Draw the four events and show enlarged previews in the session. Say what you chose.
3. The maintainer **approves or requests changes**, on the pull request or in the session. Revise
   until approved. Don't mark it ready to merge without that.

Art is original: no official mascots, team logos redrawn, video or GIFs from elsewhere.
