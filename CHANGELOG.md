# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed

- The Pi provisioning spec passes on a Mac: it expected the app folder with its `/var` symlink resolved, but
  `script/pi/provision` writes the path it was run by. The script is unchanged. Build order: C1-142.
- A slow or stuck NFL plays read no longer holds up the scores, and a game's win now plays after its last score.
  A final keeps its board until its last plays are in, for up to 30 seconds. Build order: C1-81.

### Changed

- Drawing a logo or an animation frame reads its bytes in place instead of making two objects for every pixel, so each
  redraw costs much less CPU. The pixels drawn are the same. Build order: C1-92.

### Added

- `--sounds` plays a sound as each team animation starts, NHL and NFL, one at a time: a new sound cuts off the
  one playing, except that a favorite's keeps playing and drops a non-favorite's. `--sound-dir DIR` replaces the
  committed sounds file by file, and `--goal-sound` still replaces the NHL goal's. `art/sounds/` synthesizes the
  placeholder clips in `assets/sounds/`. `bin/scoreboard`, `bin/replay_night` and `script/pi/provision` take the flags.
  Decision in ADR 0188. Hearing it on the Pi is for the maintainer. Build order: C1-128.
- `--sports nhl,nfl` shows NHL and NFL games on the same boards, with a favorite for each
  (`--favorite nhl:COL,nfl:DEN`). With one board free for two favorites, the live one gets it, or they take turns.
  Build order: C1-83.
- Live NFL games play team animations for touchdowns, field goals, two-point tries, safeties, interceptions, fumble
  recoveries and wins, and the ticker names each score and turnover. Not yet checked against a game in progress.
  Build order: C1-81.
- `--sports nfl` shows live NFL games: logos, quarter, clock, score, timeouts, and down, distance and ball position,
  with the favorite from `--favorite` or `NFL_FAVORITE_TEAM`. `script/pi/provision` takes `--sports` too. The default
  stays `nhl`. It follows today's games (ADR 0161). Not yet checked against a game in progress. Build order: C1-78.
- Every NFL team's win starts with its own scene before the trophy lift. Build order: C1-95 to C1-126.
- A football team can have its own scene before the trophy lift on a win: one file a team in
  `art/animations/football/wins/`.  CI now runs the art tool's tests.
  Decision in ADR 0186. Build order: C1-94.
- A field position bar for a football board's top row: as long as the yards to the end zone, in the color of the team
  with the ball, pulsing inside the 20. The live NFL board draws it. Decision in ADR 0162. Build order:
  C1-79.
- Every NFL team has default animations for a touchdown, field goal, two-point try, safety, interception, fumble
  recovery and win, in its own colors, under `assets/animations/nfl/`. `bin/play_animation --sport nfl` plays them.
  Live games don't yet. Decision in ADR 0163. Build order: C1-80.

- 20×20 logos for all 32 NFL teams, in `assets/logos/nfl/`, with `NFL::TeamLogos` to find them by team code.
  Each is the team's own image scaled down, with nothing redrawn;
  the Panthers sit on their blue so they show. Made by `art/logos/nfl.py` (ADR 0160). `--sports nfl` shows them. Build order: C1-77.
- A goal the NHL corrects, such as one credited to another scorer, scrolls again starting with
  `CORRECTION:`, so it doesn't look like another goal. Decision in ADR 0172. Build order: C1-93.
- Spec for the board preview (C1-09): the server keeps answering when a browser drops a connection mid-response. The
  fix itself is already on main. Build order: C1-09.

- How to open the board preview from anywhere on the tailnet (C1-36): keep `--preview PORT` on its
  localhost bind and put `tailscale serve` in front of it, with the check that Funnel is off. In
  `docs/PI_REMOTE.md`. Decision in ADR 0086. Build order: C1-36.
- The Vancouver Canucks have their own animations, in blue and green: an orca's fin circles under mountains at dusk,
  the orca breaches, and its splash floods the panel and drains away (goal, win), and a logger takes two axe blows at
  a great cedar that falls at the screen before its boughs drop away (power play, penalty kill), on a card with rain
  and a blue and green wave. Art in `art/animations/teams/canucks.py`. Build order: C1-68.
- The Washington Capitals have their own animations, in red, white and blue: an original bald eagle soars past the
  Washington Monument and the Capitol, turns, dives at the screen and tears three gashes that widen onto the card (goal,
  win), and a big eagle flaps across and drags the card in behind its tail (power play, penalty kill), on a card with
  faint stars and a striped line. Art in `art/animations/teams/capitals.py`. Build order: C1-71.
- The Toronto Maple Leafs have their own animations, in blue and white: maple leaves blow past, the wind winds them
  into a vortex, one big leaf bursts out of the middle and the panel breaks apart into the card (goal, win), and two
  staggered rows of big leaves blow across and drag the card in (power play, penalty kill), on a card with faint leaves
  drifting behind and a blue and white stripe. The leaves are original pixel art. Art in
  `art/animations/teams/mapleleafs.py`. Build order: C1-66.
