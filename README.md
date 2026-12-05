# nhl_scoreboard

A live NHL scoreboard on LED matrix panels driven by a Raspberry Pi, written in Ruby. Game data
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
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | How the pieces fit, and what each issue adds |
| [`docs/adr/`](docs/adr/README.md) | Decisions and why |
| [`CLAUDE.md`](CLAUDE.md) | Project rules: code, docs, branches, licensed data |
| [`docs/BOT_ACCOUNT.md`](docs/BOT_ACCOUNT.md) | Setting up the account Claude contributes as, and the ruleset on `main` |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed |
| [`docs/WORKTREES.md`](docs/WORKTREES.md) | Finding a ticket's branch and worktree |
| [`docs/GAME_DATA.md`](docs/GAME_DATA.md) | Where game data lives, and fetching it |

## Quick start

With [mise](https://mise.jdx.dev) installed (see [setup](docs/RESUME.md#setup)):

```bash
bin/setup              # Ruby, gems, and the licensed-data pre-commit hook
bundle exec rspec      # tests, offline
bundle exec standardrb # lint
```

To line the boards up with a TV broadcast that runs behind the live feed, `bin/scoreboard --delay SECONDS`
holds them back by that many seconds (see [setup and running](docs/RESUME.md#running-the-app)).

## Watching shots on goal in a replay

While no goal is ticking, the band under each row of boards shows each game's shots on goal. A replay
with `--pace events` steps one play a second by default, so goals arrive faster than the ticker can
scroll them and the shots barely show. Slow it with `--step 10` (seconds between plays; a full night
takes about an hour):

```bash
script/claude/run bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/nhl-games/2026-11-25 --panels 4 --columns 2 --pace events --step 10 --serve 8080
```

Use 15 or 20 for longer gaps between goals. Fetching a night is in
[`docs/RESUME.md`](docs/RESUME.md#fake-canvas-on-the-mac).

Work is tracked in [issues](https://github.com/BryceARich/nhl_scoreboard/issues) titled
`[C1-yy]`, in build order.
