# Moving to the Scoreboard name

This project was called `nhl_scoreboard` until C1-74. These are the maintainer's steps to move the
GitHub repo, the clones and the Pi. Why the Pi moves itself: [ADR 0157](adr/0157-migrate-the-old-service-in-provision.md).

## The GitHub repo

Merge the rename first, then on GitHub: Settings → General → Repository name → `scoreboard`. GitHub
redirects the old links and remotes, as long as no new repo takes the old name.

## Each clone

```bash
git remote set-url origin https://github.com/BryceARich/scoreboard.git
git remote set-url bot https://BryceAIRich@github.com/BryceARich/scoreboard.git   # if it has the bot remote
```

The folder can keep its old name. Renaming it breaks any worktrees it has until you run
`git worktree repair` in it with their paths. Also update the repo list of the Claude project.

## The Pi

Rename the checkout's folder first if you want to, since the service points at it. Then, in it:

```bash
git pull
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf
```

The first run after the rename:

- reads the settings in `/etc/nhl-scoreboard.env` and writes them to `/etc/scoreboard.env`. A flag you
  pass wins over the old value; one you leave out keeps it, this time only.
- keeps the CPU the old service was pinned to, and moves the logs to `/var/log/scoreboard`.
- stops, disables and removes the `nhl-scoreboard` service, then starts `scoreboard`.

If the old file has a flag it doesn't know, it stops before changing anything and names the flag. If a
run fails part way, run it again: the old settings file is removed last.

Check it:

```bash
systemctl status scoreboard            # active (running), and enabled
systemctl status nhl-scoreboard        # "could not be found"
cat /etc/scoreboard.env                # your settings
```