- The St. Louis Blues have their own animations, in blue and gold: a saxophone player in a blue jacket and hat plays
  with the Gateway Arch behind, notes stream from the bell and flood the panel, and the card bursts out of the middle in
  a ring of gold notes (goal, win), and blue and gold notes pour down the panel and fall away to the card (power play,
  penalty kill), on a card with faint notes drifting up and a blue wave. Art in `art/animations/teams/blues.py`.
  Build order: C1-64.
- The Vegas Golden Knights have their own animations, in gold and red: an armored knight gallops across the desert
  past a neon LAS VEGAS sign, turns, drives the lance point into the screen and the cracked pieces fall away (goal,
  win), and two gold helmet plates slam shut, the eye slit glows red and they part (power play, penalty kill), on a
  card with gold specks and chasing gold and red dots. Art in `art/animations/teams/goldenknights.py`.
  Build order: C1-69.
- The Philadelphia Flyers have their own animations, in orange, black and white: an original skater in a white helmet
  builds up speed, turns and hits the glass head-on, which cracks and falls in pieces onto the card (goal, win), and
  three skaters rush the ice, one flattening a defender, one passing and one shooting, before the card bursts out of
  the net (power play, penalty kill), on a white card with a dashed orange and black line. Art in
  `art/animations/teams/flyers.py`. Build order: C1-60.
- The Ottawa Senators have their own animations, in red and gold: an original Roman centurion marches past columns,
  raises a tall shield, turns and drives it into the screen, and the shield cracks and splits onto the card (goal,
  win), and the centurion draws back and throws a spear, which crosses up close and drags the card in from the left
  (power play, penalty kill), on a card with rising embers and a red and gold border. Art in
  `art/animations/teams/senators.py`. Build order: C1-59.
- The New York Rangers have their own animations, in blue, red and white: the Statue of Liberty raises her torch over
  the harbor, it catches and blazes, and the light opens from it to show the card (goal, win), and a subway train tears
  past to reveal the Garden with `MSG` on it, then a yellow taxi drives across and brings in the card (power play,
  penalty kill), on a card with tricolor confetti and a tricolor line. Art in `art/animations/teams/rangers.py`.
  Build order: C1-58.
- The Nashville Predators have their own animations, in gold and navy: an original sabre-toothed cat asleep in a
  block of ice opens its eyes, the ice splits corner to corner, and it bursts out roaring before the pieces fall
  away (goal, win), and a big catfish flies onto the ice, splats, holds and slides off to the right (power play,
  penalty kill), on a card with faint blue dots and a dashed blue line. Art in `art/animations/teams/predators.py`.
  Build order: C1-56.
- The New Jersey Devils have their own animations, in red and white: a horned devil rises out of a burning floor,
  raises a pitchfork and slams it down, the ground splits and a wall of flame burns away to the card (goal, win), and
  the same devil winds up and cracks its thin, arrow-tipped tail before the tail crosses the panel up close (power
  play, penalty kill). Art in `art/animations/teams/devils.py`. Build order: C1-55.
- The Montreal Canadiens have their own animations, in red, white and blue: retired-number banners (9, 4, 10, 33, 29)
  unroll in the rafters, a silver championship set (24, '93, '79 and a plain cup) drops over them, and both part like
  curtains (goal, win), and three stripes slide in, each with `ALLEZ!`, then fly off (power play, penalty kill), on a
  card with tricolor confetti and a tricolor line. Art in `art/animations/teams/canadiens.py`. Build order: C1-54.
- The Minnesota Wild have their own animations, in green and wheat: an original wolf on a ridge lifts its head and
  howls at a big moon, the northern lights wake and sweep down the panel (goal, win), and green and red ribbons sweep
  in over a frozen lake, whirl into a spiral and open from the middle (power play, penalty kill), on a card with dark
  pines and a red and green stripe. Art in `art/animations/teams/wild.py`. Build order: C1-53.
- The Los Angeles Kings have their own animations, in silver and purple: a king on a far-off throne stands, raises a
  blazing scepter and slams it down, and cracks race forward until the screen shatters into the card (goal, win), and a
  jeweled crown turns once as it comes down, stops, and a glint sweeps the card open (power play, penalty kill), on a
  card with faint sparkles and a silver and purple line. Art in `art/animations/teams/kings.py`. Build order: C1-52.
- The Florida Panthers have their own animations, in red and gold: two gold eyes open deep in a dense swamp forest and blink, an
  original panther's head fades in, lunges at the screen and sails past below (goal, win), and a panther sitting at
  dusk raises a paw and swipes, three claw marks running from the top right to the bottom left and tearing open onto
  the card (power play, penalty kill), on a black card with faint blue dots and sawgrass. Art in
  `art/animations/teams/panthers.py`. Build order: C1-51.
- The Edmonton Oilers have their own animations: a pumpjack at sunset pumps faster until the well beside it blows, and
  the oil floods the panel and drains away (goal, win); a glob of oil flies at the screen, splats and runs off (power
  play, penalty kill). The card has orange letters with a blue outline, rising embers and a blue and orange wave Build order: C1-50.
- The Detroit Red Wings have their own animations, in red and white: a fan in a red jersey winds up and throws an
  original octopus, which drops onto the ice, splats, leaps at the screen, splats on it and slides down onto the card
  (goal, win), and the throw and a close-up of the octopus flying past (power play, penalty kill), on a card with faint
  confetti and a red and white line. Art in `art/animations/teams/redwings.py`. Build order: C1-49.
