# Scoreboard

A live scoreboard for NHL games on LED matrix panels driven by a Raspberry Pi, written in Ruby. Game data
comes from the [sports_ingest](https://github.com/BryceARich/sports_ingest) gem. It replaces the
Python scoreboard in NHL_Apps (`led_scoreboard.py`).

> **Status:** the matrix binding and a panel test (C1-01), and the scoreboard layout on the fake
> canvas (C1-04). There's no main loop yet.
> See [`docs/RESUME.md`](docs/RESUME.md) for current status and the next issues.

## Docs

| Read | For |
|---|---|
| [`docs/RESUME.md`](docs/RESUME.md) | Status, setup, hardware (panels, wiring, librgbmatrix), gotchas. **Start here.** |
| [`docs/PI_SETUP.md`](docs/PI_SETUP.md) | Setting up a Pi headless and working on it from a Mac over SSH |
| [`docs/PI_REMOTE.md`](docs/PI_REMOTE.md) | Reaching the Pi from outside the home network with Tailscale |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | How the pieces fit, and what each issue adds |
| [`docs/adr/`](docs/adr/README.md) | Decisions and why |
| [`docs/ANIMATIONS.md`](docs/ANIMATIONS.md) | The team animations, drawing them, and what a team's ticket needs |
| [`CLAUDE.md`](CLAUDE.md) | Project rules: code, docs, branches, licensed data |
| [`docs/BOT_ACCOUNT.md`](docs/BOT_ACCOUNT.md) | Setting up the account Claude contributes as, and the ruleset on `main` |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed |
| [`docs/WORKTREES.md`](docs/WORKTREES.md) | Finding a ticket's branch and worktree |
| [`docs/RENAME.md`](docs/RENAME.md) | Moving the repo, clones and Pi from the old `nhl_scoreboard` name |
| [`docs/GAME_DATA.md`](docs/GAME_DATA.md) | Where game data lives, and fetching it |

## Quick start

With [mise](https://mise.jdx.dev) installed (see [setup](docs/RESUME.md#setup)):

```bash
bin/setup              # Ruby, gems, and the licensed-data pre-commit hook
bundle exec rspec      # tests, offline
bundle exec standardrb # lint
```

`bin/scoreboard --sports nfl` shows the NFL instead of the NHL, and `--sports nhl,nfl` shows both on the same boards.

To line the boards up with a TV broadcast that runs behind the live feed, `bin/scoreboard --delay SECONDS`
holds them back by that many seconds (see [setup and running](docs/RESUME.md#running-the-app)).

A goal the NHL corrects, such as one credited to another scorer, scrolls again starting with
`CORRECTION:`.

## Team stats under the boards

While no goal is ticking, the band under each row of boards shows one team stat per game, away on the
left and home on the right: `SOG`, `HITS`, `BLK`, `FO%`, `GV`, `TK`, `PIM` and `PP`
(goals/opportunities). Each game moves to its next stat every 5 seconds while it's shown, and keeps its
place while another game has its board, so neighbouring boards can show different stats; `--stat-seconds SECONDS` changes that on
`bin/scoreboard`, `bin/replay_night`, `bin/fake_panels` and `script/pi/provision`. A goal takes the
band, and the games in that row resume at their next stat once the scorer has scrolled off. A stat a game
doesn't have is skipped; replays from play-by-play have no `PP`
([ADR 0060](docs/adr/0060-rotate-team-stats-in-the-idle-band.md)).

## Power plays and empty nets

While a game isn't at five-on-five, its part of the band shows that in place of its stats; the other
boards keep rotating, and a goal still takes the whole row's band.

The middle is the skaters as `away-home`, like the score, so a home power play reads `4v5`.

| Case | Under the away logo | Middle | Under the home logo |
|---|---|---|---|
| Power play | `PP` if away has it | `5v4` or `4v5` | `PP` if home has it |
| Even, short-handed | | `4v4`, `3v3` | |
| Empty net | `EN` if away's net is empty | `6v5` or `5v6` | `EN` if home's net is empty |

Three-on-three with both goalies in is normal overtime, so the stats keep rotating then. Nothing
shows before a game, in intermission, a shootout or a penalty shot, or when it is final. In replays the situation only
changes when a play happens ([ADR 0063](docs/adr/0063-situations-in-the-idle-band.md)).

## Replay pacing

A replay with `--pace events` steps one play a second by default, so goals arrive faster than the
ticker can scroll them and the stats barely show. Slow it with `--step 10` (seconds between plays; a
full night takes about an hour):

```bash
script/claude/run bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/nhl-games/2026-11-25 --panels 4 --columns 2 --pace events --step 10 --serve 8080
```

Use 15 or 20 for longer gaps between goals. Fetching a night is in
[`docs/RESUME.md`](docs/RESUME.md#fake-canvas-on-the-mac).

Work is tracked in [issues](https://github.com/BryceARich/scoreboard/issues) titled
`[C1-yy]`, in build order.
