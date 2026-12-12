# 0078. Bind the board preview to the Tailscale address

- **Status:** Proposed
- **Date:** 2026-12-12
- **Issue:** #78

## Context

The maintainer wants the board preview (ADR 0076) from anywhere, over their tailnet (ADR 0077), and
nowhere else. The page has no authentication. Tailscale may not be up when the service starts.

## Decision

`--preview-bind tailscale`, set by `script/pi/provision --preview-tailscale`, binds the address
`tailscale ip -4` reports, and nothing else.

- The address is read when the service starts, not at provision time. Only one in Tailscale's range
  (100.64.0.0/10) counts.
- While there is none, or it can't be bound, the preview retries every 10 seconds on its own thread,
  logs that once, and the boards run. It never falls back to another address.
- Only clients with an address in that range are answered. Linux accepts a packet for any of its
  addresses on any interface, so a LAN device that added a route could otherwise reach the bound
  address; Tailscale's firewall rules drop a forged tailnet source from outside the tailnet.

## Alternatives considered

- **`tailscale serve` in front of a localhost-only preview.** No new Ruby, and it can add HTTPS. But
  the setting lives in Tailscale, not in the scoreboard's env file, so re-running provision without the
  flag wouldn't turn it off; its HTTPS needs a tailnet setting turned on and lists the Pi's name in
  public certificate logs; and `tailscale funnel`, one command away, would publish the same
  port to the internet.
- **Write the address into the settings at provision time.** Fails if Tailscale isn't signed in yet,
  and goes stale if the address changes.
- **Bind `0.0.0.0` and filter clients.** One bug in the filter opens the preview to the LAN.
- **Bind to the `tailscale0` interface (`SO_BINDTODEVICE`).** Linux only, so it can't be tested on the
  Mac or in the specs, and it depends on the interface's name.

## Consequences

- The URL is plain HTTP inside Tailscale's encryption: `http://PI_HOSTNAME:PORT`.
- An address that changes while the service runs needs a restart.
- A LAN that itself uses 100.64.0.0/10 would pass the client check; Tailscale's rules drop it first.
- Without the flag, nothing changes.