- The Dallas Stars have their own animations: the Texas flag waves and swirls into a green and silver star, which shoots
  a lap of the night sky with a comet tail, comes at the screen and bursts into small stars (goal, win), and shooting
  stars streak across before one big star drags the card in (power play, penalty kill), on a black card with green
  words edged in silver, faint floating stars and a comet along the bottom. Art in
  `art/animations/teams/stars.py`. Build order: C1-48.
- The Chicago Blackhawks have their own animations, in red and white: an original black hawk soars over the skyline
  under a red sky, turns head-on, tucks its wings, drops at the screen and tears three gashes onto the card (goal,
  win), and the Chicago flag waves until its stars lift off, whirl into one and open a star-shaped window (power
  play, penalty kill), on a black card with faint falling feathers and a red and white line. Art in
  `art/animations/teams/blackhawks.py`. Build order: C1-47.
- The Columbus Blue Jackets have their own animations, in blue and silver: an original field cannon rolls in, its fuse
  burns down, it swings round and fires, and the ball flies at us and smashes a burning hole onto the card (goal, win),
  and the barrel head-on flashes and its smoke blows apart (power play, penalty kill). Art in
  `art/animations/teams/bluejackets.py`. Build order: C1-45.
- Team animations play on game events (C1-40), in live games and replays: a goal, a win, a power play
  and a killed penalty, once each, on that game's board, following `--delay`. A game's events play in
  turn, an animating game keeps its board, and a new goal waits for the animation before entering the
  ticker. Nothing plays for the team playing against the favorite. A game that was off the boards plays
  what changed while it was away the first time it is back (a bigger power play, an eased penalty as a
  1-up, a goal), once. A replayed shootout game now ends with the winner's score. Decision in ADR 0085. Build
  order: C1-40.
- The Boston Bruins have their own animations, in gold and black: an original brown bear lumbers in among moonlit
  pines, rears up, roars and claws three gashes open onto the card (goal, win), and a bear's head lunges up, roars,
  and the view goes into its mouth (power play, penalty kill). Art in `art/animations/teams/bruins.py`.
  Build order: C1-42.
- The Buffalo Sabres have their own animations: an original buffalo stands side on in a snowy night, paws and snorts,
  turns its head to us, charges and crashes through the panel (goal, win), and two curved sabres cross with a clash and
  cut the panel into quarters that slide away (power play, penalty kill), on a card with blue letters, gold edges, faint
  blue snow and a snow line. Art in `art/animations/teams/sabres.py`. Build order: C1-43.
- The Anaheim Ducks have their own animations: an original masked duck on skates winds up, slap-shots a puck at the
  screen and cracks the glass, whose pieces fall away onto the card (goal, win), and five ducks cross a sunset in a V
  with the card showing in their wake (power play, penalty kill), in orange letters with a gold outline over a dashed
  orange line. A team can set the letter colors of two-line cards with `Team#two_line_colors`; no other team's
  frames change. Art in `art/animations/teams/ducks.py`. Build order: C1-41.
- The Pittsburgh Penguins have their own animations: an original penguin belly-slides across a dark rink, slides back
  larger and closer, then comes head-on until its ice spray swallows the panel (goal, win), and a small penguin zips
  across on a gold wake before the ice sweeps over (power play, penalty kill), on a black card with gold words and a
  tiny penguin sliding along the bottom. Art in `art/animations/teams/penguins.py`. Build order: C1-61.
- The Utah Mammoth have their own animations, in ice blue and black: a mammoth charges across a snowy ridge at dusk,
  another charges head on until the panel cracks and freezes over, and the ice slides off the card (goal, win), and a
  herd of three stampedes left to right ahead of an ice wipe (power play, penalty kill), with a small one trotting
  along the bottom of the card. Art in `art/animations/teams/mammoth.py`. Build order: C1-67.
- The New York Islanders have their own animations: an original old-time fisherman in a rain hat, white beard and
  yellow slicker hauls a fish out of a sunset sea, it flips on the deck then bounces at us until it sails past the
  camera (goal, win), and a sea-level lighthouse whose beam pans away, sweeps back as a glare and shrinks into the
  lamp (power play, penalty kill), on an orange card with a blue outline, stars and a rolling wave line. Art in
  `art/animations/teams/islanders.py`. Build order: C1-57.
- The Carolina Hurricanes have their own animations: storm-warning flags snapping in a rising gale on a dusk
  coast, then a red, white and black cyclone whose eye opens on the card (goal, win), and two hurricane-warning
  flags that unfurl, snap taut and rip into shards blown downwind (power play, penalty kill), on a red card with
  a silver outline, rain and sea oats. A team can ask for a longer reveal with `Team#uncover_frames`; only the
  Hurricanes' quick events use it (8 frames, not 4), so no other team's frames change. Art in
  `art/animations/teams/hurricanes.py`. Build order: C1-44.
