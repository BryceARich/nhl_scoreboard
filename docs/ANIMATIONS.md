# Team animations

64×32 GIFs a team gets for special events, one board's whole block. The scoreboard doesn't play
them yet (C1-39 and C1-40).

## Files

`assets/animations/<logo name>/<event>.gif`, with the logo name from `TeamLogos`. Events are `goal`,
`win`, `power_play` and `penalty_kill`. Frames are 80 ms.

## Drawing them

The GIFs are committed, so only the machine that draws them needs Python and Pillow
([ADR 0082](adr/0082-draw-animations-with-a-python-art-tool.md)):

```bash
python3 art/animations/render.py                  # rewrite assets/animations/
python3 art/animations/render.py --preview DIR    # also enlarged LED-style copies, outside the repo
```

| File in `art/animations/` | Holds |
|---|---|
| `kit.py` | Lettering, effects, the frame brightness cap, file writing |
| `events.py` | One entry per event: words, lengths and effects |
| `teams/base.py` | What a team supplies: colours, long and quick intros, how they clear |
| `teams/avalanche.py` | The Avalanche: mountain slide, snow gust, drifts |

A new team is a file in `teams/` and an entry in `TEAMS` in `render.py`.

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
