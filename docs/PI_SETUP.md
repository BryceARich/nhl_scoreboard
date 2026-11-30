# Pi setup

Setting up a Raspberry Pi from a blank card, without a keyboard or monitor, and working on it from
a Mac over SSH. Linked from [`RESUME.md`](RESUME.md#setup). The panels and librgbmatrix are in
[`HARDWARE.md`](HARDWARE.md); starting the scoreboard on boot is C1-07.

Below, `<hostname>` and `<user>` are whatever you choose in Imager. Each step says where it runs:
**[Mac]** is a Mac terminal, **[Pi]** is an SSH session into the Pi.

## Pick the OS

Use **Raspberry Pi OS Lite (64-bit)**, or 64-bit Ubuntu. Lite has no desktop, which the scoreboard
doesn't need, and leaves more of a small Pi's memory for the Ruby build. The 64-bit OS needs a
Pi 3, 4 or Zero 2 W or newer.

Older Raspbian images (Stretch, 2017, and earlier) don't work: their package servers are gone, so
`apt install` fails with 404s, and they're too old to build the project's Ruby. Reflash rather than
upgrade in place. If an old card's Pi is still running, `cat /etc/os-release` shows the release.

## Flash the card

**[Mac]** Make a key for the Pi, if you don't have one, and install Imager:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_pi
brew install --cask raspberry-pi-imager
```

Put the microSD card in the Mac (a USB card reader works if the Mac has no slot). In Imager, pick
your Pi model, then Raspberry Pi OS (other) → **Raspberry Pi OS Lite (64-bit)**, then the card.
**Everything on the card is erased.** When it offers to customize settings, set:

- a hostname, and a user name and password
- Wi-Fi (a Pi 3 has 2.4 GHz Wi-Fi only)
- **Services:** enable SSH with public-key authentication, and paste the output of
  `cat ~/.ssh/id_ed25519_pi.pub`

Put the card in the Pi and power it on. The first boot takes a few minutes.

## Connect from the Mac

**[Mac]** Add the Pi to `~/.ssh/config`:

```
Host pi
   HostName <hostname>.local
   User <user>
   IdentityFile ~/.ssh/id_ed25519_pi
```

Then `ssh pi`. Notes:

- `Permission denied (publickey)` with `ssh <user>@<hostname>.local` means the Mac offered the wrong
  key. Use `ssh pi`, or add `-i ~/.ssh/id_ed25519_pi`.
- After reflashing, the Pi has a new host key and SSH refuses with "remote host identification has
  changed". Clear the old one: `ssh-keygen -R <hostname>.local`.
- If `<hostname>.local` doesn't resolve, use the Pi's IP address from your router.
- The login prompt on the Pi's own screen doesn't matter; the Pi runs the same whether anyone is
  logged in there or not.

## Install Ruby and the project

**[Pi]** A Pi 3 takes 30 to 60 minutes to build Ruby, so run setup inside `tmux`, which keeps it
running if the SSH connection drops:

```bash
sudo apt update && sudo apt install -y tmux
tmux new -s setup
```

Inside tmux:

```bash
sudo apt install -y curl git build-essential libssl-dev libyaml-dev zlib1g-dev libffi-dev libreadline-dev
curl https://mise.run | sh
echo 'eval "$(~/.local/bin/mise activate bash)"' >> ~/.bashrc && exec bash
git clone https://github.com/BryceARich/nhl_scoreboard.git && cd nhl_scoreboard
bin/setup                 # Ruby, gems, pre-commit hook
bundle exec rspec         # should be green
```

Detach with `Ctrl-b d`; come back with `ssh pi` and `tmux attach -t setup`. Current Pi OS already
has swap (`zram0` in `lsblk`), so a 1 GB Pi needs no swap change to build Ruby.
`bundle: command not found` means `bin/setup` hasn't finished, or the shell hasn't loaded mise.

## See the Pi's preview in the Mac's browser

The preview server (`--serve`) listens on the Pi's `127.0.0.1` only, so `http://<hostname>.local:8080`
won't load from the Mac. Forward the port over SSH instead.

**[Mac]**

```bash
ssh -L 8080:127.0.0.1:8080 pi
```

**[Pi]** in that session, for example last night's games. The fonts come from the librgbmatrix
repo; the preview needs only the clone, not the build:

```bash
git clone https://github.com/hzeller/rpi-rgb-led-matrix.git ~/rpi-rgb-led-matrix
bundle exec ruby bin/fetch_night 2026-11-25 ~/nhl-games/2026-11-25
bin/replay_night ~/rpi-rgb-led-matrix/fonts/5x7.bdf ~/nhl-games/2026-11-25 --panels 2 --columns 1 --pace events --serve 8080
```

Then open http://127.0.0.1:8080 on the Mac. `font file not found` means the clone is missing.
Building librgbmatrix, for the real panels, is in [HARDWARE](HARDWARE.md#building-librgbmatrix-pi);
game data stays outside the repo ([GAME_DATA](GAME_DATA.md)).

## Power

Low power is the most common cause of a flaky Pi: odd build failures, a lost SSH session, a
corrupted card. Check it while the Pi is busy, for example during `bin/setup` (see
[HARDWARE](HARDWARE.md#power)).
