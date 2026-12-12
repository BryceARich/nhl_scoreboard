# Reach the Pi from anywhere

Working on the Pi from outside the home network with Tailscale, a private network between your own
devices. Linked from [`PI_SETUP.md`](PI_SETUP.md). The decision is in
[ADR 0077](adr/0077-reach-the-pi-with-tailscale.md). Sign-in, install and a test from outside
the home network are for the maintainer: nothing here is run by Claude.

**[Mac]** is a Mac terminal, **[Pi]** is an SSH session into the Pi, as in `PI_SETUP.md`.

## Install on the Pi

Use the 64-bit OS from [`PI_SETUP.md`](PI_SETUP.md#pick-the-os); Tailscale publishes arm64 packages
for it. Either let the provision script add Tailscale's apt repository and install the package
(it prints the sign-in command and signs nothing in):

```bash
script/pi/provision --tailscale
```

or do the same by hand, from [Tailscale's Linux install page](https://tailscale.com/kb/1031/install-linux).

**[Pi]** Sign in. It prints a link; open it in a browser on any device and approve the Pi:

```bash
sudo tailscale up
tailscale status
```

Never put an auth key in a script, a file in this repo or a log. The provision script doesn't take one.

## Reach it

**[Mac]** Install Tailscale on the Mac, sign in to the same account, and turn on MagicDNS in the
admin console if it isn't. The Pi is then at its hostname, with no IP address to remember:

```bash
ssh <user>@<hostname>
```

To use the short name from [`PI_SETUP.md`](PI_SETUP.md#connect-from-the-mac), set `HostName <hostname>`
in the `Host pi` entry. The preview-port forward there works the same over Tailscale.

## Turn on two-factor first

Whoever signs in to the Tailscale account can reach the Pi. Tailscale sign-in goes through an
identity provider (Google, Microsoft, GitHub, Apple), so turn on two-factor on **that** account,
and use a passkey or an authenticator app over SMS. Check the admin console's list of machines now and then, and
remove any you don't know.

## What Tailscale can and can't see

- **Its coordination server** knows your account, your devices, their names and IP addresses, when
  they're online and how they connect. It hands out the keys each device uses.
- **Your traffic** is WireGuard, encrypted between your devices, which keep their private keys.
  Tailscale can't read it, whether it goes direct or through one of its relay servers.
- Tailscale's SSH feature, which lets it manage who may log in, is off unless you ask for it. This
  guide uses the Pi's normal SSH.

## Free plan

The free plan has been enough for a few personal devices, but the limits (users, devices, features)
change. Read [tailscale.com/pricing](https://tailscale.com/pricing) before depending on it.

## Self-hosted alternatives

- **Headscale** is an open-source coordination server that works with the Tailscale clients. You run
  it on a machine that's always on and reachable, so you take on its upkeep and security.
- **Plain WireGuard** on the router or a small server: no third party, but you manage the keys and
  config for each device, and the router needs a forwarded UDP port.

## The board preview

`script/pi/provision --preview 8080 --preview-tailscale` serves the board preview on the tailnet only;
the URL to open is in [`PI_PREVIEW.md`](PI_PREVIEW.md#over-tailscale-only).

## Don't forward port 22 or the preview port

Don't forward either on the router:

- Port 22 on the open internet gets password guesses within minutes, and any SSH flaw is
  yours to patch the day it appears.
- The preview servers (`--serve`, `--preview`) have **no authentication** at all. They listen on
  `127.0.0.1` for that reason; reach them through an SSH forward, or use `--preview-tailscale` above.

If you forward SSH anyway, at least, **[Pi]**:

```bash
sudo tee /etc/ssh/sshd_config.d/hardening.conf <<'CONF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
CONF
sudo sshd -t && sudo systemctl reload ssh
sudo apt install -y fail2ban
```

Keep the current SSH session open and test a second login before closing it. Use a non-default
port only to quiet the logs: it isn't protection.

## The cost on a Pi 3

The Tailscale daemon is idle between connections and uses little. During a session, encryption
takes some of the CPU the panels' refresh also needs, so the panels may flicker while you are
connected. If they do, keep a core for the scoreboard with `--isolcpus`
([`PI_SERVICE.md`](PI_SERVICE.md)).
