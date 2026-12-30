"""Regression cases for bend, grip, occlusion, camera cuts and local review."""
from html.parser import HTMLParser
import json
import tempfile
from pathlib import Path
import unittest

from test_skills import BLENDER, MEDIA, ROOT, python, run

TOOLS = ROOT / "skills" / "minecraft-pose-check" / "scripts"
BOARD = TOOLS / "review.py"


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.n = 0

    def handle_starttag(self, tag, attrs):
        if tag == "img" and dict(attrs)["src"].startswith("data:image/jpeg;base64,"):
            self.n += 1


def fixture():
    return dict(schema="arm-review-1", aspect=1.777778, fps=30, first=3, last=5, subdivisions=1,
                checks=dict(wrist=48), warnings=[], samples=[
                    dict(frame=n, side="left", wrist=x, elbow=20, flags=["wrist"] if x else [],
                         xy=[[0, .2], [.3, .2], [.5, .2], [.5, .5]]) for n, x in [(3, 0), (4, 90), (5, 0)]
                ])


class Review(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="pose board ")
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.input = self.folder / "local secret.json"
        self.out = self.folder / "review.html"
        self.input.write_text(json.dumps(fixture()), encoding="utf8")

    def test_local_only(self):
        args = [BOARD, self.input, "--frames", "4", "--output", self.out]
        python(*args)
        doc = self.out.read_text("utf8")
        self.assertIn("90.0°", doc)
        self.assertIn('class="bones"', doc)
        self.assertNotIn(self.input.name, doc)
        self.assertNotIn("https:", doc)
        python(*args, ok=False)
        self.assertEqual(doc, self.out.read_text("utf8"))

    def test_invalid_or_mismatched(self):
        for bad in ["1", "3,3", "5.25", "4,,5"]:
            python(BOARD, self.input, "--frames", bad, "--output", self.out, ok=False)
        other = self.folder / "other.json"
        for v in [dict(fps=60), dict(subdivisions=2), dict(first=1), dict(checks=dict(wrist=52))]:
            other.write_text(json.dumps({**fixture(), **v}), encoding="utf8")
            python(BOARD, self.input, "--other", other, "--output", self.out, ok=False)
        self.assertFalse(self.out.exists())

    @unittest.skipUnless(MEDIA, "FFmpeg and FFprobe are optional")
    def test_matched_stills(self):
        clip = self.folder / "native.mp4"
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30",
            "-frames:v", 3, "-c:v", "libx264", clip)
        args = [BOARD, self.input, "--movie", clip, "--other", self.input, "--other-movie", clip,
                "--output", self.out, "--lang", "fr"]
        python(*args, ok=False)
        python(*args, "--first", 3)
        doc = self.out.read_text("utf8")
        self.assertIn("APRÈS", doc)
        self.assertIn("Pic à l’image 4", doc)
        parser = Images()
        parser.feed(doc)
        self.assertEqual(parser.n, 6)


@unittest.skipUnless(BLENDER, "Set BLENDER_BIN or put Blender 5.x on PATH")
class PoseCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="pose scan ")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.scene = Path(cls.tmp.name) / "lift.blend"
        cls.cmd = [BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", 1, "-P"]
        run(*cls.cmd, ROOT / "tests" / "pose_fixture.py", "--", cls.scene)
        cls.args = [*cls.cmd, TOOLS / "pose_check.py", "--", cls.scene]

    def data(self, *args):
        text = run(*self.args, *args, "--json")
        return json.loads(text.split("REPORT_JSON ", 1)[1].splitlines()[0])

    def test_arm_and_cut(self):
        data = self.data()
        self.assertEqual(data["total"], 16)
        left, right = data["samples"][::2], data["samples"][1::2]
        self.assertAlmostEqual(left[3]["wrist"], 90, delta=.05)
        self.assertIn("screen_fold", left[3]["flags"])
        self.assertIn("snap", left[3]["flags"])
        self.assertNotIn("snap", left[6]["flags"])
        self.assertEqual(max(q["wrist"] for q in right), 0)
        self.assertFalse(any(q["flags"] for q in right))

    def test_grip_and_obstacles(self):
        dst = Path(self.tmp.name) / "pose.json"
        original = self.scene.read_bytes()
        data = self.data("--rig", "Guard", "--side", "left", "--prop", "Sword", "--grip", 0, 0, 0,
                         "--torso", "Chest", "--avoid", "Player", "--avoid", "Rock",
                         "--collision", "Sword", "Rock", "--out", dst, "--subdivisions", 4)
        self.assertEqual(json.loads(dst.read_text("utf8")), data)
        self.assertEqual(self.scene.read_bytes(), original)
        self.assertEqual(data["total"], 29)
        q = data["samples"]
        self.assertIn("obstacle_1", q[0]["flags"])
        self.assertIn("on_body", q[0]["flags"])
        self.assertIn("wrist", q[12]["flags"])
        self.assertNotIn("grip_drift", q[12]["flags"])
        self.assertIn("grip_turn", q[12]["flags"])
        for key in ("obstacle_2", "contact", "grip_drift", "reach"):
            self.assertIn(key, q[-1]["flags"])
        self.assertEqual([w["peak"] for w in data["warnings"] if w["issue"] == "wrist"], [4, 6.75, 7])
        # The cut splits a continuous fold into the outgoing and incoming camera views.
        self.assertNotEqual(q[23]["shot"], q[24]["shot"])

    def test_bad_settings(self):
        for args in [("--prop", "Sword"), ("--side", "left", "--chain", "bad", "axis", "name"),
                     ("--start", "6", "--end", "4"), ("--avoid", "Chest")]:
            run(*self.args, *args, ok=False)
