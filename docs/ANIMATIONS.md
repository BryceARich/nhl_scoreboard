# Team animations

64×32 GIFs a team gets for special events, one board's whole block. The scoreboard plays them during
live games and replays. This page is mostly about hockey's; football's events and art are in
[ANIMATIONS_FOOTBALL](ANIMATIONS_FOOTBALL.md).

## When they play

| Event | Whose animation |
|---|---|
| `goal` | the scoring team |
| `win` | the winning team, a shootout included |
| `power_play` | the team with the advantage; a pulled goalie alone isn't one |
| `penalty_kill` | the team that killed the penalty, not when the power play scored |

- Each plays once, on its game's board. What has already happened when a game first reaches a board
  doesn't play, so a restart replays nothing. Animations follow `--delay`.
- Nothing plays for the team playing against the favorite.
- A game that is off the boards waits. The first time it is back, what changed while it was away plays
  (one goal animation per team that scored; `power_play` again for a bigger lead in skaters, such as
  five-on-four to five-on-three; `penalty_kill` when a short side got a skater back with no goal on the
  power play), then its new goals scroll on the ticker. Coming back with the same score and skaters
  plays nothing. A goal that ends a penalty gives the scorer its goal, not the other team a `penalty_kill`.
- A game's events play one after another, so an overtime goal plays before the win.
- A game that is animating keeps its board until it has finished.
- An animation covers the board's ticker band, stats and situation line. A new goal enters its row's
  ticker after the row's animations end.
- A missing animation changes nothing.

