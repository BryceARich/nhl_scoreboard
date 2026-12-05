# 0008. Run the scoreboard as a systemd service, set up by one provision script

- **Status:** Proposed
- **Date:** 2026-11-29
- **Issue:** #8

## Context

On the Pi, `bin/scoreboard` has to start on boot, come back after a crash, and keep its logs from
filling the SD card. Setup is a list of manual steps (mise, librgbmatrix, bundle, then a command).
Each can go wrong on a fresh Pi, and the maintainer should not repeat them by hand.

The panels also have settings that differ between sites and change over time: which favorite to
follow, how many boards and how many per row, the refresh rate, and whether to keep a CPU core for
the scoreboard so other work doesn't make the refresh flicker. These have to be changeable without
redoing the setup.

The acceptance criterion is that it starts on boot and survives a network drop. The network part
is handled by the main loop, which keeps the last games on the panels when a read fails
(ADR 0007). The service only has to cover a dead process and a slow network at boot.

## Decision

We will run `bin/scoreboard` as a **systemd** unit, `deploy/nhl-scoreboard.service`, with
`Restart=always`, ordered after `network-online.target`, and logging to
`/var/log/nhl-scoreboard/scoreboard.log`. A logrotate config, `deploy/nhl-scoreboard.logrotate`,
rotates that log daily using `copytruncate`, because the service keeps the file open.

`script/pi/provision` does the setup: it runs `bin/setup`, builds librgbmatrix at the commit pinned
in [`HARDWARE.md`](../HARDWARE.md) if the library isn't installed, fills the placeholders in the
unit, installs the unit and the logrotate config, and enables and restarts the service. It runs as
the checkout's owner and calls `sudo` for the system steps. The service runs as root, since the
library needs GPIO access.

The settings the service passes to `bin/scoreboard` (favorite, boards, columns, dwell, delay, refresh
cap) are written to `/etc/nhl-scoreboard.env`, and the unit reads them from there, so a change is an
edit and a restart. The refresh cap is `--refresh-limit HZ`, which sets librgbmatrix's refresh-rate
limit through `MatrixSettings` (0 keeps the library's default).

`--isolcpus CPU` is the one setting that needs a reboot. It adds `isolcpus=CPU` to
`/boot/firmware/cmdline.txt`, which keeps the scheduler from running other work on that core, and pins
the service to it with a systemd drop-in. [`PI_SERVICE.md`](../PI_SERVICE.md) lists each setting and
how to change it.

## Alternatives considered

- **cron `@reboot` with a loop script.** Simpler, but nothing restarts a crashed process, and
  logging and rotation are left to the script. We'd rebuild what systemd gives us.
- **Supervisord or a Ruby process manager.** Another dependency to install on the Pi, with no
  benefit over systemd, which Raspberry Pi OS already runs.
- **Settings as flags in the unit's `ExecStart`.** Works, but every change means editing the unit
  and reloading systemd. The env file keeps the unit fixed and the settings in one place.
- **Run as a non-root user with GPIO group access.** The library's own docs say to run as root,
  because it sets up the GPIO and drops privileges only after that (RESUME's gotchas). Changing
  that is a separate decision for hardware testing.
- **A journald-only log, no logrotate.** `journalctl` already caps its size, but the README points
  to a plain log file for `tail -f`, and logrotate is the usual way to bound one. Both are kept:
  journald gets the unit's stderr, and the log file gets stdout.
- **Pin librgbmatrix in two places.** The provision script repeats the commit from `HARDWARE.md`
  so it can build unattended; the two must be kept in step when the pin moves.
- **Isolate the CPU through the unit alone.** `CPUAffinity=` pins the service but doesn't keep other
  work off the core. Only `isolcpus=` on the kernel line does that, so both are set together.

## Consequences

- The Pi setup is one command, and the same unit file is what runs in production.
- Settings change without re-provisioning: edit `/etc/nhl-scoreboard.env` and restart. Re-running
  provision rewrites the whole file, so a flag left out goes back to its default.
- `--isolcpus` changes the kernel command line, which is harder to undo than a file: removing it
  means editing `cmdline.txt` by hand and rebooting. [`PI_SERVICE.md`](../PI_SERVICE.md) gives the steps.
- The service keeps retrying after a crash, with no start limit, so the panels come back by
  themselves. A broken config retries every five seconds and fills the log until someone fixes
  it; logrotate keeps that bounded.
- The unit's behaviour is checked offline in `spec/pi_provisioning_spec.rb`, and the refresh cap in
  `spec/nhl_scoreboard/matrix_settings_spec.rb`. Starting on a real Pi, a network drop, a reboot onto
  the isolated core and the refresh cap on the real panels are for the maintainer to check.
- A future change to the librgbmatrix pin needs both `HARDWARE.md` and `script/pi/provision`.