- The San Jose Sharks have their own animations: a shark that swims across, turns back closer and then bites
  through the panel with teeth from the top and bottom (goal, win), and a 45-degree fin slice that ends in white
  water draining off the card (power play, penalty kill), on a teal card with rising bubbles and a patrolling
  fin. Art in `art/animations/teams/sharks.py`. Build order: C1-63.
- The Winnipeg Jets have their own animations: a fighter-jet flyby over a snowy prairie night that ends in a
  flash ring and white-out (goal, win), and a three-jet V formation with widening contrails (power play,
  penalty kill), on a blue card with drifting snow and a runway edge-light strip. Art in
  `art/animations/teams/jets.py`. Build order: C1-70.
- The Tampa Bay Lightning have their own animations: a storm over the bay ending in a strike on the
  water (goal, win), and a forking bolt from the top (power play, penalty kill), on a blue card with
  rain and waves. Art in `art/animations/teams/lightning.py`. Build order: C1-65.
- The Seattle Kraken have their own animations: a ship dragged under by tentacles with a foam wall
  that drains off the card (goal, win), and a red eye then six crossing tentacles that pull the dark
  cover down off the panel (power play, penalty kill), on an icy card with a red outline. Art in
  `art/animations/teams/kraken.py`. Build order: C1-62.
- The Calgary Flames have their own animations: a prairie night whose tower flame runs down and burns
  the panel (goal, win), and flames igniting from the left (power play, penalty kill), on a red and
  gold card. Art in `art/animations/teams/flames.py`. Build order: C1-46.
- `bin/play_animation` plays a team's animations on demand, with no game, for checking the art on the
  panels: `COL`, `COL goal`, `--loop`, `--all`, `--pause SECONDS`, `--serve PORT` for the fake
  panels, and `--preview PORT` to also serve what the real panels show. It plays through `GameDisplay#play`, labels each one in the terminal, and stops cleanly on
  Ctrl-C. `AnimationOverlay#clear` drops what is playing. See `docs/ANIMATIONS.md`. Build order: C1-72.

### Changed

- Hockey's rules are separate from the shared scoreboard, to make room for a second sport; the boards are unchanged. Hockey's
  state, board, bottom line, ticker text, event rules, reads and play-by-play are in `Scoreboard::NHL`
  (`lib/scoreboard/nhl/`), and the shared classes ask each game's `Sport` for them. `MainLoop` takes `feeds:`, and each
  feed is read on its own schedule and fails on its own; read lines in the log now end with its name, such as `(nhl)`.
  `GoalTicker` is now `Ticker`. Each layout is given the time, for a board with something that moves, and shared specs
  check what a sport must answer. A favorite's tied final, which hockey doesn't have, stays up as a win does.
  Decision in ADR 0159. Build order: C1-76.
- Every game, goal, team lookup and favorite now carries its sport, so a second sport can share team codes with the
  NHL: DAL at CHI in hockey and football are two games, with their own logos, colors, names, events and animations.
  Hockey is still the only sport, and its boards are unchanged. New: `Sport`, `NHL::SPORT`, `GameKey` and `Favorites`;
  `favorite:` arguments are now `favorites: {nhl: "COL"}`. Decision in ADR 0158. Build order: C1-75.
- The project is now called Scoreboard, not `nhl_scoreboard`: the Ruby module is `Scoreboard`, the library is in
  `lib/scoreboard/`, and the Pi's service, settings file, logs and log rotation are named `scoreboard`
  (`SCOREBOARD_ARGS` in `/etc/scoreboard.env`; `NHL_FAVORITE_TEAM` stays). On a Pi with the old service,
  `script/pi/provision` carries its settings, CPU and logs over and removes it. Steps in `docs/RENAME.md`.
  Decision in ADR 0157. Build order: C1-74.
- The Colorado Avalanche's animations are redrawn: a crack and one continuous slide that buries the panel (goal), an
  original yeti that drops onto the summit and roars the snow down (win), and a skier who stops hard and throws a wall
  of powder (power play, penalty kill). Each ends in textured snow that slides off the unchanged card. A team can pick
  its intro by event with `Team#intro_frames`; no other team's GIFs change. Art in `art/animations/teams/avalanche.py`.
  Build order: C1-73.
- The Avalanche animations are redrawn with their true colors: the old Pillow rounded and speckled
  them. The snow shapes in the intro differ slightly. Build order: C1-38.
- The art tool's only third-party package, Pillow, is pinned at 13.0.0 with file hashes in
  `art/animations/requirements.txt`, and runs from its own environment. Build order: C1-38.
- Code, comments and docs use the American spelling, color, everywhere, including names in the art
  tool such as `Colors`. Build order: C1-38.

### Fixed

- The boards keep drawing while the NHL is read (C1-26): reads run on their own thread, one at a
  time, so the goal ticker, the stat rotation and each board's dwell carry on, showing the last
  finished read. A read still running after 30 s is logged, and one past 300 s is stopped and
  retried. Fixes the short board holds in #46. Decision in ADR 0062. Build order: C1-26.

### Added

- Playing a team animation on a board (C1-39): the 64×32 GIF covers that board's scoreboard and the
  rows under it, plays once on the loop clock and gives the scoreboard back, while the other boards
  and the goal ticker carry on. A missing or broken file is logged once and skipped.
  `bin/fake_panels --animation COL:goal` previews one. Nothing triggers one during a game yet. GIFs
  are read in pure Ruby (ADR 0084). Build order: C1-39.
