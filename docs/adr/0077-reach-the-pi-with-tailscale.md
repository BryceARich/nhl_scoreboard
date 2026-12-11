# 0077. Reach the Pi over the internet with Tailscale

- **Status:** Proposed
- **Date:** 2026-12-11
- **Issue:** #77

## Context

The maintainer wants to SSH to the Pi, and use its preview, from outside the home network. The Pi 3
sits behind a home router and runs the scoreboard as root next to an unauthenticated preview port. Whatever we pick has to
need no open router port, work with a Pi 3's 64-bit OS, and take little of its CPU.

## Decision

We will document Tailscale, a private network between the maintainer's own devices, in
[`docs/PI_REMOTE.md`](../PI_REMOTE.md), and add an optional `script/pi/provision --tailscale` that installs
the package and prints the sign-in command. The sign-in stays interactive and with the
maintainer; the script never reads or writes an auth key. The docs say not to forward port 22 or the
preview port, and give the hardening for anyone who does.

## Alternatives considered

- **WireGuard on the router.** No third party and the least on the Pi, but it needs a router that
  runs it, a forwarded UDP port, and keys and config per device. Better for someone who already runs one.
- **A tunnel service (Cloudflare Tunnel, ngrok).** Needs no inbound port either, but it puts a
  public name in front of the Pi, so the access control is a web login we'd have to set up, and
  SSH needs a client helper. More exposed than a private network.
- **Forwarding port 22.** Open to the whole internet, guessed at constantly. Rejected, with
  hardening documented in case it's done anyway.
- **Headscale.** Tailscale's clients with a self-hosted server; removes the third party but adds
  a machine to keep running. Listed as the upgrade path.

## Consequences

- No router change, no public address, and traffic stays encrypted between devices.
- Tailscale's coordination server knows the devices exist and when they're online, and its account
  sign-in guards the Pi: the docs tell the maintainer to turn on two-factor.
- The free plan's limits can change, so the docs link the pricing page rather than state them.
- The daemon costs a Pi 3 a little CPU while connected; `--isolcpus` is the fix if the panels flicker.
- Installing, signing in and testing from outside the home network are for the maintainer.
