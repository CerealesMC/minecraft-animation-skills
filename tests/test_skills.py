"""Run with python -m unittest discover -s tests -v. Integration tools are optional."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIP = ROOT / "media" / "la-fugueuse.mp4"
BLENDER = os.environ.get("BLENDER_BIN") or shutil.which("blender")
MEDIA = shutil.which("ffmpeg") and shutil.which("ffprobe")


def script(skill):
    folder = ROOT / "skills" / ("minecraft-" + skill) / "scripts"
    [entry] = folder.glob("*.py")
    return entry


def run(*args, ok=True):
    p = subprocess.run(
        [str(v) for v in args],
        capture_output=True,
        check=False,
        encoding="utf-8",
        errors="replace",
        cwd=ROOT,
        timeout=120,
        env=dict(os.environ, PYTHONUTF8="1"),
    )
    if ok != (p.returncode == 0):
        raise AssertionError(
            f"{p.args} returned {p.returncode}\n{p.stdout[-500:]}\n{p.stderr[-500:]}"
        )
    return p.stdout


def python(tool, *args, ok=True):
    return run(sys.executable, "-B", tool, *args, ok=ok)


class LocalChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="shot checks ")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_install_is_selective_and_preserves_edits(self):
        dest = self.tmp / "tools"
        args = [ROOT / "install.py", "--dest", dest]
        python(*args, "--dry-run", "--all")
        self.assertFalse(dest.exists())
        python(*args, "camera", "minecraft-animation")
        self.assertEqual(len(list(dest.iterdir())), 2)
        edited = dest / "minecraft-camera" / "SKILL.md"
        edited.write_text("Local edit", encoding="utf-8")
        python(*args, "--production")
        self.assertEqual(len(list(dest.iterdir())), 7)
        self.assertEqual(edited.read_text(encoding="utf-8"), "Local edit")
        python(*args, "--all")
        self.assertEqual(len(list(dest.iterdir())), 8)
        self.assertFalse(list(dest.rglob("*.sqlite3")))

    def test_project_install_and_unknown_name(self):
        args = [ROOT / "install.py", "--project", self.tmp]
        python(*args, "lighting", "unknown", ok=False)
        self.assertFalse((self.tmp / ".agents").exists())
        python(*args, "lighting")
        self.assertTrue(
            (self.tmp / ".agents/skills/minecraft-lighting/SKILL.md").is_file()
        )

    def test_marker_timing_and_file_protection(self):
        jsx = self.tmp / "markers.jsx"
        args = [
            script("storyboard"),
            "--fps",
            30,
            "--seconds",
            6,
            "--shot",
            "1|Start",
            "--shot",
            "56|End",
            "--marker",
            "76|Snap",
            "--json",
            "--ae",
            jsx,
        ]
        result = json.loads(python(*args))
        self.assertEqual([p["frames"] for p in result["shots"]], [55, 125])
        self.assertEqual(result["markers"][0]["seconds"], 2.5)
        self.assertIn('[75, "Snap"]', jsx.read_text(encoding="ascii"))
        before = jsx.read_bytes()
        python(*args, ok=False)
        self.assertEqual(jsx.read_bytes(), before)

    def test_fractional_rate_and_invalid_markers(self):
        args = [
            script("storyboard"),
            "--fps",
            "24000/1001",
            "--seconds",
            "10.01",
            "--json",
        ]
        self.assertEqual(json.loads(python(*args))["frames"], 240)
        python(*args, "--marker", "241|Too late", ok=False)
        python(*args, "--shot", "1|A", "--shot", "1|B", ok=False)

    def test_notebook_scope_and_history(self):
        db = self.tmp / "notes.sqlite3"

        def note(project, *args, ok=True):
            value = python(
                script("shot-notes"),
                "--db",
                db,
                "--project",
                project,
                "--json",
                *args,
                ok=ok,
            )
            if ok:
                return json.loads(value)

        self.assertEqual(note("Hill", "find", "rail"), [])
        self.assertFalse(db.exists())
        add = ["add", "--topic", "camera", "--type", "trial"]
        self.assertEqual(note("Hill", *add, "Hold at the rail")["id"], 1)
        self.assertFalse(note("Port", "find", "rail"))
        note("Port", *add, "Pan first", "--replaces", 1, ok=False)
        note("Hill", *add, "Start on the rail", "--replaces", 1)
        self.assertEqual([n["id"] for n in note("hill", "find", "rail")], [2])
        self.assertEqual(note("Hill", "find", "--history")[1]["replaced_by"], 2)


@unittest.skipUnless(MEDIA, "FFmpeg and FFprobe required")
class MediaChecks(unittest.TestCase):
    def test_export(self):
        args = [
            script("vfx"),
            CLIP,
            "--fps",
            30,
            "--frames",
            180,
            "--loop",
            "--audio",
            "--json",
        ]
        data = json.loads(python(*args))
        self.assertEqual(data["frames"], 180)
        self.assertEqual(data["warnings"], [])
        self.assertGreater(data["seam"]["last_to_first"], 0)
        python(script("vfx"), CLIP, "--fps", 25, ok=False)

    def test_sound(self):
        event = json.loads(python(script("sound"), CLIP, "--frame", 23, "--json"))
        self.assertAlmostEqual(event["track_time_s"], 22 / 30, places=5)
        self.assertLess(abs(event["offset_ms"]), 12)

    def test_light(self):
        args = [
            script("lighting"),
            CLIP,
            "--frames",
            109,
            110,
            111,
            "--subject",
            42,
            38,
            6,
            9,
            "--background",
            60,
            38,
            6,
            9,
            "--json",
        ]
        values = json.loads(python(*args))
        self.assertEqual([v["frame"] for v in values], [109, 110, 111])
        self.assertTrue(all(v["delta"] < 0 for v in values))


@unittest.skipUnless(BLENDER, "Set BLENDER_BIN or put Blender 5.x on PATH")
class SceneChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="scene checks ")
        cls.addClassCleanup(tmp.cleanup)
        cls.scene = Path(tmp.name) / "test shot.blend"
        cls.cmd = [
            BLENDER,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            1,
            "-P",
        ]
        run(*cls.cmd, ROOT / "tests/blender_fixture.py", "--", cls.scene)
        cls.original = cls.scene.read_bytes()

    def read(self, skill, *args):
        raw = run(*self.cmd, script(skill), "--", self.scene, *args, "--json")
        self.assertEqual(self.scene.read_bytes(), self.original)
        return json.loads(raw.split("REPORT_JSON ")[1].splitlines()[0])

    def test_mobile_plant(self):
        data = self.read("animation", "--bone", "Foot", "--support", "Deck")
        self.assertAlmostEqual(data["maxima"]["displacement"]["value"], 0, places=5)

    def test_between_frames(self):
        # The visor is fully enclosed at 3.5. Only finer samples catch its surfaces crossing.
        args = (
            "animation",
            "--bone",
            "Foot",
            "--prop",
            "Lever",
            "--obstacle",
            "Visor",
            "--subdivisions",
        )
        coarse = self.read(*args, 4)
        self.assertIn(3.5, coarse["bounds_only"]["Visor"])
        fine = self.read(*args, 8)
        hits = fine["intersections"]["Visor"]
        self.assertIn(3.375, hits)
        self.assertIn(3.625, hits)
        self.assertTrue(all(v % 1 for v in hits))

    def test_shot_boundary(self):
        data = self.read("camera", "--target", "Deck", "--locked", 1)
        self.assertEqual(data["summary"]["animated"]["cuts"], [6])
        self.assertEqual(data["summary"]["locked"]["outside"], 5)
        self.assertNotIn("px_per_frame", data["tracks"]["animated"][5])

    def test_missing_texture(self):
        data = self.read("assets", "--object", "Visor")
        self.assertEqual(data["missing_images"], ["Missing"])
        self.assertEqual(data["no_default_uv"], ["Visor"])
        self.assertEqual(data["other_filters"], ["Missing"])


if __name__ == "__main__":
    unittest.main()
