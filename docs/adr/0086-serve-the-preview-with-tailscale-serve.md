# 0086. Reach the preview over the tailnet with `tailscale serve`

- **Status:** Proposed
- **Date:** 2026-12-19
- **Issue:** #78

## Context

The maintainer wants the board preview (ADR 0076) from anywhere on their tailnet (ADR 0077), and not from the
home network or the internet. The page has no authentication. The maintainer already runs
`tailscale serve` in front of the localhost preview, and it works.

## Decision

Document `tailscale serve --bg PORT` in front of a preview left on its default `127.0.0.1` bind. Add no
code. The scoreboard never listens on a network address, so the home network can't reach it, and Serve
does the tailnet side.

## Alternatives considered

- **Bind the Tailscale address in the scoreboard** (`--preview-bind tailscale`, a
  `provision --preview-tailscale` flag). It was built and tested (PR #81's first version): it reads
  `tailscale ip -4` at start, retries until there is one, and answers only tailnet clients. It gives a
  plain-HTTP URL with no HTTPS setup. Rejected: it adds a class, a server hook and a provision flag to
  maintain for something Serve already does, and the maintainer already uses Serve.
- **An SSH tunnel.** Private and needs nothing new, but every device needs a shell and a forward.
- **Bind `0.0.0.0`.** Works over Tailscale, but also opens the page to the whole home network.

## Consequences

- HTTPS needs the tailnet's HTTPS certificates turned on, and the Pi's name then appears in public
  certificate logs.
- `tailscale funnel` on the same port would publish it to the internet; the docs say never to.
- Serve's setting lives in Tailscale, not in `/etc/nhl-scoreboard.env`, so `provision` doesn't touch it.
- Opening it from outside the home network is for the maintainer.
