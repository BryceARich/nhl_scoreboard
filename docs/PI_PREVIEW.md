# Preview the boards from another device

Set on `bin/scoreboard`, `bin/replay_night --hardware` or the service
([`PI_SERVICE.md`](PI_SERVICE.md)). **It shows the frame the code drew, not what the LEDs do:** wiring,
mapper, flicker and brightness problems on the panels don't show up in it.

## On the home network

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
- Without `--preview`, nothing listens. Checking it from another device, and watching the panels
  for flicker with a viewer connected, are for the maintainer on the Pi.

## Over Tailscale only

With Tailscale installed and signed in on the Pi and on your phone or laptop
([`PI_REMOTE.md`](PI_REMOTE.md)), this opens the preview to your tailnet and not to the home network
or the internet ([ADR 0078](adr/0078-bind-the-preview-to-the-tailscale-address.md)):

```bash
script/pi/provision --font ~/rpi-rgb-led-matrix/fonts/5x7.bdf --favorite COL --preview 8080 --preview-tailscale
```

Add your other flags too: provision rewrites every setting. From a device on the tailnet, at home or
away, open `http://PI_HOSTNAME:8080` (the Pi's name in `tailscale status`, with MagicDNS on), or
`http://100.x.y.z:8080` with the address from `tailscale ip -4` on the Pi. It is plain HTTP, carried
encrypted by Tailscale. `PI_HOSTNAME.local` and the LAN address don't answer.

- The service gets `--preview-bind tailscale`, which `bin/scoreboard` also takes by hand.
- While Tailscale is down or signed out at start, the boards run and the preview retries every 10
  seconds; the journal says so once, then logs the URL when it's up. It never binds another address.
- If the Pi's Tailscale address changes (such as after removing and re-adding the machine), restart
  the service.
- **There is still no password.** Every device and user your tailnet's access rules let reach the Pi
  can open it.
- Opening it from outside the home network, and checking that it doesn't answer on the LAN address,
  are for the maintainer.
