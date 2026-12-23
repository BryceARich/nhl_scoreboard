"""A team's own win scene plays before the trophy lift, and changes nothing else.

    art/animations/.venv/bin/python -m unittest discover -s art/animations/tests -t art/animations
"""

import unittest
from unittest import mock

import football
import kit
import render
import tables

RED = (200, 0, 0)


def fake_scene(team):
    return [kit.canvas(team.main), kit.canvas(RED)]


def pixels(frames):
    return [frame.tobytes() for frame in frames]


class WinSceneTest(unittest.TestCase):
    def setUp(self):
        self.colors = tables.football_teams()["nfl/bills"]

    def build(self, name, event, scenes):
        with mock.patch.dict(football.WIN_SCENES, scenes, clear=True):
            return pixels(football.build(name, self.colors, event))

    def test_the_scene_comes_before_the_trophy_lift(self):
        lift = self.build("bills", "win", {})
        joined = self.build("bills", "win", {"bills": fake_scene})

        scene = fake_scene(football.scenes.Kit(*self.colors))
        self.assertEqual(joined, pixels(map(kit.cap, scene)) + lift)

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

    def test_every_team_scene_is_a_short_run_of_panel_frames(self):
        for name, scene in football.WIN_SCENES.items():
            with self.subTest(name=name):
                frames = scene(football.scenes.Kit(*tables.football_teams()[f"nfl/{name}"]))

                self.assertTrue(2.5 <= len(frames) * kit.FRAME_MS / 1000 <= 4.5)
                self.assertEqual({(f.mode, f.size) for f in frames}, {("RGB", (kit.W, kit.H))})


if __name__ == "__main__":
    unittest.main()
