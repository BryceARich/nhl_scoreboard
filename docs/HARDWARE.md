# Hardware

The panels, wiring, matrix options and the librgbmatrix build. Linked from
[`RESUME.md`](RESUME.md).

## Panels

Two P4 panels (4 mm pitch), each 64 wide by 32 high, **1/16 scan**, HUB75, chained into 128×32.
The pair is inferred from the old layout (128 columns, split at 64); check it against the hardware.

## Wiring

Pi header to the first panel's **input** connector, for the library's `regular` mapping, chain 1
([upstream diagram](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/wiring.md)):

| Signal | Pin | GPIO | | Signal | Pin | GPIO |
|---|---|---|---|---|---|---|
| R1 | 23 | 11 | | A | 15 | 22 |
| G1 | 13 | 27 | | B | 16 | 23 |
| B1 | 26 | 7 | | C | 18 | 24 |
| R2 | 24 | 8 | | D | 22 | 25 |
| G2 | 21 | 9 | | CLK | 11 | 17 |
| B2 | 19 | 10 | | LAT / STB | 7 | 4 |
| GND | 6 | — | | OE | 12 | 18 |

- 1/16 scan uses address lines A–D. **E stays unconnected**; it's for 64-row panels.
- Ribbon from the first panel's **output** to the second's input.
- Power panels from their own 5 V supply, sized from the panel's rating, with correct polarity and
  a ground shared with the Pi. Don't power them from the Pi's header.
- The Pi's signals are 3.3 V. Keep cables short; if pixels glitch, add a 5 V level shifter (74HCT245).

## Power

- **The Pi** needs its own supply: for a Pi 3, 5.1 V at 2.5 A over micro-USB, such as the official
  one, with a short cable. Phone chargers and computer USB ports usually sag under load.
- **Check for undervoltage** on the Pi with `vcgencmd get_throttled`. `0x0` is healthy. The last
  digit is now (`0x5` means undervolted and throttled right now); the `5` in `0x50000` means it
  happened earlier since boot. Either way, change the supply or cable.
- A USB drive plugged into the Pi draws from the same supply; boot from the microSD card instead.

## Matrix options

As in `led_scoreboard.py`, which C1-01 carries over:

| Option | Value | Flag |
|---|---|---|
| rows | 32 | `--led-rows=32` |
| cols | 32 (library default) | `--led-cols=32` |
| chain length | 4 | `--led-chain=4` |
| parallel | 1 | `--led-parallel=1` |
| hardware mapping | `regular` | `--led-gpio-mapping=regular` |
| GPIO slowdown | 2 | `--led-slowdown-gpio=2` |

Chain 4 counts 32-column units: 4 × 32 = 128 columns. Two 64-wide panels can also be described as
cols 64, chain 2. Don't mix them (cols 64 with chain 4 is 256). A faster Pi may need more slowdown.

## Sound

A goal can play a sound file through a USB speaker (`--goal-sound`, C1-30,
[ADR 0070](adr/0070-goal-sound-through-usb-and-aplay.md)). It plays as the goal starts on the
ticker, so it follows `--delay` and lines up with the board.

**Hardware, USB only:** the Adafruit Mini External USB Stereo Speaker (#3369), or the USB Audio
Adapter (#1475) with a powered speaker. Keep `dtparam=audio=off`.

Why not the others:

- **Onboard audio** uses the PWM hardware that librgbmatrix needs for the panels.
- **I2S boards** need GPIO 18 to 21, which are the panels' OE and parallel-chain data lines.
- **Bluetooth** shares the Wi-Fi radio on a Pi 3 and stutters.

**Find the card's name** with the speaker plugged in. The name is the word after `card N:`, and a
name doesn't change between boots the way the index does:

```bash
aplay -l     # for example: card 1: Device [USB Audio Device], device 0: ...  -> the name is Device
```

**Test it** (Ctrl-C stops it; you should hear noise from both sides):

```bash
speaker-test -D plughw:CARD=Device -c 2 -t wav
aplay -D plughw:CARD=Device ~/sounds/goal.wav
```

**Use it:** the sound file is kept outside the repo, like the fonts; don't commit an NHL or team horn.

```bash
sudo "$(mise which ruby)" bin/scoreboard ~/rpi-rgb-led-matrix/fonts/5x7.bdf --goal-sound ~/sounds/goal.wav --sound-card Device
```

`script/pi/provision` and `bin/replay_night --hardware` take the same two flags. Without
`--sound-card` it uses the ALSA default. If the card or file is missing or `aplay` fails, the
scoreboard logs it once and carries on.

## Building librgbmatrix (Pi)

[rpi-rgb-led-matrix](https://github.com/hzeller/rpi-rgb-led-matrix) is C++, built from source.
Targets checked against upstream commit `a8dd685` on 2026-11-24; not yet run on this project's Pi.

```bash
git clone https://github.com/hzeller/rpi-rgb-led-matrix.git ~/rpi-rgb-led-matrix
cd ~/rpi-rgb-led-matrix
git checkout a8dd6854580b7e2b18d0f697cec94415dd8824cd
make                  # lib/librgbmatrix.a, lib/librgbmatrix.so.1 and the demo
sudo make install     # /usr/local/lib/librgbmatrix.so, headers, ldconfig
```

Panel test; a rotating square should cover both panels:

```bash
sudo examples-api-use/demo -D0 --led-rows=32 --led-cols=32 --led-chain=4 --led-parallel=1 --led-gpio-mapping=regular --led-slowdown-gpio=2
```

Ruby's binding, same panels: `hello` for ten seconds (needs the font from the repo above):

```bash
sudo "$(mise which ruby)" bin/hello_panels ~/rpi-rgb-led-matrix/fonts/7x13.bdf
```
