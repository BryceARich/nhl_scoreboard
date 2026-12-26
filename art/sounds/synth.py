"""Sound drawing shared by every event: tones, notes, noise, mixing and WAV writing.

Standard library only, so it runs wherever Python does. A sound is a list of floats in -1..1 at RATE.
"""

import math
import random
import struct
import wave

RATE = 22050
# The loudest sample a clip may reach, so a clip doesn't clip on a small speaker.
PEAK = 0.8


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def envelope(n, attack=0.01, release=0.08):
    """Gain for each of n samples: a quick rise, then a fall at the end so the clip doesn't click."""
    a, r = max(1, int(RATE * attack)), max(1, int(RATE * release))
    return [min(1.0, i / a, (n - i) / r) for i in range(n)]


def tone(freq, seconds, wave_shape="square", gain=0.5, glide_to=None, release=0.08):
    """One note. glide_to slides the pitch to that frequency over the note."""
    n = int(RATE * seconds)
    env = envelope(n, release=release)
    out, phase = [], 0.0
    for i in range(n):
        f = freq if glide_to is None else freq + (glide_to - freq) * i / n
        phase += f / RATE
        frac = phase % 1.0
        if wave_shape == "square":
            s = 1.0 if frac < 0.5 else -1.0
        elif wave_shape == "saw":
            s = 2.0 * frac - 1.0
        else:
            s = math.sin(2.0 * math.pi * frac)
        out.append(s * gain * env[i])
    return out


def noise(seconds, gain=0.4, seed=1, release=0.2):
    """A burst of noise, the same each run (the seed is fixed), fading out."""
    rng = random.Random(seed)
    n = int(RATE * seconds)
    env = envelope(n, attack=0.005, release=release)
    return [(rng.random() * 2.0 - 1.0) * gain * env[i] for i in range(n)]


def mix(*parts):
    """Plays the parts at once; the result is as long as the longest."""
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) for i in range(n)]


def join(*parts):
    """Plays the parts one after another."""
    return [s for p in parts for s in p]


def normalize(samples, peak=PEAK):
    top = max((abs(s) for s in samples), default=0.0)
    return samples if top == 0 else [s * peak / top for s in samples]


def seconds_of(samples):
    return len(samples) / RATE


def write_wav(path, samples):
    """Writes 16-bit mono WAV, the same bytes for the same samples."""
    data = struct.pack("<%dh" % len(samples), *[int(max(-1.0, min(1.0, s)) * 32767) for s in samples])
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data)