- Default animations (C1-38): every team without its own art has goal, win, power play and penalty
  kill GIFs, a wipe in its color from `TeamColors`, in `assets/animations/`. A team's own file in
  `art/animations/teams/` now replaces the default with no change elsewhere, and
  `art/animations/render.py --sheet` draws every team's cards on one page. Decision in ADR 0083.
  Build order: C1-38.
- Team animations (C1-37): an art kit in `art/animations/` and the Avalanche's goal, win, power play
  and penalty kill GIFs in `assets/animations/`. The scoreboard doesn't play them yet. See
  `docs/ANIMATIONS.md` and ADR 0082. Issues labelled `needs-brief` are no longer listed as ready, and
  `/brief` finds them, asks the maintainer, rewrites each with the answers and removes the label.
  Build order: C1-37.
- A guide to reaching the Pi from anywhere with Tailscale (C1-35), in `docs/PI_REMOTE.md`: install,
  MagicDNS, SSH, two-factor, what Tailscale can see, the free plan, the self-hosted options, and why
  not to forward port 22 or the preview port. `script/pi/provision --tailscale` installs the package
  and prints the sign-in command; it never takes an auth key. Decision in ADR 0077. Build order:
  C1-35.

- A preview of the boards from another device (C1-34): `--preview PORT` on `bin/scoreboard`,
  `bin/replay_night --hardware` and `script/pi/provision` serves the frames the panels show to a
  browser, with the delay, ticker and rotation. Frames are copied and encoded only while a viewer is
  connected, at most `--preview-fps` (default 4) a second, off the render loop. It binds 127.0.0.1
  unless `--preview-bind ADDR` says otherwise, has no authentication (trusted home network only), and
  a busy port or dropped browser is logged once and never stops the boards. Without `--preview`
  nothing listens. Decision in ADR 0076. Build order: C1-34.

- A wall of panels (C1-28): `bin/scoreboard`, `bin/replay_night --hardware` and `script/pi/provision`
  take `--led-rows`, `--led-cols`, `--led-chain`, `--led-parallel` and `--led-pixel-mapper`, so 16
  panels in 4×4 show 16 boards without code changes. The canvas size now follows the parallel chains
  and the pixel mapper, an invalid mapper is rejected, and `bin/scoreboard --check` prints the layout.
  `docs/HARDWARE.md` has the wiring. Decision in ADR 0066. Build order: C1-28.
- A goal sound through a USB speaker (C1-30): `--goal-sound FILE` and `--sound-card NAME` on
  `bin/scoreboard`, `bin/replay_night --hardware` and `script/pi/provision` play the file with
  `aplay` in the background as each goal's animation starts (or, with none, as it starts on the
  ticker), once per goal and in step with `--delay`. A missing card or file, or a failing `aplay`, is logged once and the boards carry on.
  Without `--goal-sound` nothing changes. `docs/HARDWARE.md` gains a Sound section. Decision in ADR
  0070. Build order: C1-30.

- Power plays, empty nets and short-handed play in the bottom band (C1-27): while a game isn't at
  five-on-five, its part of the band shows `PP` or `EN` under the team concerned and the strength,
  as `away-home` skaters such as `4v5`, in place of its team stats, which resume at the next one afterwards. A goal still
  takes the whole row's band, and three-on-three with both goalies in is left as normal overtime.
  `GameState` gains `situation`, filled from `sports_ingest` live and from each play's
  `situationCode` by `PlayByPlay`; older recordings still load. Decision in ADR 0063. Build order:
  C1-27.

- Rotating team stats in the bottom band (C1-25): while no goal is ticking, each board's band moves
  through `SOG`, `HITS`, `BLK`, `FO%`, `GV`, `TK`, `PIM` and `PP`, every 5 seconds (`--stat-seconds`,
  also on `script/pi/provision`). Each game keeps its own place, so taking turns on a board doesn't
  limit which stats it shows. A goal takes the band, and the rotation resumes at the next stat.
  Live games read them through `sports_ingest` (pin moved to `4c9d6de`); `PlayByPlay` counts all but
  power plays. `GameState` teams gain the fields, and older recordings still load. Decision in ADR
  0060. Build order: C1-25.

- Code owner approval on `main` (C1-24): `docs/BOT_ACCOUNT.md` describes the ruleset that makes
  @BryceARich's approval and the two CI checks required to merge, with an admin bypass for pull
  requests, and `.github/rulesets/main.json` is the file to import. The maintainer creates it in the
  repo settings. Decision in ADR 0057. Build order: C1-24.

- Shots on goal in the bottom band (C1-22): while no goal is ticking in a row, the band under each
  board shows the away team's shots on the left, `SOG`, and the home team's on the right. A goal takes
  the band as before. It is empty before a game, in a shootout, and for recordings without shots.
  `GameState` teams gain `shots`, filled from `sports_ingest` live and counted from the plays by
  `PlayByPlay`. The README suggests `--step 10` for watching them in a replay. Decision in ADR 0054.
  Build order: C1-22.

