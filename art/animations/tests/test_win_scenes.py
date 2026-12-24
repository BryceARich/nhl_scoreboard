"""A team's own win scene plays before the trophy lift, and changes nothing else.

    art/animations/.venv/bin/python -m unittest discover -s art/animations/tests -t art/animations
"""

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageSequence

import football
import kit
import render
import tables

RED = (200, 0, 0)
EDGE_PIXELS = 4  # a frame; Pillow fills some shape edges differently on the Mac and on Linux
ASSETS = Path(__file__).resolve().parents[3] / "assets" / "animations" / "nfl"
CARD = 40  # the card frames every win ends on unchanged; a scene may still drift over the first few


def fake_scene(team, lift):
    """Two frames of its own, the second standing over the lift's first ten."""
    return [kit.canvas(team.main), kit.canvas(RED)] + lift[10:]


def pixels(frames):
    return [frame.tobytes() for frame in frames]


def shown(path):
    """Each frame of a GIF file as shown: its pixels and how long it stays."""
    with Image.open(path) as gif:
        return [(f.convert("RGB").tobytes(), f.info.get("duration")) for f in ImageSequence.Iterator(gif)]


def same_drawing(a, b):
    """Whether two shown GIFs match, but for the odd edge pixel that machines round differently."""
    if [time for _, time in a] != [time for _, time in b]:
        return False
    return all(sum(x[i : i + 3] != y[i : i + 3] for i in range(0, len(x), 3)) <= EDGE_PIXELS for (x, _), (y, _) in zip(a, b))


class WinSceneTest(unittest.TestCase):
    def setUp(self):
        self.colors = tables.football_teams()["nfl/bills"]

    def build(self, name, event, scenes):
        with mock.patch.dict(football.WIN_SCENES, scenes, clear=True):
            return pixels(football.build(name, self.colors, event))

    def test_the_scene_takes_over_where_it_leaves_the_lift(self):
        lift = self.build("bills", "win", {})
        joined = self.build("bills", "win", {"bills": fake_scene})

        own = fake_scene(football.scenes.Kit(*self.colors), [])
        self.assertEqual(joined, pixels(map(kit.cap, own)) + lift[10:])

    def test_no_other_event_or_team_changes(self):
        for name, event in [("bills", "touchdown"), ("jets", "win")]:
            with self.subTest(name=name, event=event):
                self.assertEqual(
                    self.build(name, event, {"bills": fake_scene}),
                    self.build(name, event, {}),
                )

    def test_a_scene_for_an_unknown_team_stops_the_drawing(self):
        with mock.patch.dict(football.WIN_SCENES, {"bils": fake_scene}):
            with self.assertRaisesRegex(ValueError, "bils"):
                list(render.jobs())

    def test_every_team_win_is_panel_frames_that_end_on_the_card(self):
        for name, scene in football.WIN_SCENES.items():
            with self.subTest(name=name):
                team = football.scenes.Kit(*tables.football_teams()[f"nfl/{name}"])
                lift = [kit.cap(frame) for frame in football.EVENTS["win"](team)]
                frames = scene(team, list(lift))

                added = (len(frames) - len(lift)) * kit.FRAME_MS / 1000
                self.assertTrue(1.5 <= added <= 5.5, f"adds {added:.1f} s")
                self.assertEqual({(f.mode, f.size) for f in frames}, {("RGB", (kit.W, kit.H))})
                self.assertEqual(pixels(map(kit.cap, frames[-CARD:])), pixels(lift[-CARD:]))

    def test_every_committed_scene_gif_is_up_to_date(self):
        for name in football.WIN_SCENES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                drawn = Path(folder) / "win.gif"
                kit.save(football.build(name, tables.football_teams()[f"nfl/{name}"], "win"), drawn)

                self.assertTrue(same_drawing(shown(drawn), shown(ASSETS / name / "win.gif")), "run render.py --sport nfl")


if __name__ == "__main__":
    unittest.main()
