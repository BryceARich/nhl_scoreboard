# Running on boot

The scoreboard as a systemd service on the Pi, set up by `script/pi/provision` (ADR 0008). Linked
from [`RESUME.md`](RESUME.md). Setting up the Pi itself is in [`PI_SETUP.md`](PI_SETUP.md); the
panels and librgbmatrix are in [`HARDWARE.md`](HARDWARE.md).

## Set it up

On the Pi, as the user who owns the checkout (not root; the script calls `sudo` itself):

```bash
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --favorite COL --boards 2 --columns 2
sudo journalctl -u scoreboard -f
```

The script runs `bin/setup`, builds librgbmatrix at the pinned commit if it isn't installed, writes
the unit, the settings and the log rotation, then enables and restarts the service. It starts on
boot and restarts after a crash. Logs go to `/var/log/scoreboard/scoreboard.log` (rotated daily,
7 kept) and to the journal.

A Pi with the older `nhl-scoreboard` service moves over on its next run: see [`RENAME.md`](RENAME.md).

## The settings

Every setting is a `script/pi/provision` flag. The values are kept in `/etc/scoreboard.env`.

| Setting | Flag | Default | What it does |
|---|---|---|---|
| Sports | `--sports nhl`, `nfl` or `nhl,nfl` | `nhl` | `nhl,nfl` shows both on the same boards. An NFL favorite is kept as `NFL_FAVORITE_TEAM` and may have two letters, such as `KC`. |
| Favorite team | `--favorite TRI`, or `nhl:COL,nfl:DEN` | none | Its game holds a board while it plays today. With one board and two favorites, the live one gets it, or they take turns. |
| Boards | `--boards N` | a full grid of the panels | How many boards to show. |
| Columns | `--columns N` | all on one row | Boards per row, such as 2 boards per row for a 2×2 grid. |
| Dwell | `--dwell SECONDS` | 10 | How long each game holds its board in the rotation. |
| Stat seconds | `--stat-seconds SECONDS` | 5 | How long each team stat holds the band under the boards. |
| Delay | `--delay SECONDS` | 0 | Holds the boards back from the live feed, to match a TV broadcast that runs behind ([ADR 0030](adr/0030-delay-the-boards-in-the-main-loop.md)). |
| Sounds | `--sounds` | off | Plays a sound through a USB speaker as each team animation starts ([`HARDWARE.md`](HARDWARE.md#sound)). |
| Sound folder | `--sound-dir DIR` | the committed sounds | With `--sounds`, files in `DIR/<sport>/<event>.wav` replace the committed ones. Keep it outside the repo. |
| Goal sound | `--goal-sound FILE` | none | Plays the file through a USB speaker as each goal's animation or ticker item starts ([`HARDWARE.md`](HARDWARE.md#sound)). Keep the file outside the repo. |
| Sound card | `--sound-card NAME` | the ALSA default | The USB card's name from `aplay -l`, with `--sounds` or `--goal-sound`. |
| Refresh cap | `--refresh-limit HZ` | 0 (the library's own) | Caps the panels' refresh rate, as `--led-limit-refresh-rate-hz` does in librgbmatrix. Lower it if the panels flicker or the Pi is busy. |
| Preview | `--preview PORT` | off | Serves the boards' frames to a browser ([below](#preview-the-boards-from-another-device)). |
| Preview address | `--preview-bind ADDR` | `127.0.0.1` | The address the preview binds; needs `--preview`. |
| Preview rate | `--preview-fps FPS` | 4 | The most frames a second sent to a viewer; needs `--preview`. |
| Panel layout | `--led-rows N`, `--led-cols N`, `--led-chain N`, `--led-parallel N`, `--led-pixel-mapper MAPPERS` | 32, 32, 4, 1, none | How the panels are chained and arranged, such as a [4×4 wall](HARDWARE.md#a-44-wall-16-panels). Provision checks it before installing the service. |
| CPU for the service | `--isolcpus CPU` | none | Keeps CPU core `CPU` for the scoreboard, so other work doesn't share it (see below). |

Panels and boards: `--boards` is how many games show, `--columns` how many per row. The `--led-*`
flags describe the panels themselves; wiring, slowdown and mappers are in
[`HARDWARE.md`](HARDWARE.md). For the 4×4 wall's two chains of 8:

```bash
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --favorite COL --led-cols 64 --led-chain 8 --led-parallel 2 --led-pixel-mapper 'Remap:256,128|0,0s|64,0s|128,0s|192,0s|192,32n|128,32n|64,32n|0,32n|0,64s|64,64s|128,64s|192,64s|192,96n|128,96n|64,96n|0,96n'
```

## Preview the boards from another device

`--preview PORT` shows what the panels show, from a phone or laptop on the home network
([ADR 0076](adr/0076-publish-swapped-frames-to-the-preview.md)):

```bash
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --favorite COL --preview 8080 --preview-bind 0.0.0.0
```

Then open `http://PI_ADDRESS:8080` (the Pi's address or `raspberrypi.local`). The page refreshes itself.

- **No authentication.** The default bind is `127.0.0.1`, so only the Pi itself can open it (use an SSH
  tunnel from another machine: `ssh -L 8080:127.0.0.1:8080 pi@PI`). `0.0.0.0` or a LAN address opens it
  to everything on that network: trusted home network only, and **never forward the port through the router.**
- **Cost.** With no page open, the cost is a flag check on each drawing call. With one open, about
  `--preview-fps` frames a second are copied, then encoded on another thread. If the panels flicker with a
  viewer connected, lower `--preview-fps` or close the page.
- **Failures** (a port in use, a browser that drops) are logged once in the journal and never stop the boards.
  A busy port means the boards run without the preview.
- From outside the home network, keep the default bind and use `tailscale serve`
  ([PI_REMOTE](PI_REMOTE.md#the-board-preview-over-tailscale)).
- Without `--preview`, nothing listens. Checking it from another device, and watching the panels
  for flicker with a viewer connected, are for the maintainer on the Pi.

## Change a value later

The settings are in `/etc/scoreboard.env`, one line for the favorite and one for the other
flags:

```
NHL_FAVORITE_TEAM=COL
SCOREBOARD_ARGS=--boards 2 --columns 2 --dwell 10 --delay 0 --refresh-limit 0
```

Edit the line, then restart the service:

```bash
sudoedit /etc/scoreboard.env
sudo systemctl restart scoreboard
```

Or run `script/pi/provision` again with every flag you want. It rewrites the file, so **a flag you
leave out goes back to its default.** It does not touch the kernel command line unless you pass
`--isolcpus`.

## Keep a CPU for the scoreboard (isolcpus)

`--isolcpus CPU` does two things: it adds `isolcpus=CPU` to the kernel command line in
`/boot/firmware/cmdline.txt`, which keeps the scheduler from running other work on that core, and it
pins the service to that core with a systemd drop-in, `/etc/systemd/system/scoreboard.service.d/cpu.conf`.
A Pi 3 or 4 has four cores (0 to 3), so `3` is the usual choice.

```bash
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --favorite COL --boards 2 --columns 2 --isolcpus 3
sudo reboot
```

The kernel change only takes effect after a reboot. Afterwards, check it:

```bash
cat /sys/devices/system/cpu/isolated          # should print 3
pgrep -f 'bin/scoreboard' | xargs -I{} taskset -cp {}   # the service should be on CPU 3
```

**To change the core:** run provision again with the new `--isolcpus N`. The script replaces the old
`isolcpus=` on the kernel line, then reboot.

**To stop isolating:** delete `isolcpus=N` from `/boot/firmware/cmdline.txt` (it's one line; leave the
rest), delete the drop-in, and reboot:

```bash
sudo sed -i -E 's/ ?isolcpus=[^ ]*//' /boot/firmware/cmdline.txt
sudo rm -f /etc/systemd/system/scoreboard.service.d/cpu.conf
sudo systemctl daemon-reload
sudo reboot
```

Running provision without `--isolcpus` removes the drop-in but leaves the kernel line alone, and says
so.

## Check it

```bash
systemctl status scoreboard       # active (running), and enabled
sudo journalctl -u scoreboard -n 50
tail -n 50 /var/log/scoreboard/scoreboard.log
```

A network drop doesn't stop the boards: the main loop keeps the last games up while reads fail
([ADR 0007](adr/0007-main-loop-picker-and-offline-reads.md)). Reads run beside the drawing: the log
shows `read took` for each, `read still running` for one past 30 s, and `read hung` for one stopped
after 300 s ([ADR 0062](adr/0062-read-the-nhl-on-a-separate-thread.md)). Confirming a boot and a network drop
on a real Pi is for the maintainer.

## Stop it

```bash
sudo systemctl disable --now scoreboard
```
