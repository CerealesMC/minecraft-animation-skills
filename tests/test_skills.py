"""Run with python -m unittest discover -s tests -v. Integration tools are optional."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER = os.environ.get("BLENDER_BIN") or shutil.which("blender")
MEDIA = shutil.which("ffmpeg") and shutil.which("ffprobe")


def script(skill):
    folder = ROOT / "skills" / ("minecraft-" + skill) / "scripts"
    if skill == "animation":
        return folder / "contact.py"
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
        self.assertEqual(len(list(dest.iterdir())), 15)
        self.assertFalse(list(dest.rglob("*.sqlite3")))

    def test_project_install_and_unknown_name(self):
        args = [ROOT / "install.py", "--project", self.tmp]
        python(*args, "lighting", "unknown", ok=False)
        self.assertFalse((self.tmp / ".agents").exists())
        python(*args, "lighting")
        self.assertTrue(
            (self.tmp / ".agents/skills/minecraft-lighting/SKILL.md").is_file()
        )

    def test_two_clients_share_the_same_guides_and_helpers(self):
        args = [ROOT / "install.py", "--project", self.tmp, "--all", "--target", "both"]
        self.assertEqual(python(*args, "--dry-run").count("Would install"), 30)
        self.assertEqual(list(self.tmp.iterdir()), [])
        python(*args)
        codex = self.tmp / ".agents/skills"
        claude = self.tmp / ".claude/skills"
        self.assertEqual(len(list(codex.iterdir())), 15)
        self.assertEqual(len(list(claude.iterdir())), 15)
        for skill in claude.iterdir():
            guide = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: " + skill.name + "\n", guide)
            self.assertIn("description: ", guide)
            self.assertFalse((skill / "agents").exists())
            self.assertTrue((codex / skill.name / "agents/openai.yaml").is_file())
            for path in skill.rglob("*"):
                if path.is_file():
                    sibling = codex / path.relative_to(claude)
                    self.assertEqual(sibling.read_bytes(), path.read_bytes())
        for client in (codex, claude):
            location = client / "minecraft-vfx" / "assets"
            self.assertEqual(
                {p.name for p in location.iterdir()},
                {"Impact-Lights.jsx", "Logo-Landing.jsx"},
            )
        marker = claude / "minecraft-camera/SKILL.md"
        marker.write_text("custom instructions", encoding="utf-8")
        self.assertEqual(python(*args).count("Skipped existing"), 30)
        self.assertEqual(marker.read_text(encoding="utf-8"), "custom instructions")
        helper = claude / "minecraft-storyboard/scripts/timing.py"
        self.assertIn("24", python(helper, "--seconds", 1, "--fps", 24, "--json"))

    def test_standalone_archives_and_conflicts(self):
        tool = ROOT / "install.py"
        target = self.tmp / "uploads"
        args = [tool, "--all", "--zip-dir", target]
        python(*args, "--dry-run")
        self.assertFalse(target.exists())
        python(*args)
        self.assertEqual(len(list(target.glob("*.zip"))), 15)
        for path in target.iterdir():
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                prefix = path.stem + "/"
                self.assertIn(prefix + "SKILL.md", archive.namelist())
                for name in archive.namelist():
                    self.assertTrue(name.startswith(prefix))
                    self.assertNotIn("..", name)
                    self.assertNotIn("agents/", name)
                if path.stem == "minecraft-vfx":
                    for filename in ("Impact-Lights.jsx", "Logo-Landing.jsx"):
                        self.assertIn(prefix + "assets/" + filename, archive.namelist())
                elif path.stem == "minecraft-shot-atlas":
                    atlas = json.loads(archive.read(prefix + "assets/atlas.json"))
                    self.assertEqual(atlas["edition"], "workshop")
                    for row in atlas["shots"]:
                        self.assertIn(prefix + "assets/" + row["board"], archive.namelist())
                    self.assertIn(prefix + "assets/index.html", archive.namelist())
                elif path.stem == "minecraft-motion-templates":
                    self.assertIn(prefix + "assets/poses.json", archive.namelist())
                    self.assertIn(prefix + "assets/Impact-Timing.jsx", archive.namelist())
                elif path.stem == "minecraft-animation":
                    self.assertEqual(set(archive.namelist()), {prefix + p for p in
                                     ("SKILL.md", "scripts/contact.py", "scripts/sole.py")})
                elif path.stem == "minecraft-pose-check":
                    self.assertEqual(set(archive.namelist()), {prefix + p for p in
                                     ("SKILL.md", "scripts/pose_check.py", "scripts/review.py")})
                elif path.stem == "minecraft-sound-sync":
                    self.assertIn(prefix + "assets/cues.csv", archive.namelist())
                else:
                    self.assertEqual(len(archive.namelist()), 2)
        self.assertEqual(python(*args).count("Skipped existing"), 15)
        python(*args, "--target", "both", ok=False)
        python(tool, "--target", "both", "--dest", self.tmp, "camera", ok=False)

    def test_ae_study_keys_and_script_syntax(self):
        jsx = ROOT / "skills/minecraft-vfx/assets/Impact-Lights.jsx"
        source = jsx.read_text(encoding="ascii")
        coords = json.loads(re.search(r"var path = (\[.*?\]);", source, re.S)[1])
        self.assertEqual(len(coords), 181)
        self.assertEqual(coords[0], coords[-1])
        self.assertIn("[23,15.4]", source)
        self.assertIn("[135,11.2]", source)
        if shutil.which("node"):
            subprocess.run(["node", "--check"], input=source.encode("ascii"), check=True)

    def test_logo_landing_timing_and_rest(self):
        jsx = ROOT / "skills/minecraft-vfx/assets/Logo-Landing.jsx"
        source = jsx.read_text(encoding="ascii")
        tracks = {}
        for key in ("zoom", "drift", "tilt", "alpha"):
            values = json.loads(re.search(r"var " + key + r" = (\[.*?\]);", source, re.S)[1])
            self.assertEqual(values[0][0], 0)
            times = [row[0] for row in values]
            self.assertEqual(times, sorted(set(times)))
            tracks[key] = values
        self.assertEqual(len(tracks["zoom"]), 18)
        self.assertEqual(len(tracks["drift"]), 13)
        peak = max(tracks["zoom"], key=lambda p: p[1])
        self.assertEqual(peak[0], 10)
        self.assertAlmostEqual(peak[1] / tracks["zoom"][-1][1], 1.0875, places=4)
        self.assertEqual(tracks["drift"][-1], [86, 0, 0])
        self.assertEqual(tracks["tilt"][-1], [86, 0])
        self.assertEqual(tracks["alpha"][-1], [5, 1])
        self.assertNotIn("w.close(2)", source)
        if shutil.which("node"):
            subprocess.run(["node", "--check"], input=source.encode("ascii"), check=True)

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
    @classmethod
    def setUpClass(cls):
        # No source film is needed. Dark patch, moving mark and one contact click.
        tmp = tempfile.TemporaryDirectory(prefix="media checks ")
        cls.addClassCleanup(tmp.cleanup)
        cls.clip = Path(tmp.name) / "sample.mov"
        run(
            "ffmpeg", "-nostdin", "-v", "error", "-n",
            "-f", "lavfi", "-i", "color=gray:size=384x216:rate=30:duration=6",
            "-f", "lavfi", "-i", "color=white:size=32x16:rate=30:duration=6",
            "-f", "lavfi", "-i",
            "aevalsrc=if(between(n\\,35200\\,35350)\\,0.78\\,0):s=48000:d=6",
            "-filter_complex", "[0]drawbox=x=145:y=68:w=54:h=48:color=black:t=fill[d];"
            "[d][1]overlay=x=2*n:y=180[v]",
            "-map", "[v]", "-map", "2:a", "-c:v", "libx264",
            "-crf", "8", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ac", "2",
            cls.clip,
        )

    def test_export(self):
        args = [
            script("vfx"),
            self.clip,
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
        python(script("vfx"), self.clip, "--fps", 25, ok=False)

    def test_sound(self):
        event = json.loads(python(script("sound"), self.clip, "--frame", 23, "--json"))
        self.assertAlmostEqual(event["track_time_s"], 22 / 30, places=5)
        self.assertLess(abs(event["offset_ms"]), 12)

    def test_light(self):
        args = [
            script("lighting"),
            self.clip,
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