- Screenshot step for UI tickets (C1-19): `/work_issue` now renders the fake canvas to a PNG in the
  session's scratch folder, shows it in the session, and offers another at wrap-up, for tickets that
  change what the boards show. Nothing it renders is committed. `bin/replay_night --png` takes
  `--scale N`, so a frame from a recording is big enough to read. Build order: C1-19.

### Changed

- Score order (C1-23): boards draw the score as `away-home`, so each number is on the same side as
  its team's logo and shots on goal. It was `home-away`. Nothing else moves. Build order: C1-23.

- Favorite's final game (C1-15): when the favorite team's game goes final, `MainLoop` keeps it on
  its board after a win, with no refresh, and drops it at once after a loss. Other final games still
  leave after one dwell (ADR 0029). `GamePicker` is unchanged; it already keeps the favorite on the
  first board. Decision recorded in ADR 0039. Build order: C1-15.

- Duplicated code consolidated (C1-16), with no change in behaviour or frame output. The groups:
  `bin/replay_night`'s `BrowserDisplay` is now `ServedDisplay`, which also retries a frame that fails
  to encode once, then skips it (so `bin/fake_panels --live` gets that retry too); the grid from
  `--boards`/`--columns` and its fit check are `BoardGrid.from_options`, `#fit!` and `#fits?`, used by
  `bin/scoreboard`, `bin/fake_panels` and `bin/replay_night`; the layout, ticker and display wired from
  a font are `GameDisplay.for_font`; `GoalTicker#draw` and `#draw_once` share one paint step; and the
  color-channel check is `ColorCheck`, shared by `Canvas` and `FakeCanvas`; the pixel-by-pixel
  blackout of a board or a band is `Blackout.rect`; the centring of the `FINAL` and `SO` text
  is `ScoreboardLayout#centred_column`; and `bin/replay_night`'s two timers share one `stopwatch`. The tri-code tables
  (`TeamLogos`, `TeamNames`, `TeamColors`) and the `sports_ingest` wiring in the two bins stay as they
  are: each changes for its own reason, or must not move into `lib/`. Build order: C1-16.

### Fixed

- Final overtime label (C1-29): a finished overtime game's `OT` is centred in the gap between the
  logos, like a shootout's `SO`, instead of starting at the clock's column. Live clocks and games
  decided in regulation are unchanged. Build order: C1-29.

- Home logo on the right (C1-20): `ScoreboardLayout` drew the home team's logo on the left and the
  away team's on the right, so every board read backwards. The slots are swapped on every board
  (score, names and goal ticker are unchanged). Build order: C1-20.

- Final labels (C1-21): on a finished game, `FINAL` is centred on the board, and a finished
  shootout's `SO` is centred in the gap between the logos. A live shootout's `SO` on the period
  line is centred on the board too. `OT` and the other labels keep their positions. Build order: C1-21.

- Goal ticker on the panels (C1-18): the first goal on the real panels crashed `bin/replay_night
  --hardware` with `NoMethodError` in `GoalTicker#gap_width`, which asked the font for a glyph, a
  method only the Mac's `BdfFont` has. Both fonts now answer `character_width(codepoint)`; `Font`
  reads it from librgbmatrix's `character_width_font`. A parity spec checks the two fonts answer the
  same methods. Build order: C1-18.

- Preview server survives a dropped connection (C1-14): `PreviewServer#serve` used to end on the
  first client that broke its connection mid-response (`Errno::EPIPE`), which killed the preview
  thread in `bin/fake_panels --serve` and left the page frozen until a restart. It now logs the
  error to standard error, closes that client and keeps accepting. Build order: C1-14.

- Goal ticker scrolls (C1-10): `MainLoop` keeps a scroll clock and draws the goal ticker one column
  every 0.1 s (`SCROLL_SECONDS`), the way `bin/fake_panels --demo ticker` does, so `bin/scoreboard` and
  `bin/replay_night` show the latest goal sliding across each row's band. Before, the step was never
  advanced, so the text stayed off the edge. Reads and rotation keep their own times (ADR 0025).
  `FakeCanvas#to_png` now appends whole rows instead of bytes, so a frame at the browser's scale is
  about ten times faster, with the same PNG bytes. `bin/replay_night --serve` retries a frame that
  fails to encode (`Zlib::DataError`, seen once on the preview thread) and skips it if the retry
  fails, so the preview keeps going. Build order: C1-10.

### Added

- Pi service (C1-07): `script/pi/provision --font FONT` sets up Ruby and the gems, builds librgbmatrix
  at its pinned commit if it isn't installed, and installs and enables `deploy/nhl-scoreboard.service`,
  a systemd unit that starts `bin/scoreboard` on boot and restarts it after a crash. Its settings
  (`--favorite`, `--boards`, `--columns`, `--dwell`, `--delay`, `--refresh-limit`, `--isolcpus`) are kept in
  `/etc/nhl-scoreboard.env`, so a change is an edit and a restart; `--isolcpus` pins the service to a
  CPU kept off the scheduler. Logs go to `/var/log/nhl-scoreboard/scoreboard.log`, rotated daily by
  `deploy/nhl-scoreboard.logrotate`. `bin/scoreboard --refresh-limit HZ` caps the panels' refresh rate.
  See `docs/PI_SERVICE.md` and ADR 0008. Build order: C1-07.
