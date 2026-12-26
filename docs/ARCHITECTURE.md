# Architecture

How the scoreboard is put together. Decisions are in [`adr/`](adr/README.md).

> When code lands and differs from this page, update it in the same PR.

## Data flow

```mermaid
flowchart LR
    ingest["sports_ingest<br/>scores, live state, plays,<br/>poll interval, cache"] --> feeds["A feed for each sport (C1-76)"]
    feeds --> loop["Main loop (C1-06)<br/>game picker, polling,<br/>offline tolerance"]
    loop --> layout["Each sport's board layout (C1-04)<br/>Ticker (C1-05)"]
    logos["PPM logos (C1-03)"] --> layout
    layout --> canvas{{"Canvas interface"}}
    canvas --> real["Matrix canvas (C1-01)<br/>FFI to librgbmatrix, on the Pi"]
    canvas --> fake["Fake canvas (C1-02)<br/>terminal cells, PNG and a browser page, on the Mac"]
```

| Layer | Responsibility | Must not |
|---|---|---|
| **sports_ingest** | Fetch, parse and cache NHL data (its [repo](https://github.com/BryceARich/sports_ingest)) | — |
| **Main loop** | Choose the game, poll at an adaptive rate, survive network loss | Draw pixels, or wait for a read |
| **Layout and ticker** | Turn game state into draw calls | Fetch data, or know which canvas it has |
| **Canvas** | Set pixel, fill, draw text in a BDF font, swap on vsync | Know about any sport |
| **Assets** | Read P6 PPM logos, pre-sized to 20×20 | Need a native image library |

## Sports

The loop, grid, rotation, delay, ticker, animation player, preview and replay clock are shared and don't
know any sport. Each game answers `sport`, and they ask that `Sport` for its teams, board layout, bottom line,
ticker text, event rules and play-by-play conversion. Each sport's games come from its own `Feed`, read on its own
schedule, so one going down leaves the others live. What a game must answer is listed on `Sport`, and
`spec/support/a_sport.rb` checks it for every sport. Hockey is in `lib/scoreboard/nhl/` and football in
`lib/scoreboard/nfl/`; `--sports` picks one or both. Football has no replay yet
([ADR 0159](adr/0159-each-sport-supplies-its-own-parts.md)).

## Display

Boards sit on a grid of any size, `columns` to a row, filled row by row (`BoardGrid`, ADR 0007). A
board is 64×24: its scoreboard (logos, period, clock and score) takes rows 0 to 23 of its
rectangle. Each row of boards is 32 rows tall, with its own goal ticker in the 8 rows under its
boards, sized to the boards in that row. The grid's size comes from the panels or from configuration,
and a row's ticker only shows that row's games. A wall's canvas size comes from the matrix settings
after the pixel mapper (`PixelMapper`, [ADR 0066](adr/0066-size-the-canvas-from-the-pixel-mapper.md)).
While a row has no goal ticking, each board's part of the band shows one of that game's team stats,
moving each game to its next stat every few seconds (`StatsLine` and `StatRotation`, ADRs
[0054](adr/0054-shots-on-goal-in-the-idle-band.md) and
[0060](adr/0060-rotate-team-stats-in-the-idle-band.md)). A game with a power play, short-handed play or an empty
net shows that in its part instead (`SituationLine`, [ADR 0063](adr/0063-situations-in-the-idle-band.md)). Panels and matrix options are in
[`HARDWARE.md`](HARDWARE.md).

## What exists now

| Path | Contents |
|---|---|
| `script/licensed-data-guard`, `script/lib/`, `.githooks/` | Licensed-data guard and its pre-commit hook |
| `.claude/commands/`, `script/claude/` | `/spawn_unblocked`, `/work_issue` and their helpers |
| `spec/` | RSpec specs |
| `bin/setup` | Ruby, gems and hook |
| `bin/hello_panels` | Draws "hello" on the panels (C1-01) |
| `bin/fake_panels` | Draws "hello" or the scoreboard frame on the fake canvas: terminal, PNG, or a browser page with `--serve` (C1-02) |
| `lib/scoreboard/nhl/scoreboard_layout.rb`, `team_logos.rb` | `ScoreboardLayout` draws one 64-column board from a game's state by its methods ([ADR 0005](adr/0005-layout-reads-game-state-by-duck-type.md)); `TeamLogos` maps tri-codes to logos (C1-04) |
| `lib/scoreboard/nhl/game_state.rb`, `lib/scoreboard/game_display.rb`, `game_sequence.rb` | `GameState` (JSON in, same readers as `GameScore`), `GameDisplay` (shows one or more states on a matrix, one board each), `GameSequence` (demos that play a state out: `countdown`, `cycle_home_logos`) (C1-04) |
| `lib/scoreboard/sound_player.rb`, `event_sounds.rb`, `art/sounds/` | `EventSounds` picks the WAV for an event as its animation starts; `SoundPlayer` runs `aplay`, one sound at a time, keeping a favorite's ([ADR 0188](adr/0188-play-one-sound-per-animation-event-and-keep-the-favorites.md)) |
| `lib/scoreboard/ticker.rb`, `nhl/goal_text.rb`, `nhl/team_colors.rb` | `Ticker` scrolls the latest goal across a band under a row of boards, in the scoring team's color ([ADR 0007](adr/0007-board-grid-and-row-tickers.md), superseding [ADR 0006](adr/0006-ticker-band-below-the-boards.md)); `BoardGrid` places each board and row band on any grid (ADR 0007); `TeamColors` maps tri-codes to colors (C1-05); `SoundPlayer` plays a sound file through `aplay` as each goal starts on its band (C1-30, [ADR 0070](adr/0070-goal-sound-through-usb-and-aplay.md)) |
| `lib/scoreboard/nhl/live_games.rb`, `lib/scoreboard/served_display.rb`, `bin/fake_panels --live` | `LiveGames` turns the day's scores into states with goals and scorers for the display; `ServedDisplay` draws the main loop on the fake panels (`--live`, `bin/replay_night --serve`) and publishes each frame to the browser (C1-11) |
| `lib/scoreboard/game_picker.rb`, `main_loop.rb`, `day_scores.rb`, `bin/scoreboard` | `GamePicker` chooses the games for every board (the favorite on the first board, live games preferred on the rest, no game on two boards; the board count comes from the grid); `MainLoop` shows the games of its feeds, drops a final game after one dwell, and blanks the boards with no games; `DayScores` reads the local day's games; `BackgroundReader` runs each read on its own thread so the boards keep drawing (C1-26, [ADR 0062](adr/0062-read-the-nhl-on-a-separate-thread.md)); `DelayedGames` holds each read back by `--delay` seconds so the boards can line up with a delayed TV feed; `bin/scoreboard` runs it on the panels (C1-06, C1-11, C1-12, ADRs 0007, 0029 and 0030) |
| `lib/scoreboard/nhl/stats_line.rb`, `nhl/team_stat.rb`, `stat_rotation.rb` | `TeamStat` lists the stats; `StatsLine` draws one in an idle band, away left and home right; `StatRotation` keeps each game's place in the rotation ([ADR 0060](adr/0060-rotate-team-stats-in-the-idle-band.md)) (C1-22, C1-25) |
| `lib/scoreboard/live_preview.rb`, `mirrored_matrix.rb`, `mirrored_canvas.rb`, `preview_server.rb` | `LivePreview` serves the frames the panels show to a browser; `MirroredMatrix` and `MirroredCanvas` copy each swapped frame onto a shadow canvas only while a viewer watches, and a low-priority thread encodes it; `PreviewServer#watched?` says whether anyone is looking; bound to 127.0.0.1 unless `--preview-bind` says otherwise (C1-34, [ADR 0076](adr/0076-publish-swapped-frames-to-the-preview.md)) |
| `lib/scoreboard/nhl/situation_line.rb`, `nhl/bottom_line.rb`, `band_line.rb` | `SituationLine` draws a board's power play or empty net in place of its stats, from `GameState#situation`; `BandLine` is the layout it shares with `StatsLine` ([ADR 0063](adr/0063-situations-in-the-idle-band.md)) (C1-27) |
| `lib/scoreboard/game_recording.rb` | `GameRecording`: a game's reads as JSON Lines with their times, read back for replay; `GameSequence.replay` plays them one frame a second ([ADR 0019](adr/0019-replay-recordings-one-frame-a-second.md)) (C1-09) |
| `lib/scoreboard/night_replay.rb`, `bin/replay_night` | `NightReplay` plays a night of recorded games on one clock, through the main loop's picker and grid, on the fake panels ([ADR 0019 (night)](adr/0019-night-replay-through-the-main-loop.md)) (C1-09) |
| `lib/scoreboard/nhl/play_by_play.rb` | `PlayByPlay` turns one finished game's play-by-play into a state a second, with the clock interpolated between plays ([ADR 0019 (backfill)](adr/0019-backfill-recordings-from-play-by-play.md)) (C1-09) |
| `lib/scoreboard/sport.rb`, `game_key.rb`, `favorites.rb` | `Sport` holds one sport's teams and parts, and every game answers `sport`; `GameKey` is a game's identity across reads (sport and both codes); `Favorites` is the favorite team per sport ([ADR 0158](adr/0158-a-team-code-belongs-to-a-sport.md)) (C1-75) |
| `lib/scoreboard/nhl.rb`, `nhl/` | Everything that is hockey's own; `NHL::SPORT` puts the parts together and `NHL.feed` reads today's games through `sports_ingest` ([ADR 0159](adr/0159-each-sport-supplies-its-own-parts.md)) (C1-76) |
| `lib/scoreboard/feed.rb`, `feed_reader.rb` | `Feed` is one sport's games and how often to read them; `FeedReader` reads one with adaptive polling, keeps the last games when a read fails, and holds them back by the delay (C1-76) |
| `lib/scoreboard/board_shape.rb`, `board_layout.rb`, `bottom_line.rb` | The sizes every board shares; `BoardLayout` and `BottomLine` draw each game with its own sport's layout and line (C1-76) |
| `assets/logos/` | 34 team logos, 20×20 PPM, made by `script/import_logos` ([ADR 0004](adr/0004-ppm-logos-presized.md)) (C1-03) |
| `lib/scoreboard/nfl.rb`, `nfl/game_state.rb`, `nfl/scoreboard_layout.rb`, `nfl/bottom_line.rb`, `logo_slot.rb` | `NFL::SPORT` and `NFL.feed` (today's games from the week, [ADR 0161](adr/0161-follow-todays-nfl-games-from-the-week.md)); the board with timeouts under each logo, and down and distance below; `LogoSlot` is every sport's logo or placeholder (C1-78) |
| `lib/scoreboard/nfl/field_position_bar.rb` | `NFL::FieldPositionBar` draws the yards to go in a board's top row, pulsing inside the 20 ([ADR 0162](adr/0162-pulse-the-red-zone-one-color-at-a-time.md)); `NFL::ScoreboardLayout` draws it while a team has the ball (C1-79) |
| `lib/scoreboard/nfl/live_games.rb`, `event.rb`, `event_text.rb`, `event_rules.rb` | `NFL::LiveGames` adds each game's scores and turnovers to its state from the plays ([ADR 0164](adr/0164-read-nfl-plays-when-something-may-have-happened.md)); `EventText` words them for the ticker and `EventRules` names their animations (C1-81) |
| `assets/logos/nfl/`, `lib/scoreboard/nfl/team_logos.rb` | 32 NFL logos, 20×20 PPM, made by `art/logos/nfl.py` ([ADR 0160](adr/0160-scale-the-nfl-logos-from-their-images.md)); `NFL::TeamLogos` maps tri-codes to them (C1-77) |
| `lib/scoreboard/` | `Matrix`, `Canvas`, `Font`, `MatrixSettings` (C1-01); `native.rb` and `native/` are the only C binding ([ADR 0002](adr/0002-ffi-to-librgbmatrix.md)) |
| `lib/scoreboard/pixel_mapper.rb`, `matrix_flags.rb` | `PixelMapper` checks `--led-pixel-mapper` and sizes the canvas as librgbmatrix will; `MatrixFlags` is the `--led-*` options the scripts share ([ADR 0066](adr/0066-size-the-canvas-from-the-pixel-mapper.md)) (C1-28) |
| `lib/scoreboard/` (fake) | `FakeMatrix`, `FakeCanvas`, `BdfFont`, `PngEncoder`, `PreviewServer`, and `ColorCheck` and `Blackout` (shared with the real canvas): pure Ruby, no C ([ADR 0003](adr/0003-pure-ruby-fake-canvas.md)) (C1-02) |
| `lib/scoreboard/gif_image.rb`, `lzw_decoder.rb`, `animation_library.rb`, `animation_overlay.rb` | `GifImage` reads a GIF in pure Ruby ([ADR 0084](adr/0084-read-gif-animations-in-pure-ruby.md)); `AnimationLibrary` finds a team's files; `AnimationOverlay` plays one over a board for `GameDisplay`, and `MainLoop` wakes for its frames (C1-39) |
| `lib/scoreboard/game_events.rb`, `nhl/event_rules.rb`, `team_animations.rb` | `GameEvents` finds what to play between reads, with the rules every sport shares; hockey's `EventRules` find goals, wins, power plays and penalty kills; `TeamAnimations` plays them and keeps an animating game on its board ([ADR 0085](adr/0085-trigger-team-animations-from-changes-between-reads.md)) (C1-40) |
| `art/animations/`, `assets/animations/` | The Python art tool and the team GIFs it writes ([ANIMATIONS](ANIMATIONS.md), [ADR 0082](adr/0082-draw-animations-with-a-python-art-tool.md)) (C1-37, C1-38) |
| `.github/` | Issue and PR templates; `workflows/ci.yml` (licensed-data guard, specs and lint) |

App paths are added here by the issues that create them.
