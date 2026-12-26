# Architecture decision records

Each file records one decision that had real alternatives: the context, what we chose, what we
didn't, and what follows.

1. Copy [`0000-template.md`](0000-template.md) to `NNNN-short-title.md`, where `NNNN` is the issue
   number padded to four digits, not the next free number. Two ADRs from one issue share a number;
   the slug keeps them apart, so link to the file.
2. Start with status **Proposed**; change it to **Accepted** when the PR merges.
3. Add a row below.
4. A ticket that defers a decision to another ticket adds a row here as **Open**, naming the ticket
   that owns it, and closes it with a link to the ADR that decides it.
5. Never rewrite an accepted decision. Write a new ADR and mark the old one
   **Superseded by [NNNN](NNNN-title.md)**.

| # | Decision | Status |
|---|---|---|
| [0001](0001-licensed-data-guard.md) | Copy the licensed-data guard from `sports_ingest` | Proposed |
| [0001](0001-small-docs-layout.md) | Keep docs small, with the README as an index | Proposed |
| [0002](0002-ffi-to-librgbmatrix.md) | Bind librgbmatrix with Ruby FFI, loaded at runtime | Proposed |
| [0003](0003-pure-ruby-fake-canvas.md) | Draw the Mac preview in pure Ruby, with no new gems | Proposed |
| [0004](0004-ppm-logos-presized.md) | Pre-size the team logos to 20×20 and read P6 PPM in pure Ruby | Proposed |
| [0005](0005-layout-reads-game-state-by-duck-type.md) | Draw the scoreboard from the game state by its methods, without the sports_ingest gem | Proposed |
| [0006](0006-ticker-band-below-the-boards.md) | Put the goal ticker in a band below the boards, across the whole canvas | Superseded by [0007](0007-board-grid-and-row-tickers.md) |
| [0007](0007-board-grid-and-row-tickers.md) | Lay boards out on a grid of any size, with each row of boards owning its own goal ticker | Proposed |
| [0007](0007-sports-ingest-as-git-gem.md) | Read the NHL through sports_ingest, from its git repo and pinned to a commit | Proposed |
| [0007](0007-main-loop-picker-and-offline-reads.md) | Pick the favorite team's live game first, then rotate; keep the last games when reads fail | Proposed |
| [0019](0019-replay-recordings-one-frame-a-second.md) | Store a game recording as JSON Lines of timed states, and replay one frame a second | Proposed |
| [0019](0019-night-replay-through-the-main-loop.md) | Play a night of recorded games through the main loop on one clock, with the boards and columns as inputs | Proposed |
| [0019](0019-backfill-recordings-from-play-by-play.md) | Build a finished game's recording from its play-by-play, one read a second, in this repo | Proposed |
| [0025](0025-ticker-scrolls-on-the-loop-clock.md) | Scroll the goal ticker from the main loop's clock, redrawing ten times a second | Proposed |
| [0029](0029-follow-todays-games.md) | Follow the local day's games in the main loop, and drop a final game after one dwell | Proposed |
| [0030](0030-delay-the-boards-in-the-main-loop.md) | Hold the boards back by a delay, by buffering the reads in the main loop | Proposed |
| [0039](0039-keep-the-favorites-final-board.md) | Keep the favorite's final game on its board after a win, and drop it at once after a loss | Proposed |
| [0054](0054-shots-on-goal-in-the-idle-band.md) | Show shots on goal under each board while its row's ticker band is idle | Proposed |
| [0060](0060-rotate-team-stats-in-the-idle-band.md) | Rotate the idle band through the team stats, each game keeping its own place | Proposed |
| [0062](0062-read-the-nhl-on-a-separate-thread.md) | Read the NHL on a separate thread, one read at a time, and stop a read that hangs | Proposed |
| [0063](0063-situations-in-the-idle-band.md) | Show a game's situation in its part of the idle band, ahead of its team stats | Proposed |
| [0066](0066-size-the-canvas-from-the-pixel-mapper.md) | Size the canvas in Ruby from the pixel mapper, and check it against the library's | Proposed |
| [0070](0070-goal-sound-through-usb-and-aplay.md) | Play the goal sound with aplay when the goal starts on the ticker | Proposed |
| [0057](0057-require-code-owner-approval-with-a-ruleset.md) | Require code owner approval and passing CI on `main` with a ruleset, with an admin bypass for pull requests | Proposed |
| [0008](0008-systemd-service-and-provision-script.md) | Run the scoreboard as a systemd service, set up by one provision script, with its settings in an env file | Proposed |
| [0076](0076-publish-swapped-frames-to-the-preview.md) | Publish the frames the display swaps in to a preview, only while watched, bound to this machine by default | Proposed |
| [0077](0077-reach-the-pi-with-tailscale.md) | Reach the Pi over the internet with Tailscale, not open router ports | Proposed |
| [0082](0082-draw-animations-with-a-python-art-tool.md) | Draw team animations with a Python tool and commit the GIFs | Proposed |
| [0083](0083-default-animations-from-the-ruby-team-tables.md) | Draw default animations from the Ruby team tables, and find custom art by file | Proposed |
| [0084](0084-read-gif-animations-in-pure-ruby.md) | Read the GIF animations with a small pure-Ruby reader | Proposed |
| [0085](0085-trigger-team-animations-from-changes-between-reads.md) | Trigger team animations from changes between reads, and hold the board while one plays | Proposed |
| [0086](0086-serve-the-preview-with-tailscale-serve.md) | Reach the preview over the tailnet with `tailscale serve`, not a Tailscale bind in the scoreboard | Proposed |
| [0157](0157-migrate-the-old-service-in-provision.md) | Migrate the old service inside the provision script | Proposed |
| [0158](0158-a-team-code-belongs-to-a-sport.md) | A team code belongs to a sport, and every game says which sport it is | Proposed |
| [0159](0159-each-sport-supplies-its-own-parts.md) | Each sport supplies its own parts and feed, and the shared classes ask for them | Proposed |
| [0160](0160-scale-the-nfl-logos-from-their-images.md) | Scale the NFL logos from their own images, with no redrawing | Proposed |
| [0161](0161-follow-todays-nfl-games-from-the-week.md) | Follow today's games out of the NFL's week | Proposed |
| [0162](0162-pulse-the-red-zone-one-color-at-a-time.md) | Pulse the red zone one color at a time, with no mixing | Proposed |
| [0163](0163-one-set-of-football-scenes-in-two-colors.md) | Draw one set of football scenes in each team's two colors, from a color table of the app's own | Proposed |
| [0164](0164-read-nfl-plays-when-something-may-have-happened.md) | Read an NFL game's plays only when something may have happened | Proposed |
| [0172](0172-tell-a-correction-by-the-items-id.md) | Tell a corrected ticker item by its id, and mark it | Proposed |
| [0186](0186-join-a-teams-win-scene-to-the-lift-when-drawing.md) | Join a team's own win scene to the trophy lift when drawing, not at playback | Proposed |
| [0188](0188-play-one-sound-per-animation-event-and-keep-the-favorites.md) | Play one sound per animation event, one at a time, and keep the favorite's | Proposed |
