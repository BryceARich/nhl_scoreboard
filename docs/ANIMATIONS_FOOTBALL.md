# Football animations

Every NFL team has the same seven scenes, drawn in its own two colors. Files are
`assets/animations/nfl/<nickname>/<event>.gif`, such as `nfl/broncos/field_goal.gif`, in the same
format as hockey's ([ANIMATIONS](ANIMATIONS.md#files)). Live games don't play them yet (#164).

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

The other options are hockey's ([ANIMATIONS](ANIMATIONS.md#checking-them-on-the-panels)). There is no
football scoreboard yet, so the boards are blank between animations.

## Drawing them

Set up the art tool as for hockey ([ANIMATIONS](ANIMATIONS.md#drawing-them)), then:

```bash
art/animations/.venv/bin/python art/animations/render.py --sport nfl
```

| File | Holds |
|---|---|
| `art/animations/football/scenes.py` | The seven events |
| `art/animations/football/figures.py` | Players by pose, the ball, the goalposts |
| `art/animations/football/letters.py` | The narrow letters, six to a panel |
| `lib/scoreboard/nfl/team_colors.rb` | Each team's main color and accent |

After changing a color, draw again and commit the GIFs
([ADR 0163](adr/0163-one-set-of-football-scenes-in-two-colors.md)). The art is original: no logos,
mascots or league trophy.
