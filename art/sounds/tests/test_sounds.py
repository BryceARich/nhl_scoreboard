import glob
import os
import struct
import tempfile
import unittest
import wave

from recipes import RECIPES
from render import render
from synth import RATE, normalize, seconds_of

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")


def gif_milliseconds(path):
    """A GIF's length: the sum of its frame delays (centiseconds)."""
    data = read_bytes(path)
    total, i = 0, data.find(b"\x21\xf9\x04")
    while i != -1:
        total += struct.unpack("<H", data[i + 4:i + 6])[0]
        i = data.find(b"\x21\xf9\x04", i + 1)
    return total * 10


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


class SoundsTest(unittest.TestCase):
    def test_every_sport_event_has_a_recipe(self):
        self.assertEqual(sorted(RECIPES["nhl"]), ["goal", "penalty_kill", "power_play", "win"])
        self.assertEqual(sorted(RECIPES["nfl"]), sorted(
            ["touchdown", "field_goal", "two_point", "safety", "interception", "fumble_recovery", "win"]))

    def test_each_clip_is_no_longer_than_its_shortest_animation(self):
        for sport, events in RECIPES.items():
            for event, recipe in events.items():
                pattern = "nfl/*/%s.gif" % event if sport == "nfl" else "*/%s.gif" % event
                gifs = glob.glob(os.path.join(REPO, "assets", "animations", pattern))
                self.assertTrue(gifs, "no animations for %s %s" % (sport, event))
                shortest = min(gif_milliseconds(g) for g in gifs)
                self.assertLessEqual(seconds_of(recipe()) * 1000, shortest, "%s %s" % (sport, event))

    def test_clips_are_audible_and_not_clipping(self):
        for sport, events in RECIPES.items():
            for event, recipe in events.items():
                samples = normalize(recipe())
                self.assertGreater(len(samples), RATE // 4)
                self.assertAlmostEqual(max(abs(s) for s in samples), 0.8, places=2)

    def test_render_writes_playable_mono_wavs_the_same_each_run(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            paths = render(a)
            render(b)
            self.assertEqual(len(paths), 11)
            for path in paths:
                with wave.open(path) as f:
                    self.assertEqual((f.getnchannels(), f.getsampwidth(), f.getframerate()), (1, 2, RATE))
                rel = os.path.relpath(path, a)
                self.assertEqual(read_bytes(path), read_bytes(os.path.join(b, rel)))


if __name__ == "__main__":
    unittest.main()