- Pi setup guide (C1-17): `docs/PI_SETUP.md` covers flashing Raspberry Pi OS Lite (64-bit) headless
  with Imager, SSH from a Mac, running `bin/setup` in `tmux`, and reaching a Pi-side `--serve`
  preview through an SSH tunnel, since the preview server listens on `127.0.0.1` only. It warns that
  old Raspbian images can't build the project's Ruby. `docs/HARDWARE.md` gains a Power section on
  the Pi's supply and `vcgencmd get_throttled`. The Pi block moves out of `docs/RESUME.md`. Build
  order: C1-17.

- Game state `OVER` (C1-13): a finished game whose NHL state code is `OVER` (game 2026020403) now
  reads as final, so it shows `FINAL` on the boards and leaves the live rotation. The `sports_ingest`
  pin moves to `8b5d905` (BryceARich/sports_ingest#122, fixing #121), which maps `OVER` to `:final`;
  before, the gem read it as `:unknown`. Specs use a synthetic fixture (`spec/fixtures/over_game.json`).
  Build order: C1-13.

- Delay (C1-12): `bin/scoreboard --delay SECONDS` and `bin/replay_night --delay SECONDS` hold the
  boards back from the feed, so they line up with a TV broadcast that runs behind. `DelayedGames`
  keeps each read with its collection time, and `MainLoop` shows the newest read at least `delay`
  seconds old, so the score, clock and goal ticker move together; the default 0 keeps the current
  behaviour (ADR 0030). `bin/replay_night --png` shows the frame a delayed board would show.
  `bin/fake_panels --live --delay SECONDS` does the same on the fake panels. Build order: C1-12.
- Goal ticker text (C1-10): each goal scrolls as "Goal (TRI) scorer clock Pn". A goal by the
  favorite team (`--favorite`, `NHL_FAVORITE_TEAM`) scrolls as "{Team name} GOAL!!!", for example
  "AVALANCHE GOAL!!! scorer clock Pn" (`TeamNames`). `GoalTicker` takes `favorite:`.
- Goal queue (C1-10): each goal scrolls once across its row's band, in its team's color, then is
  dropped. Each follows the one before it: it enters once that goal's text has passed the right edge
  and a space's width has gone by (`GoalTicker#advance`, `#gap_width`). A game's goals already there when it
  first shows are history and don't scroll; `GameDisplay` takes `scroll_history:` to replay them (the
  ticker demo does). `GoalTicker#span` and `#draw_once` draw one scroll.
- Replay length (C1-10): `bin/replay_night --serve` plays each layout for the whole night by default;
  `--hold SECONDS` now limits it.
- Replay start (C1-10): `bin/replay_night --from-period 2` starts the night when the favorite's game
  reaches that period (`NightReplay#seconds_into_period`). It needs `--serve` and a favorite.
- Live fake panels (C1-11): `bin/fake_panels --live` (with `--panels` and `--columns`, as `replay_night`) runs the main loop on today's games from the NHL on the fake panels, in the browser at `--serve`. `LiveGames` turns each game into a state with its goals and scorers, so the display and goal ticker can draw them; `ServedDisplay` publishes each frame to the page.
- Fix (C1-11): live games crashed the display (`GameScore` has no goals, which the goal ticker reads since C1-10). `LiveGames` adds them, for `bin/scoreboard` too. The poll rule uses the game's phase, since `PollInterval.for` takes only a `GameScore`.
- Follow today's games (C1-11): `DayScores` asks `sports_ingest` for the games of the local
  calendar day on every read, so the loop rolls over at local midnight. `MainLoop` keeps a final
  game on the boards for one dwell after it is first seen final, then drops it from the rotation,
  and blanks the boards when no game is left to show, instead of keeping the last frame. A game
  that starts mid-run joins on the next read. `GameState#final?` is new. The night replay now drops
  finished games after one dwell too (ADR 0029). Build order: C1-11.
- Board grid (C1-06): `BoardGrid` places boards on a grid of any size, with
  `columns` to a row, and each row of boards gets its own goal ticker under it, sized to that row
  (ADR 0007, which supersedes ADR 0006's band across the whole canvas). `ScoreboardLayout#draw`
  takes `y:`, and `GoalTicker#draw` takes a band's rectangle. `bin/scoreboard --boards N --columns N`
  lays out a grid other than the panels' full one. Build order: C1-06.
- Goal ticker (C1-05): `GoalTicker` scrolls the latest goal across a band under the boards (rows
  24 to 31, the full canvas width) in the scoring team's color (`TeamColors`, one primary color
  per team), so the text can slide from one board to the next (ADR 0006). Each board is 64 × 24
  for its scoreboard; `ScoreboardLayout#draw` takes `x:` for the board's column. `GameDisplay#show`
  takes a list of states, one board each, and `step:` and `ticker:`. `bin/fake_panels --demo ticker`
  shows games with the ticker across the boards.
