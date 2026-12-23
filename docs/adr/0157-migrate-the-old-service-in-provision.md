# 0157. Migrate the old service inside the provision script

- **Status:** Proposed
- **Date:** 2026-12-23
- **Issue:** #157

## Context

The project's name changes from `nhl_scoreboard` to `scoreboard`, before football is added. An installed
Pi has a service, settings file, log folder and log rotation under the old name. If the new service is
installed beside the old one, both start on boot and fight over the panels.

`script/pi/provision` normally rewrites every setting from its flags, so a flag left out goes back to its
default ([ADR 0008](0008-systemd-service-and-provision-script.md)). That would lose the old settings.

## Decision

We will migrate in `script/pi/provision`. When `/etc/nhl-scoreboard.env` exists, its values fill in every
flag not given on that run, and go through the same checks as flags. A flag it doesn't know stops the run
before anything changes. The script writes the new files, then stops, disables and removes the old service,
and only then starts the new one. The old settings file is removed last, so a failed run can be repeated.

`NHL_SCOREBOARD_ARGS` becomes `SCOREBOARD_ARGS`. `NHL_FAVORITE_TEAM` stays: it is still the NHL favorite
once football has its own.

## Alternatives considered

- **Written steps for the maintainer.** No code to remove later, but one missed step leaves two services
  running.
- **A separate migration script.** Provision could still be run without it, with the same result.
- **Keep the old names on the Pi.** Nothing to migrate, but the old name stays in every command and doc.

## Consequences

- Updating a Pi is one provision run ([RENAME](../RENAME.md)).
- During that one run, a flag left out keeps its old value instead of its default.
- Provision carries code for the old name. It can go once every Pi has moved.
- The specs run the whole script in a scratch folder through `PROVISION_SYSROOT`, with `sudo` and
  `systemctl` stubbed. A real migration is for the maintainer on the Pi.