Why, and the edge cases: [ADR 0085](adr/0085-trigger-team-animations-from-changes-between-reads.md).
To watch a recorded night, use `bin/replay_night --serve` ([RESUME](RESUME.md#fake-canvas-on-the-mac)).

## Files

`assets/animations/<logo name>/<event>.gif`, with the logo name from the team's `Sport`
(`TeamLogos` for the NHL; another sport's names start with its folder, such as `nfl/`). Events are `goal`,
`win`, `power_play` and `penalty_kill`. Frames are 80 ms, and identical neighbours are stored as one
longer frame. Later frames hold only what changed, so read them in order.

Every current team has all four. A team without its own file gets the default: a slanted wipe in its
color, long for `goal` and `win`, quick for the others, then the same cards.

## Playing them

`AnimationLibrary#find(sport, tri_code, event)` reads a file, and `GameDisplay#play(animation, board:)`
plays it once over that board's scoreboard and the band under it. The other boards and the goals
already on the ticker carry on. In the main loop, `GameEvents` finds the events, by hockey's `EventRules`, and `TeamAnimations`
plays them. A missing or broken file is logged once and skipped. The GIFs are read in pure Ruby
([ADR 0084](adr/0084-read-gif-animations-in-pure-ruby.md)).

To watch one on the Mac, open http://127.0.0.1:8080 after this. It plays on the first board, shows
the scoreboard for 3 s, and repeats:

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 2 --frame scoreboard --serve 8080 --animation COL:goal
```

## Checking them on the panels

`bin/play_animation` plays animations with no game, through `GameDisplay#play`, the path a live
game uses. It shows each one's team and event in the terminal, and the team's scoreboard between
them.

```bash
bin/play_animation COL                # all four events for a team, one after another
bin/play_animation COL goal           # one team and one event
bin/play_animation COL goal --loop    # again and again until Ctrl-C
bin/play_animation --all              # every team in turn; --all goal does one event for each
bin/play_animation COL --pause 5      # seconds of scoreboard between them (default 2)
```

Team codes are any case, the events are `goal`, `win`, `power_play` and `penalty_kill`. A wrong team
or event, or one with no file, says so and lists what's valid. Ctrl-C stops it and leaves the panels
blank.

**On the Pi, stop the scoreboard first**: only one program can drive the panels. Run it as root,
with the `--led-*` flags if your panels aren't the default ([HARDWARE](HARDWARE.md#matrix-options)),
then start the service again:

```bash
sudo systemctl stop scoreboard
sudo "$(mise which ruby)" bin/play_animation COL
sudo systemctl start scoreboard
```

To watch the same frames from another device while the panels play, add `--preview PORT`. It has no
authentication, so never forward the port. If `tailscale serve` already forwards an HTTPS address to
a local port (check with `tailscale serve status`), use that port and leave the bind at its default,
`127.0.0.1`; only Serve can then reach it ([PI_REMOTE](PI_REMOTE.md)):

```bash
sudo "$(mise which ruby)" bin/play_animation COL --loop --preview 8080
```

Without Serve, bind to the Pi's Tailscale address instead: `--preview-bind "$(tailscale ip -4)"`, then
open `http://<that address>:8080`. The scoreboard service uses the same port for its own preview, so
stop it first. `--preview-fps` caps the frames a second (default 4).

On the Mac, `--serve PORT` uses the fake panels and shows them at http://127.0.0.1:PORT:

```bash
script/claude/run bin/play_animation COL --serve 8080 --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --led-cols=64 --led-chain=1
```

`--font FILE` picks the BDF font. The default is `rpi-rgb-led-matrix/fonts/5x7.bdf` in your home
folder, found through `SUDO_USER` under `sudo` (where `~` is root's); if yours is elsewhere, pass `--font`.

## Drawing them

The GIFs are committed, so only the machine that draws them needs Python 3.11 or newer and Pillow
([ADR 0082](adr/0082-draw-animations-with-a-python-art-tool.md)). Set up the tool's own environment
once, with the version and file hashes pinned in `art/animations/requirements.txt`:

```bash
python3 -m venv art/animations/.venv
```

```bash
art/animations/.venv/bin/pip install --require-hashes --only-binary :all: -r art/animations/requirements.txt
```

Then draw with that Python:

```bash
art/animations/.venv/bin/python art/animations/render.py                  # rewrite assets/animations/
art/animations/.venv/bin/python art/animations/render.py --preview DIR    # also enlarged LED-style copies, outside the repo
art/animations/.venv/bin/python art/animations/render.py --sheet FILE     # also a PNG of every team's cards, outside the repo
```

To move to a newer Pillow, change the version and hashes together, draw again, and compare the GIFs.

| File in `art/animations/` | Holds |
|---|---|
| `kit.py` | Lettering, effects, the frame brightness cap, file writing |
| `events.py` | One entry per event: words, lengths and effects |
| `teams/base.py` | What a team supplies: colors, long and quick intros, how they clear |
| `teams/default.py` | The art for teams without their own file, and how its colors are picked |
| `tables.py` | Reads the teams and colors from `TeamLogos` and `TeamColors` |
| `teams/avalanche.py` | The Avalanche: one growing slide, a roaring yeti (win), a skier's powder wall |
| `teams/blackhawks.py` | The Blackhawks: a hawk dives over the skyline and tears the panel, the Chicago flag's stars |
| `teams/bruins.py` | The Bruins: a brown bear rears up, roars and claws the panel open, a roaring head swallows the view |
| `teams/flames.py` | The Flames: prairie night burning white-hot, flames from the left |
| `teams/lightning.py` | The Lightning: storm over the bay and a strike, a bolt from the top |
| `teams/jets.py` | The Jets: a fighter-jet flyby and white-out, a three-jet formation |
| `teams/hurricanes.py` | The Hurricanes: warning flags in a gale and a cyclone, two flags ripping away |
| `teams/sharks.py` | The Sharks: a shark swims and bites, a 45-degree fin slice |
| `teams/islanders.py` | The Islanders: a fisherman's catch bounces at us, a sea-level lighthouse beam |
| `teams/ducks.py` | The Ducks (`mightyducks`): a masked duck's slap shot cracks the glass, a flying V of ducks |
| `teams/sabres.py` | The Sabres: a buffalo charges from a snowy plain and breaks the panel, a sabre duel cuts it in quarters |
| `teams/penguins.py` | The Penguins: a belly-sliding penguin and an ice wipe, a small penguin zipping across |
| `teams/kraken.py` | The Kraken: a ship dragged under by tentacles, an eye and six tentacles |
| `teams/bluejackets.py` | The Blue Jackets: a cannon that turns and fires, a head-on muzzle flash |
| `teams/redwings.py` | The Red Wings: a fan throws an octopus that splats on the ice and the screen, or flies past |
| `teams/stars.py` | The Stars: the Texas flag swirls into a shooting star, comet streaks and one star dragging the card in |
| `teams/kings.py` | The Kings: a far-off king slams a scepter and the screen shatters, a spinning crown and a glint |
| `teams/panthers.py` | The Panthers: eyes in the swamp and a pounce, a sitting panther's swipe that tears the panel |
| `teams/oilers.py` | The Oilers: a pumpjack, a gusher that floods the panel and drains, a splat of oil |
| `teams/canadiens.py` | The Canadiens: two waves of banners that part like curtains, three `ALLEZ!` stripes |
| `teams/predators.py` | The Predators: a sabretooth bursts from a block of ice, a catfish hits the ice and slides off |
| `teams/wild.py` | The Wild: a wolf howls at the moon and the northern lights fall, ribbons over a frozen lake spiral and open |
| `teams/devils.py` | The Devils: a devil's pitchfork strike splits the ground, and its thin tail cracks like a whip |
| `teams/goldenknights.py` | The Golden Knights: a knight charges past a neon LAS VEGAS sign and cracks the screen, a visor slams shut |
| `teams/senators.py` | The Senators: a centurion marches in and drives his shield into the screen, then throws a spear that drags the card in |
| `teams/rangers.py` | The Rangers: the Statue of Liberty's torch lights up the night, a subway train to the Garden and a taxi |
| `teams/capitals.py` | The Capitals: a bald eagle dives from over the Mall and rips three gashes, then swoops across in profile |
| `teams/mapleleafs.py` | The Maple Leafs: a leaf storm winds into a vortex and one big maple leaf bursts out, a gust of big leaves drags the card in |
| `teams/blues.py` | The Blues: a sax solo under the Gateway Arch whose notes flood the panel, a cascade of notes |
| `teams/flyers.py` | The Flyers: a skater hits the glass and it shatters, a three-man rush with a hit, a pass and a shot |
| `teams/canucks.py` | The Canucks: an orca's fin and breach whose splash floods the panel, a logger felling a cedar at the screen |
| `teams/mammoth.py` | The Mammoth: one charges the panel and it freezes over, a herd of three stampedes |

A team that wants different art for `goal` and `win` (or for the two quick events) overrides
`Team#intro_frames(event)`, which by default picks the long or quick intro.

A team that needs a longer or shorter reveal than its event's overrides `Team#uncover_frames(event)`,
and one that wants other letter colors on two-line cards overrides `Team#two_line_colors(flash)`.

A team gets its own art with a file in `teams/` holding a `Team` subclass whose `name` is its logo
name; `render.py` finds it and uses it instead of the default. No other file changes. After changing
`TeamColors` or `TeamLogos`, draw again and commit the GIFs
([ADR 0083](adr/0083-default-animations-from-the-ruby-team-tables.md)).

The default lifts colors too dim to read, and gives letters a darker outline when the color is
light and a pale one otherwise.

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