- Main loop (C1-06): `GamePicker` puts the favorite team's game on the first board while it plays today
  (`--favorite`, or `NHL_FAVORITE_TEAM`), and rotates the other games through the remaining boards
  for `--dwell` seconds, live ones first. The board count comes from the matrix width, so it
  follows the panels. With no more games than boards, nothing rotates, and no two boards show the
  same game. `MainLoop` reads the day's games through `sports_ingest` with the gem's poll interval,
  keeps the last games on the panels when a read fails, and `bin/scoreboard` runs it on the panels.
  `sports_ingest` is a git gem pinned to a commit (ADR 0007, both). Build order: C1-06.
- Hardware replay (C1-09): `bin/replay_night --hardware` plays the night on the real panels, one layout sized to
  them, as `bin/scoreboard` does. Not run on a Pi yet.
- Real-game replay (C1-09): `bin/fetch_night DATE DIR` saves a day's final games as play-by-play JSON
  through `sports_ingest`, outside the repo. `bin/replay_night --pace events` steps each game one play
  at a time, `--step` seconds apart (default 1). `PlayByPlay` takes `pace:` and `step:`.
- Night replay (C1-09): `NightReplay` plays several recorded games on one clock, each starting at its
  recorded time and holding its final state after its last read. `bin/replay_night` runs a night
  through the main loop on the fake panels. `--panels` (boards) and `--columns` (boards per row) take
  lists, and each layout that fits is a variation. `PlayByPlay` takes a `start:` time, and
  `GameState#live?` tells the game picker which games are under way. See ADR 0019 (night).
- Backfill (C1-09): `PlayByPlay` turns a finished game's play-by-play into a state a second, with the
  clock interpolated between plays, so a past game can be replayed. See ADR 0019 (backfill).
- Replay (C1-09): `GameRecording` reads and writes a game's reads as JSON Lines, each state with
  its read time; `GameSequence.replay` plays them one frame a second, each showing the newest read
  at or before that second. `bin/fake_panels --state RECORDING --demo replay` plays one in the
  browser. `GameState#as_hash` writes a state back out. See ADR 0019. The recorder doesn't yet read
  from `sports_ingest`; that waits on the gem decision in #19.
- Scoreboard layout (C1-04): `ScoreboardLayout` draws the left 64 columns from a game's live
  state, with the home and away logos, the period, the clock and the score at the old
  `led_scoreboard.py` positions. It reads the game by its methods, so no new gem is needed; see ADR
  0005. `TeamLogos` maps each of the 32 current teams' tri-codes to its logo.
  `GameState` is one game's state (teams, scores, period, clock, goals), read from JSON.
  `GameDisplay` shows any state on a matrix, and `GameSequence` plays a state out over time
  (`countdown`, `cycle_home_logos`). `bin/fake_panels --state FILE --demo NAME` drives them, with
  `assets/demo_game.json` as the default state.
- Team logos (C1-03): `PpmImage` reads and writes binary PPM (P6) in pure Ruby, with `resize_box`
  and `draw`; `LogoLibrary` loads `assets/logos/`, the 32 NHL_Apps logos pre-sized to 20×20 by
  `script/import_logos`, plus `kraken` and `mammoth` (34 in all, with `wings` dropped as a duplicate of `redwings`). `bin/fake_panels --logo avalanche` drew one on the Mac (`--state` since C1-04).
  See ADR 0004.
- Fake canvas for the Mac: `FakeMatrix` and `FakeCanvas` with the same methods as `Matrix` and
  `Canvas`, drawing in memory. `FakeCanvas` shows a frame as terminal cells, one per LED, or a PNG
  with a grid, and `BdfFont` and `PngEncoder` are pure Ruby, so no librgbmatrix is needed.
  `PreviewServer` serves the frame to a browser window, with no gems. `bin/fake_panels` runs it,
  with `--frame scoreboard` for the old layout and a clock that counts down (`--demo countdown` since C1-04). See
  ADR 0003 (C1-02).
- FFI binding to librgbmatrix's C API: `Matrix` (open, canvas, offscreen canvas, swap on vsync),
  `Canvas` (set pixel, fill, clear, draw text), `Font` (BDF), and `MatrixSettings` with the
  RESUME defaults (32 rows, 4 × 32 columns, `regular` mapping, GPIO slowdown 2). Plus
  `bin/hello_panels` for the panel check. See ADR 0002 (C1-01).
- Docs and conventions scaffold: README, `CLAUDE.md`, `docs/RESUME.md` (with hardware setup),
  `docs/ARCHITECTURE.md`, `docs/adr/`, and issue and PR templates (C1-00).
- Licensed-data guard from `sports_ingest`, as a pre-commit hook, with its spec and
  `bin/setup`. Its CI check is a separate issue, #9 (C1-00).
- Claude contributes as BryceAIRich: rules in `CLAUDE.md`, setup in `docs/BOT_ACCOUNT.md` (C1-00).
- `/spawn_unblocked` and `/work_issue` commands with `script/claude/` helpers, adapted from
  `sports_ingest`, for C1 issues only, checking blockers in other repos too (tooling).
- CI workflow (`.github/workflows/ci.yml`): the licensed-data guard over tracked files and every
  commit in a pull request, and specs and `standardrb` on Ubuntu ARM64 with the Ruby from
  `.ruby-version`, on pull requests and on `main` (C1-08).
