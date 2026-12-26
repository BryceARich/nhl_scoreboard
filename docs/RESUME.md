# Picking back up

Start here after time away. Update this file when status or setup changes.

_Last updated: 2026-12-25 (C1-128)._

## Current status

**C1-128** (#258) plays a sound as each NHL and NFL animation starts: `--sounds`, `--sound-dir`, one at a time with the
favorite's kept ([HARDWARE](HARDWARE.md#sound), ADR 0188). The 11 clips in `assets/sounds/` are placeholders from
`art/sounds/`. Its specs pass offline with a fake player; hearing it on the Pi is for the maintainer.

**C1-83** (#166) adds `--sports nhl,nfl` to `bin/scoreboard`, `bin/fake_panels --live` and `script/pi/provision`: both
sports share the boards and tickers, each favorite holds a board, and `--favorite nhl:COL,nfl:DEN` names them.
A mixed day on the panels is for the maintainer.

**C1-81** (#164) plays the football animations and scrolls scores and turnovers on the ticker in live NFL games.
`NFL::LiveGames` reads a game's plays through `sports_ingest` when something may have happened
([ADR 0164](adr/0164-read-nfl-plays-when-something-may-have-happened.md)). No game has been seen in progress, so
watching one on the panels is for the maintainer.

**C1-78** (#161) adds `--sports nfl` to `bin/scoreboard`, `bin/fake_panels --live` and `script/pi/provision`: a board per
game with logos, quarter, clock, score, timeouts and down, distance and ball position. The favorite comes from
`--favorite` or `NFL_FAVORITE_TEAM`, and it follows today's games ([ADR 0161](adr/0161-follow-todays-nfl-games-from-the-week.md)).
No game has been seen in progress yet, so the `situation` fields are from `sports_ingest`'s notes; which end
`yard_line` counts from is the one to check. A live game on the panels is for the maintainer.

**C1-79** (#162) adds `NFL::FieldPositionBar`, the yards to go in a football board's top row, pulsing inside the 20
([ADR 0162](adr/0162-pulse-the-red-zone-one-color-at-a-time.md)). `NFL::ScoreboardLayout` draws it on the live NFL board while a team has the ball. Not yet seen in a real game or on the panels.
Checking it on the panels is for the maintainer.

**C1-94** (#186) lets a football team play its own scene before the trophy lift on a win
([ANIMATIONS](ANIMATIONS_FOOTBALL.md#a-teams-own-win-scene)). All 32 teams have one (C1-95 to C1-126, #187-#218).

**C1-80** (#163) gives all 32 NFL teams default animations for seven events
([ANIMATIONS](ANIMATIONS_FOOTBALL.md)). `bin/play_animation --sport nfl` plays them; live games do too (C1-81).
Approving the previews and watching them on the panels are for the maintainer.

**C1-77** (#160) adds 20×20 logos for the 32 NFL teams in `assets/logos/nfl/` ([ADR 0160](adr/0160-scale-the-nfl-logos-from-their-images.md)).
Each is the team's own image scaled down by `art/logos/nfl.py`, from PNGs kept outside the repo. The Panthers
have their blue behind them. Approving the sheet, and checking them on the panels, is for the maintainer.

**C1-93** (#172) starts a corrected goal's second scroll with `CORRECTION:` (ADR 0172). Its specs pass offline; seeing
one during a live game on the panels is for the maintainer.

**C1-76** (#159) moves everything that is hockey's own into `lib/scoreboard/nhl/` and has the shared classes ask each
game's `Sport` for it; the loop reads one feed per sport (ADR 0159). Hockey draws the same pixels, so there is nothing
new to check on the panels. The log's read lines now end with `(nhl)`.

**C1-75** (#158) makes every game, goal, team lookup and favorite carry its sport, ready for football teams that share a
code with an NHL team (ADR 0158). Hockey is still the only sport and draws the same pixels, so there is nothing to
check on the panels.

**C1-74** (#157) renames the project from `nhl_scoreboard` to `scoreboard`: the module, the library folder, and the
Pi's service, settings file and logs. `script/pi/provision` moves an installed Pi over (ADR 0157). Its specs pass
offline; renaming the GitHub repo, updating the clones and running it on the Pi are for the maintainer ([RENAME](RENAME.md)).

**C1-68** (#114) gives the Canucks their own animations: an orca breach for goal and win, a logger felling a cedar for
power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking
them on the panels is for the maintainer.

**C1-71** (#117) gives the Capitals their own animations: a bald eagle dives from over the Mall and tears the panel
for goal and win, and swoops across for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
The maintainer approved the previews; checking them on the
panels is for the maintainer.

**C1-66** (#112) gives the Maple Leafs their own animations: a leaf storm and one big maple leaf for goal and win, a
gust of big leaves for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer
approved the previews; checking them on the panels is for the maintainer.

**C1-64** (#110) gives the Blues their own animations: a saxophone solo under the Gateway Arch for goal and win, a
cascade of notes for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved
the previews; checking them on the panels is for the maintainer.

**C1-69** (#115) gives the Golden Knights their own animations: a knight charges past a neon LAS VEGAS sign and
cracks the screen for goal and win, a visor slams shut for power play and penalty kill
([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-60** (#106) gives the Flyers their own animations: a skater hits the glass for goal and win, a three-man rush
with a hit, a pass and a shot for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The
maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-59** (#105) gives the Senators their own animations: an original centurion's shield charge for goal and win,
a spear throw for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the
previews; checking them on the panels is for the maintainer.

**C1-58** (#104) gives the Rangers their own animations: Liberty's torch for goal and win, a subway train to the
Garden and a taxi for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the previews
and checking them on the panels are for the maintainer.

**C1-56** (#102) gives the Predators their own animations: a sabre-toothed cat bursts from a block of ice for goal
and win, a catfish hits the ice for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
Approving the previews and checking them on the panels are for the maintainer.

**C1-55** (#101) gives the Devils their own animations: a horned devil's pitchfork strike for goal and win, its thin
tail cracking like a whip for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the
previews and checking them on the panels are for the maintainer.

**C1-54** (#100) gives the Canadiens their own animations: retired-number banners under a silver championship set for
goal and win, three `ALLEZ!` stripes for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
Approving the previews and checking them on the panels are for the maintainer.

**C1-53** (#99) gives the Wild their own animations: a wolf howling at the moon under the northern lights for goal
and win, lights over a frozen lake for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
Approving the previews and checking them on the panels are for the maintainer.

**C1-52** (#98) gives the Kings their own animations: a far-off king slams a scepter and the screen shatters for goal
and win, a spinning crown and a glint for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-50** (#96) gives the Oilers their own animations: an oil gusher for goal and win, an oil splash for power play
and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the previews and checking them on the panels
are for the maintainer.

**C1-49** (#95) gives the Red Wings their own animations: a fan's octopus toss onto the ice and the screen for goal
and win, the throw and a fly-past for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the
previews and checking them on the panels are for the maintainer.

**C1-45** (#91) gives the Blue Jackets their own animations: a cannon that swings round and fires for goal and win, a
head-on muzzle flash for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the
previews and checking them on the panels are for the maintainer.

**C1-51** (#97) gives the Panthers their own animations: eyes in a dense swamp forest and a pounce for goal and win, a
sitting panther's swipe that tears the panel for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
Approving the previews and checking them on the panels are for the maintainer.

**C1-37** (#82) adds the team animation art kit and the Avalanche's four GIFs
([ANIMATIONS](ANIMATIONS.md)). Checking them on the panels is for the maintainer.
**C1-38** (#83) gives every other team default GIFs for the four events, a wipe in the team's color (ADR 0083).
Looking over the sheet of all teams' cards, and the panels, is for the maintainer.
Drawing art now uses its own Python environment with a pinned Pillow ([ANIMATIONS](ANIMATIONS.md#drawing-them)).
**C1-39** (#84) plays a GIF over one board's block, once, on the loop clock (ADR 0084);
`bin/fake_panels --animation COL:goal` previews it ([ANIMATIONS](ANIMATIONS.md#playing-them)). Its specs
pass offline; checking it on the panels is for the maintainer.
**C1-40** (#85) plays them on goals, wins, power plays and penalty kills, in live games and replays
([ANIMATIONS](ANIMATIONS.md#when-they-play), ADR 0085). Its specs pass offline; a live game on the panels
is for the maintainer.
**C1-72** (#121) adds `bin/play_animation`, which plays any team's animations on demand, on the panels or
the fake ones ([ANIMATIONS](ANIMATIONS.md#checking-them-on-the-panels)). On the Pi, stop the scoreboard
service first: `sudo systemctl stop scoreboard`, then start it again after. Its specs pass offline;
watching the full set on the panels is for the maintainer.

**C1-62** (#108) gives the Kraken their own animations: a ship dragged under by tentacles for goal and win, an eye
and six tentacles for power play and penalty kill. The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-46** (#92) gives the Flames their own animations: a prairie night for goal and win, flames from the left for
power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Checking them on the panels is for the maintainer.

**C1-65** (#111) gives the Lightning their own animations: a storm over the bay for goal and win, a bolt from
the top for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Checking them on the panels is for the maintainer.

**C1-70** (#116) gives the Jets their own animations: a fighter-jet flyby for goal and win, a three-jet formation for
power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-44** (#90) gives the Hurricanes their own animations: warning flags in a rising gale and a cyclone for goal and win, two
flags ripping away for power play and penalty kill; the quick reveal is 8 frames through `Team#uncover_frames`
([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking them on the panels is for the maintainer.
**C1-63** (#109) gives the Sharks their own animations: a shark swims, turns and bites through the panel for goal
and win, a 45-degree fin slice for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Checking them on the panels is for the maintainer.

**C1-67** (#113) gives the Mammoth their own animations: a mammoth charges across a ridge and another head on into the
panel for goal and win, a herd of three for power play and penalty kill
([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer's approval of the previews and a check on the panels are pending.

**C1-57** (#103) gives the Islanders their own animations: an original fisherman hauls a fish that bounces at us for goal
and win, a sea-level lighthouse beam for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Checking them on the panels is for the maintainer.

**C1-61** (#107) gives the Penguins their own animations: a belly-sliding penguin and an ice wipe for goal
and win, a small penguin zipping across for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving
the previews and checking them on the panels are for the maintainer.

**C1-47** (#93) gives the Blackhawks their own animations: a black hawk dives over the Chicago skyline for goal and win, the
Chicago flag's stars for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the previews and checking
them on the panels are for the maintainer.

**C1-42** (#88) gives the Bruins their own animations: a brown bear that rears up, roars and claws the panel open for
goal and win, a roaring bear head for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The
maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-43** (#89) gives the Sabres their own animations: a buffalo charge for goal and win, a sabre duel for
power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-41** (#87) gives the Ducks their own animations: a masked duck's slap shot that cracks the glass for goal
and win, a flying V of ducks for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving
the previews and checking them on the panels are for the maintainer.

**C1-73** (#136) redraws the Avalanche's animations: one continuous slide for goal, a roaring yeti for win, a skier's
powder wall for power play and penalty kill, and `Team#intro_frames` to pick an intro by event
([ANIMATIONS](ANIMATIONS.md#drawing-them)). The maintainer approved the previews; checking them on the panels is for the maintainer.

**C1-48** (#94) gives the Stars their own animations: the Texas flag swirls into a shooting star for goal and win,
comet streaks for power play and penalty kill ([ANIMATIONS](ANIMATIONS.md#drawing-them)). Approving the previews
and checking them on the panels are for the maintainer.

Milestone C1 Scoreboard: **C1-00** (scaffold) and **C1-08** (CI, `.github/workflows/ci.yml`) are
done. **C1-01** (#2) adds the FFI binding and `bin/hello_panels`; its specs pass offline, and the
panel check is waiting for the maintainer on the Pi. **C1-02** (#3) adds the fake canvas for the
Mac; its specs pass, and `bin/fake_panels` is for a human to look at. **C1-03** (#4) adds the
logo loader; its 34 logos are pre-sized to 20×20 in `assets/logos/`. **C1-04** (#5) adds
`ScoreboardLayout`, which draws the left 64 columns from a game's live state (ADR 0005); its specs
pass, and `bin/fake_panels --frame scoreboard` is for a human to look at. **C1-05** (#6) adds the goal ticker, a band under the boards in rows 24 to 31 that scrolls the latest goal in the scoring team's colors across the whole grid (ADR 0006); its specs pass, and `--demo ticker` is for a human to look at. **C1-06** (#7) adds the main loop and
`bin/scoreboard` (ADR 0007): the game picker, adaptive polling, and offline tolerance. Its specs pass
offline; a run on the panels and through a full game are for the maintainer. **C1-11** (#29) makes the
loop follow the local day's games: each read is today's games, a final game leaves the rotation after one
dwell, and an empty day blanks the boards (ADR 0029). Its specs pass offline; a real day on the panels is
for the maintainer. **C1-12** (#33) adds `--delay SECONDS` to `bin/scoreboard` and `bin/replay_night`, which holds the
boards back from the feed (ADR 0030). Its specs pass offline; checking it against a live game on the panels is for the maintainer.
**C1-13** (#35) reads game state `OVER` as final (the `sports_ingest` pin moves to `8b5d905`, which maps it;
its spec uses a synthetic fixture). A finished game shows `FINAL` and leaves the rotation. Confirming game
2026020403 on the panels is for the maintainer. A preview-server crash on a dropped browser connection is
fixed in #36 (C1-14): the preview logs the dropped client and keeps serving.
**C1-15** (#39) keeps the favorite's final game on its board after a win and drops it at once after a loss
(ADR 0039). Its specs pass offline; checking a real win and loss on the panels is for the maintainer.
**C1-18** fixes a goal ticker crash on the real panels: `GoalTicker` called a method only the Mac's font
has. The first `--hardware` replay on the Pi found it.
**C1-07** (#8) adds the Pi service and `script/pi/provision`: it starts the scoreboard on boot,
restarts it after a crash, rotates its logs, and takes the favorite, boards, columns, dwell, delay, refresh cap and
an isolated CPU as settings (ADR 0008). Its specs pass offline; a boot, a network drop and a reboot onto the isolated CPU are for the maintainer on the Pi.
**C1-09** (#19) adds the replays: `GameRecording` reads a recording, `PlayByPlay` builds one from a finished game's
play-by-play, `NightReplay` plays several games on one clock, and `bin/replay_night` runs a night through
the main loop on the fake panels. Its specs pass on synthetic data. The gem is in the Gemfile (ADR 0007), but nothing in C1-09 fetches
from the NHL yet: the recorder for live games is still to come. A run on a real night is for the maintainer.
**C1-10** (#25) fixes the goal ticker, which never scrolled: the main loop now keeps a scroll clock and
redraws ten times a second (ADR 0025). Its specs pass; a run on the panels is for the maintainer.
**C1-19** (#49) adds a screenshot step to `/work_issue` for UI tickets ([below](#screenshots-for-ui-tickets)).
**C1-20** (#47) puts the home logo on the right on every board (the slots were swapped). Its specs pass offline; checking the real panels is for the maintainer.
**C1-21** (#48) centres `FINAL` on a finished game, and a shootout's `SO` (live and finished) on the board. Its specs pass offline; checking it on the panels is for the maintainer.
**C1-22** (#54) shows each game's shots on goal in the band under its board while no goal is ticking (ADR 0054).
Its specs pass offline; checking it during a live game on the panels is for the maintainer.
**C1-25** (#60) rotates that band through every team stat ([README](../README.md#team-stats-under-the-boards),
ADR 0060); the `sports_ingest` pin moves to `4c9d6de` for `team_stats`. Its specs pass offline; checking it during a
live game on the panels is for the maintainer.
**C1-26** (#62) reads the NHL on its own thread, so the ticker, stats and rotation carry on during a read (ADR 0062); it
covers #46. Its specs pass offline; checking it on the panels during a live night is for the maintainer.
**C1-27** (#63) shows a game's power play, short-handed play or empty net in its part of that band in place of
the stats ([README](../README.md#power-plays-and-empty-nets), ADR 0063). Its specs pass offline; checking it during a
live game on the panels is for the maintainer.
**C1-30** (#70) plays a goal sound through a USB speaker, `--goal-sound` and `--sound-card` ([HARDWARE](HARDWARE.md#sound),
ADR 0070). Its specs pass offline with a fake player; hearing it on the Pi is for the maintainer.
**C1-29** (#67) centres a finished overtime game's `OT` between the logos, like `SO`. Its specs pass offline;
checking it on the panels is for the maintainer.
**C1-23** (#56) draws the score as `away-home`, matching the logos and shots. Its specs pass offline;
checking it on the panels is for the maintainer.
**C1-24** (#57) documents the ruleset that requires @BryceARich's code owner approval and both CI checks
to merge into `main` (ADR 0057). The maintainer creates it in the repo settings
([BOT_ACCOUNT](BOT_ACCOUNT.md#the-ruleset-on-main)).
**C1-28** (#66) takes the panel layout as `--led-*` flags, with a pixel mapper for a wall such as 4×4
([HARDWARE](HARDWARE.md#a-44-wall-16-panels), ADR 0066). Its specs pass offline; building and checking the wall is for the
maintainer.
**C1-34** (#76) serves the boards' frames to a browser with `--preview PORT` on `bin/scoreboard`
([PI_SERVICE](PI_SERVICE.md#preview-the-boards-from-another-device), ADR 0076). Its specs pass offline; opening it from another
device and watching the panels for flicker with a viewer connected are for the maintainer on the Pi.
**C1-35** (#77) documents reaching the Pi from anywhere with Tailscale ([PI_REMOTE](PI_REMOTE.md), ADR 0077) and adds
`script/pi/provision --tailscale`. Its specs pass offline; installing, signing in and SSH from outside the home
network are for the maintainer.
**C1-36** (#78) documents putting `tailscale serve` in front of the localhost preview, to open it from anywhere on the tailnet
([PI_REMOTE](PI_REMOTE.md#the-board-preview-over-tailscale), ADR 0086). Docs only; trying it from outside the home network is
for the maintainer.
CI runs the licensed-data guard and the specs and lint on every pull request and on `main`. Check each issue's
"Blocked by", which can name `sports_ingest` issues. `script/claude/ready-issues --all` does that
for you, and `/spawn_unblocked` starts sessions for the ready ones.

## Setup

On a Mac:

```bash
xcode-select --install        # skip if already installed
brew install mise libyaml openssl@3 git
echo 'eval "$(mise activate zsh)"' >> ~/.zshrc && exec zsh
```

On a Pi, follow [`PI_SETUP.md`](PI_SETUP.md): flashing a 64-bit OS headless, SSH from the Mac, the
install in `tmux`, and viewing a Pi-side preview from the Mac's browser.

Then on the Mac:

```bash
git clone https://github.com/BryceARich/scoreboard.git
cd scoreboard
bin/setup                 # Ruby, gems, pre-commit hook
bundle exec rspec         # should be green
bundle exec standardrb    # should be clean
```

### Running the app

On the Pi, as root, with the panels wired and librgbmatrix built ([`HARDWARE.md`](HARDWARE.md)).
It puts the favorite team's game on the first board while it plays today, and rotates the other games
through the remaining boards, live ones first. The board count comes from the grid:

```bash
sudo NHL_FAVORITE_TEAM=COL "$(mise which bundle)" exec "$(mise which ruby)" bin/scoreboard ~/rpi-rgb-led-matrix/fonts/5x7.bdf
```

`--favorite TRI` does the same as `NHL_FAVORITE_TEAM`, and `--dwell SECONDS` sets how long each
game holds its board (10 by default). `--delay SECONDS` holds the boards back from the live feed (0 by
default), to line them up with a TV broadcast that runs behind; the score, clock and goal ticker move
together ([ADR 0030](adr/0030-delay-the-boards-in-the-main-loop.md)). `--preview PORT` serves what the panels show to a browser (below). `--stat-seconds SECONDS` sets how long
each team stat holds the band under the boards (5 by default). The boards default to a full grid of the panels;
`--boards N --columns N` lays out another grid, such as 7 boards in 4 columns, if it fits the panels.
The `--led-*` flags describe other panels ([HARDWARE](HARDWARE.md#matrix-options)). `--sports nfl` shows football instead, with its favorite in
`NFL_FAVORITE_TEAM`. It reads the games through `sports_ingest`, which the Pi
must reach over the network. On the Pi, `script/pi/provision` sets it up as a boot service with these settings; see
[`PI_SERVICE.md`](PI_SERVICE.md).

### Preview the panels from another device

`--preview PORT` on `bin/scoreboard` (or `bin/replay_night --hardware`) serves the frames the panels
show at `http://ADDR:PORT`, with the same page as `fake_panels --serve`. It binds `127.0.0.1` unless
`--preview-bind ADDR` is given. **It has no authentication: use a LAN address or `0.0.0.0` on a trusted
home network only, and never forward the port through the router.** Frames are encoded only while a
page is open, at most `--preview-fps` (default 4) a second. Details, and the setting in the service,
are in [PI_SERVICE](PI_SERVICE.md#preview-the-boards-from-another-device).

### Fake canvas on the Mac

`FakeMatrix` and `FakeCanvas` draw in memory with the same methods as the real ones, and show the
frame in a terminal, as a PNG, or in a browser page. No panels, librgbmatrix or root needed. Give it a BDF font from
the repo above (the Mac copy works too):

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/7x13.bdf --png preview.png
```

For a live window, serve the frame and open it in a browser (Ctrl-C stops it):

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 1 --frame scoreboard --serve 8080
```

Then open http://127.0.0.1:8080. The frame is the game state in `--state FILE` (JSON, default
`assets/demo_game.json`; the teams' logos come from their tri-codes). Give a different state to draw
it:

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 1 --frame scoreboard --state my_game.json --serve 8080
```

Add `--demo countdown` to play the state out in the browser, one second per frame: the clock counts
down to 00:00. `--demo home-logos` cycles the home team through every logo. `--demo ticker` scrolls
the latest goal across the band under the boards, a column every tenth of a second. All need `--serve` and
`--frame scoreboard`:

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 1 --frame scoreboard --serve 8080 --demo countdown
```

`--demo replay` plays a recording back, one frame a second. A recording is a JSON Lines file of reads
from a live game, kept outside the repo; `--state` names it. The repo's synthetic one is in
`spec/fixtures/replay_game.jsonl`:

```bash
script/claude/run bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 1 --frame scoreboard --state spec/fixtures/replay_game.jsonl --serve 8080 --demo replay
```

The format and the frame rule are in [ADR 0019](adr/0019-replay-recordings-one-frame-a-second.md).

Today's live games go through the main loop on the fake panels with `--live`. It reads the NHL through `sports_ingest`, so a Mac needs `SSL_CERT_FILE`. The boards, rotation, dwell and goal ticker match `bin/scoreboard` on the Pi, and the page refreshes every 0.1 s:

```bash
SSL_CERT_FILE=/etc/ssl/cert.pem script/claude/run bundle exec ruby bin/fake_panels ~/rpi-rgb-led-matrix/fonts/5x7.bdf --cols 64 --chain 1 --frame scoreboard --serve 8080 --live
```

Run it with `bundle exec ruby` so the gem loads. `--favorite`, `--dwell` and `--delay` work as they do for `bin/scoreboard`. `--panels N` sets the boards (each 64 columns wide) and `--columns N` the boards per row, as in `bin/replay_night`; the canvas has to be big enough (`--rows`, `--cols`, `--chain`), and the script says so if not. For 4 boards in 2 columns on four 64-wide panels, add `--rows 64 --cols 64 --chain 4 --panels 4 --columns 2`.

A whole night goes through the main loop with `bin/replay_night`. Put one recording (`.jsonl`) or play-by-play
payload (`.json`) per game in a directory outside the repo. `--panels` sets the boards, `--columns` the boards per
row. Give lists (`--panels 2,4 --columns 1,2`) to try every layout that fits: `--png` writes one frame per layout at
`--at` seconds (`--scale N` makes each LED N pixels square), and `--serve` plays the layouts in turn, each for the whole night (or `--hold` seconds).
`--serve --favorite COL --from-period 2` starts the night when COL's game reaches period 2:

```bash
script/claude/run bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/games/2026-11-25 --panels 6 --columns 3 --serve 8080
script/claude/run bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/games/2026-11-25 --panels 2,4 --columns 1,2 --png night.png --at 2400
```

Fetch a day's final games first (outside the repo; on a Mac set `SSL_CERT_FILE`), then replay them one
play a second:

```bash
SSL_CERT_FILE=/etc/ssl/cert.pem script/claude/run bundle exec ruby bin/fetch_night 2026-11-25 ~/nhl-games/2026-11-25
script/claude/run bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/nhl-games/2026-11-25 --panels 4,8,12 --columns 4 --pace events --serve 8080
```

On the Pi, add `--hardware` (as root, with one `--panels` and one `--columns` that match the panels) to play the night
on the real panels. It takes the same `--led-*` flags as `bin/scoreboard`. It isn't run on a Pi yet.

The night is in [ADR 0019 (night)](adr/0019-night-replay-through-the-main-loop.md).

The terminal view needs 24-bit color. Text uses `BdfFont`, a pure-Ruby reader, because `Font`
needs librgbmatrix ([ADR 0003](adr/0003-pure-ruby-fake-canvas.md)).

### Screenshots for UI tickets

For a ticket that changes what the boards show, `/work_issue` renders the fake canvas to a PNG
outside the repo, shows it in the session, and offers another at wrap-up. Other tickets skip this.
The commands are in [`work_issue.md`](../.claude/commands/work_issue.md). No PNG or recording goes
into git, an issue or a PR, even where a ticket asks for a screenshot in the PR description: the
render is shown in the session only, and the PR says so. The reason is the licensed-data rule and
the team logos on the boards.

## Hardware

Panels, wiring, matrix options and the librgbmatrix build are in [`HARDWARE.md`](HARDWARE.md).

## Known gotchas

- **macOS system Ruby (2.6) is too old.** If `which ruby` isn't mise's, use `mise exec -- <command>`.
- **On-board sound conflicts with the matrix.** Put `blacklist snd_bcm2835` in a file under
  `/etc/modprobe.d/`, run `sudo update-initramfs -u`, and reboot.
- **Run matrix programs as root.** The library drops privileges to `daemon` after it sets up the GPIO,
  so files opened later must be readable by that user. The scoreboard turns the drop off
  (`drop_privileges` is -1 in `MatrixSettings`; 0 would keep the default drop).
- **Pi 5:** upstream's support statements conflict. Prefer an older model until tested.
- **GPIO slowdown is a runtime option** in the C API (`RGBLedRuntimeOptions`); rows, chain and
  mapping are in `RGBLedMatrixOptions`.
- **A ticket's branch lives in one worktree.** `git switch` refuses a branch checked out elsewhere;
  see [WORKTREES](WORKTREES.md).
- **Game data goes outside the repo, and a Mac needs `SSL_CERT_FILE` to fetch it.** See
  [GAME_DATA](GAME_DATA.md).
