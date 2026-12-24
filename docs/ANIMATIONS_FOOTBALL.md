# Football animations

Every NFL team has the same seven scenes, drawn in its own two colors, and a team can have
[its own scene before the trophy lift](#a-teams-own-win-scene). Files are
`assets/animations/nfl/<nickname>/<event>.gif`, such as `nfl/broncos/field_goal.gif`, in the same
format as hockey's ([ANIMATIONS](ANIMATIONS.md#files)). Live games play them (C1-81); a turnover returned for a touchdown plays the turnover, then the touchdown.

| Event | Scene | Card | Length |
|---|---|---|---|
| `touchdown` | A runner crosses the goal line and spikes the ball | `TOUCH DOWN!` | 5.0 s |
| `field_goal` | A kick tumbles between the uprights and the officials raise their arms | `FIELD GOAL` | 3.0 s |
| `two_point` | A dive over the pile past the pylon | `+2` `2 POINTS` | 3.0 s |
| `safety` | Two tacklers close on a carrier in the end zone, then jaws bite shut | `SAFETY` `+2` | 3.0 s |
| `interception` | A leaping catch, run back the other way | `PICKED OFF!` | 3.0 s |
| `fumble_recovery` | The ball bounces loose and a player dives on it | `FUMBLE` `OUR BALL` | 3.1 s |
| `win` | A trophy goes up under confetti | `WIN` and fireworks | 6.4 s |

The team that gets the animation is the one the scene celebrates. The players in gray are the other side.

## Watching them

```bash
bin/play_animation DEN --sport nfl            # all seven
bin/play_animation GB touchdown --sport nfl   # one
bin/play_animation --all win --sport nfl      # one event for every team
```

The other options are hockey's ([ANIMATIONS](ANIMATIONS.md#checking-them-on-the-panels)). The boards are blank between
animations.

## Drawing them

Set up the art tool as for hockey ([ANIMATIONS](ANIMATIONS.md#drawing-them)), then:

```bash
art/animations/.venv/bin/python art/animations/render.py --sport nfl
```

| File | Holds |
|---|---|
| `art/animations/football/scenes.py` | The seven events |
| `art/animations/football/wins/` | Teams' own win scenes, one file a team |
| `art/animations/football/figures.py` | Players by pose, the ball, the goalposts |
| `art/animations/football/letters.py` | The narrow letters, six to a panel |
| `lib/scoreboard/nfl/team_colors.rb` | Each team's main color and accent |

After changing a color, draw again and commit the GIFs
([ADR 0163](adr/0163-one-set-of-football-scenes-in-two-colors.md)). The art is original: no official logo,
mascot or league trophy. A team's own scene may show our own drawing of its animal or idea.

## A team's own win scene

Add `art/animations/football/wins/<nickname>.py` (such as `bills.py` or `49ers.py`) with a
`scene(team, lift)`. `team` holds the two colors, as in `scenes.py`, and `lift` is the 64×32 frames of
the shared trophy lift and card, 80 ms apiece. Return the whole win: your own frames, then the lift from
wherever your reveal left off, so it doesn't start twice:

```python
def scene(team, lift):
    return charge(team) + reveal(lift[:6]) + lift[6:]
```

The scene adds about 2 to 5 seconds, and its last 3 seconds are the unchanged `WIN` card. Put helpers that scenes share
in a file whose name starts with `_`. Draw again, and commit that team's `win.gif`
([ADR 0186](adr/0186-join-a-teams-win-scene-to-the-lift-when-drawing.md)).
To check it:

```bash
art/animations/.venv/bin/python -m unittest discover -s art/animations/tests -t art/animations
```
