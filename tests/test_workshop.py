"""Check the seven workshop skills using only bundled examples and tiny fixtures."""
from array import array
import json
import math
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

from test_skills import BLENDER, MEDIA, ROOT, run, python, script

SKILLS = ROOT / "skills"
ATLAS = SKILLS / "minecraft-shot-atlas"
AT = ATLAS / "scripts"
MOTION = SKILLS / "minecraft-motion-templates"
POSES = MOTION / "assets/poses.json"
FIND = AT / "find.py"
BUILD = AT / "build_board.py"
READER = AT / "reader.py"
LIB = json.loads(POSES.read_text(encoding="utf8"))


class Scratch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="shot workshop ")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)


class Workshop(Scratch):
    def test_install_one_group(self):
        args = [ROOT / "install.py", "--workshop", "--project", self.tmp, "--target", "both"]
        self.assertEqual(python(*args).count("Installed"), 14)
        self.assertEqual(python(*args).count("Skipped"), 14)
        for client in (".claude", ".agents"):
            atlas = self.tmp / client / "skills" / ATLAS.name
            self.assertIn("OK workshop", python(atlas / "scripts/find.py", "--check"))
            self.assertFalse(list(atlas.rglob("*.blend")) or list(atlas.rglob("*.mp4")))
        python(*args, "camera", ok=False)
        python(*args, "--production", ok=False)

    def test_read_selected_studies(self):
        self.assertIn("OK workshop 5 sources", python(FIND, "--check"))
        for query, shot in [("flèche contre épée", "blade-contact"), ("eau aile virage", "wing-skim"),
                            ("marteau prise", "raised-hammer")]:
            records = json.loads(python(FIND, query, "--json"))
            self.assertLessEqual(len(records), 2)
            self.assertEqual(records[0]["id"], shot)
            self.assertTrue((ATLAS / "assets" / records[0]["board"]).is_file())
        result = json.loads(python(FIND, "--id", "blade-contact", "--details", "--json"))[0]
        self.assertEqual(result["frames"], [264, 265, 268])
        self.assertAlmostEqual(result["seconds"][1], 8.8, places=3)
        self.assertEqual(result["template"], "parry")
        self.assertEqual(json.loads(python(FIND, "unknownxyz", "--json")), [])
        python(FIND, "--id", "unknown", ok=False)
        python(FIND, "turn", "--limit", "0", ok=False)

    def test_stride_clock_and_gaze(self):
        for query, name in (("regard louche", "soft-glance"), ("caneton imitation", "duck-echo")):
            self.assertEqual(json.loads(python(FIND, query, "--json"))[0]["id"], name)
        gaze = json.loads(python(FIND, "--id", "soft-glance", "--details", "--json"))[0]
        self.assertEqual(gaze["template"], "glance")
        step = json.loads(python(FIND, "--id", "sole-roll", "--details", "--json"))[0]
        self.assertEqual(step["template"], "stride")
        self.assertEqual(step["frames"], [21, 32, 44])
        for f, sec in zip(step["frames"], step["seconds"]):
            self.assertAlmostEqual(sec, (f - 1) / 60, places=3)

    def test_reader_and_archive_agree(self):
        folder = ATLAS / "assets"
        page = (folder / "index.html").read_text(encoding="utf8")
        data = json.loads((folder / "atlas.json").read_text(encoding="utf8"))
        self.assertEqual(json.loads(re.search(r'<script id="library"[^>]*>(.*?)</script>', page, re.S)[1]), data)
        self.assertEqual(json.loads(re.search(r'<script [^>]*id="motions"[^>]*>(.*?)</script>', page, re.S)[1]), LIB)
        self.assertTrue(all("url" not in row and row["kind"] == "study" for row in data["sources"]))
        self.assertTrue(all((SKILLS / row["skill"] / "SKILL.md").is_file() for row in data["shots"]))
        python(READER, folder / "atlas.json", ok=False)

    def test_invalid_or_missing_image(self):
        doc = json.loads((ATLAS / "assets/atlas.json").read_text(encoding="utf8"))
        path = self.tmp / "atlas.json"
        doc["shots"] = [doc["shots"][0]]
        row = doc["shots"][0]
        photo = self.tmp / row["board"]
        photo.parent.mkdir()
        path.write_text(json.dumps(doc), encoding="utf8")
        python(FIND, "--index", path, "--check", ok=False)
        photo.write_bytes(b"\xff\xd8Damaged image")
        python(FIND, "--index", path, "--check", ok=False)
        row["board"] = "../invalid.jpg"
        path.write_text(json.dumps(doc), encoding="utf8")
        python(FIND, "--index", path, "--list", ok=False)

    @unittest.skipUnless(MEDIA, "FFmpeg required")
    def test_personal_sheet_and_snapshot(self):
        clip = self.tmp / "three.mov"
        run("ffmpeg", "-v", "error", "-n", "-f", "lavfi", "-i", "testsrc2=size=64x48:rate=30",
            "-frames:v", "6", "-c:v", "libx264", clip)
        folder = self.tmp / "custom"
        path = folder / "atlas.json"
        label = "A </script> & B"
        args = [BUILD, clip, "--out", folder, "--title", label]
        python(*args, "--id", "one", "--frames", 6, 1, 2)
        self.assertFalse(list(folder.glob("*.mov")))
        self.assertEqual(len(list((folder / "boards").glob("*.jpg"))), 1)
        row = json.loads(python(FIND, "--index", path, "--id", "one", "--json"))[0]
        for a, b in zip(row["seconds"], (5/30, 0, 1/30)):
            self.assertAlmostEqual(a, b, places=5)
        before = path.read_bytes()
        python(*args, "--append", "--id", "one", "--frames", 1, 2, 3, ok=False)
        python(*args, "--append", "--id", "bad", "--frames", 1, 2, 12, ok=False)
        self.assertEqual(before, path.read_bytes())
        python(*args, "--append", "--id", "two", "--frames", 2, 3, 4)
        self.assertEqual(len(json.loads(path.read_text(encoding="utf8"))["shots"]), 2)
        html = Path(python(READER, path, "--lang", "fr").strip())
        text = html.read_text(encoding="utf8")
        self.assertNotIn(label, text)
        self.assertNotIn("blade-contact", text)
        self.assertNotIn(clip.name, text)
        self.assertIn('"language":"fr"', text)
        self.assertEqual(html, Path(python(READER, path, "--lang", "fr").strip()))

    def test_eye_lead_and_rate(self):
        act = script("acting")
        for mode in ("notice", "commit", "recoil"):
            args = [act, "--mode", mode, "--cue", "22", "--turn", "-35"]
            fast = json.loads(python(*args, "--fps", "60"))["channels"]
            base = json.loads(python(*args, "--fps", "30"))["channels"]
            self.assertEqual(len(base), 5)
            self.assertLess(base["eyes_local_deg"][1][1], 0)
            self.assertEqual(base["head_world_deg"][-1][1], -35)
            self.assertEqual(max(v for _, v in base["close"]), 1)
            for name, keys in base.items():
                self.assertEqual(fast[name], [[22+2*(f-22), v] for f, v in keys])
            if mode == "notice":
                self.assertLess(base["eyes_local_deg"][1][0], base["head_world_deg"][1][0])
            out = self.tmp / (mode + ".json")
            data = json.loads(python(*args, "--no-blink", "--out", out, "--fps", "24000/1001"))
            self.assertEqual(json.loads(out.read_bytes()), data)
            self.assertEqual(data["channels"]["close"], [[22, 0]])
            python(*args, "--out", out, ok=False)
        python(act, "--cue", 25, "--turn", 50, "--speed", 0, ok=False)
        python(act, "--cue", 25, "--turn", "nan", ok=False)

    def test_contact_at_audio_sample(self):
        sheet = self.tmp / "cues.csv"
        header = "cue,frame,file,anchor_ms,gain_db,pan,bias_ms\n"
        pcm = array("h", [0]*960)
        pcm[480] = 14300
        if sys.byteorder == "big":
            pcm.byteswap()
        with wave.open(str(self.tmp / "impact.wav"), "wb") as f:
            f.setparams((1, 2, 48000, 0, "NONE", ""))
            f.writeframes(pcm.tobytes())
        sheet.write_text(header+"contact,7,impact.wav,10,0,0,1\n", encoding="ascii")
        folder = self.tmp / "result"
        args = [script("sound-sync"), sheet, "--fps", "24000/1001", "--frames", 16, "--stems"]
        python(*args, "--out", folder)
        document = json.loads((folder / "timing.json").read_text(encoding="utf8"))
        self.assertEqual(document["cues"][0]["target_sample"], 6*2002+48)
        for name in ("review.wav", "cue-contact.wav"):
            with wave.open(str(folder / name), "rb") as wav:
                self.assertEqual(wav.getnframes(), 16*2002)
                wav.setpos(6*2002+47)
                self.assertEqual(struct.unpack("<6h", wav.readframes(3)), (0, 0, 14300, 14300, 0, 0))
        python(*args, "--out", folder, ok=False)
        sheet.write_text(header+"cue,7,../other.wav,0,0,0,0\n", encoding="ascii")
        python(*args, "--out", self.tmp / "bad", "--clicks", ok=False)

    def test_click_map(self):
        cues = SKILLS / "minecraft-sound-sync/assets/cues.csv"
        out = self.tmp / "marks"
        python(script("sound-sync"), cues, "--fps", 30, "--frames", 540, "--clicks", "--out", out)
        mix = json.loads((out / "timing.json").read_bytes())
        self.assertEqual(mix["samples"], 864000)
        self.assertEqual(next(e for e in mix["cues"] if e["cue"]=="parry")["target_sample"], 422400)

    def test_pose_data_and_js(self):
        self.assertEqual(set(LIB["lessons"]), {"bank", "parry", "strike", "relay", "stride", "glance"})
        for item in LIB["lessons"].values():
            times = [r[0] for r in item["tracks"]["Framing"]]
            self.assertEqual(times, sorted(set(times)))
            self.assertEqual([times[0], times[-1]], item["range"])
            for name, track in item["tracks"].items():
                self.assertEqual(times, [r[0] for r in track])
                for row in track:
                    self.assertEqual(len(row), 11)
                    self.assertAlmostEqual(sum(v*v for v in row[4:8]), 1, places=4)
                    self.assertTrue(all(math.isfinite(v) for v in row))
        source = (MOTION / "assets/Impact-Timing.jsx").read_bytes()
        self.assertIn(b"Peak light", source)
        if shutil.which("node"):
            subprocess.run(["node", "--check"], input=source, check=True)


@unittest.skipUnless(BLENDER, "Set BLENDER_BIN or put Blender 5.x on PATH")
class PracticeScene(Scratch):
    def launch(self, skill, *args, scene=None, ok=True):
        command = [BLENDER, "-b", "--factory-startup", "--disable-autoexec"]
        if scene:
            command.append(scene)
        return run(*command, "--python-exit-code", 1, "-P", script(skill), "--", *args, ok=ok)

    def study(self, lesson, *args):
        result = self.tmp / (lesson + ".blend")
        self.launch("motion-templates", lesson, "--out", result, *args)
        self.assertTrue(result.is_file())
        return result

    def test_retimed_study_and_guide(self):
        src = self.tmp / "parry.poses.json"
        dataset = {**LIB, "lessons": {"parry": LIB["lessons"]["parry"]}}
        src.write_text(json.dumps(dataset), encoding="utf8")
        scene = self.study("parry", "--poses", src, "--start", 1, "--stretch", 2)
        before = scene.read_bytes()
        out = self.tmp / "result.json"
        args = ["continuity", "--range", 1, 61, "--pair", "Blade", "Bolt"]
        self.launch(*args, "--out", out, "--first", 33, scene=scene)
        self.assertEqual(json.loads(out.read_bytes())["pairs"][0]["first"], 33)
        self.launch(*args, "--clear", scene=scene, ok=False)
        guide = self.tmp / "with guide.blend"
        self.launch("acting", "--cue", 15, "--turn", -25, "--copy", guide, scene=scene)
        self.assertTrue(guide.is_file())
        verify = (
            "import bpy as b; g=b.data.objects['Acting guide']; "
            "assert g.hide_render and g.animation_data.action; "
            "s=b.context.scene; s.frame_set(15); assert abs(g['head_world_deg'])<.001; "
            "s.frame_set(31); assert abs(g['head_world_deg']+25)<.001; "
            "assert any(m.frame==33 for m in s.timeline_markers)"
        )
        run(BLENDER, "-b", "--factory-startup", "--disable-autoexec",
            guide, "--python-exit-code", 1, "--python-expr", verify)
        self.launch("acting", "--cue", 15, "--turn", -25, "--copy", guide, scene=scene, ok=False)
        self.assertEqual(scene.read_bytes(), before)

    def test_contact_and_lamps(self):
        scene = self.study("strike")
        before = scene.read_bytes()
        self.launch("continuity", "--range", 8, 43, "--pair", "Hammer", "Target",
                    "--first", 23, scene=scene)
        out = self.tmp / "comparison"
        args = ["lighting-passes", "--frames", 23, "--out", out, "--scale", 10,
                "--samples", 2, "--step", "key=Cool softbox"]
        self.launch(*args, "--step", "two=Cool*", scene=scene, ok=False)
        self.launch(*args, "--step", "rim=Amber edge", scene=scene)
        rows = json.loads((out / "passes.json").read_bytes())["comparisons"]
        self.assertEqual([r["step"] for r in rows[0]["images"]], ["base", "key", "rim"])
        images = [(out / r["file"]).read_bytes() for r in rows[0]["images"]]
        self.assertTrue(all(x.startswith(b"\x89PNG") for x in images))
        self.assertGreater(len(set(images)), 1)
        self.assertEqual(scene.read_bytes(), before)

    def test_glance_guide(self):
        data = LIB["lessons"]["glance"]
        exported = self.tmp / "glance.poses.json"
        exported.write_text(json.dumps({**LIB, "lessons": {"glance": data}}), "utf8")
        scene = self.study("glance", "--poses", exported, "--start", 1, "--stretch", 2)
        code = self.tmp / "check.py"
        code.write_text("""
import bpy
s = bpy.context.scene
assert (s.render.fps, s.frame_start, s.frame_end) == (60, 1, 129)
g, b, h = (s.objects[name] for name in ("Gaze", "Blink", "Head"))
assert g.parent == b and b.parent == h
def pose(frame):
    s.frame_set(1 + 2 * (frame - 511))
    return (g.location.x, b.scale.z, tuple(h.rotation_quaternion), s.objects["Mouth"].scale.z)
assert pose(525)[1] < .04 and pose(535)[1] == 1
before, eyes, head = (pose(n) for n in (545, 550, 563))
assert eyes[0] < before[0] and eyes[2] == before[2] and head[2] != eyes[2]
assert head[3] > 2 * eyes[3]
for f in range(1, 130):
    s.frame_set(f)
    assert abs(g.location.x) + .141 / 2 <= .362 / 2
""", "utf8")
        run(BLENDER, "-b", "--factory-startup", "--disable-autoexec", scene,
            "--python-exit-code", 1, "-P", code)

    def test_stride_contact(self):
        scene = self.study("stride", "--start", 1, "--stretch", 2)
        result = self.tmp / "plant.json"
        sole = SKILLS / "minecraft-animation/scripts/sole.py"
        run(BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", 1,
            "-P", sole, "--", scene, "--mesh", "Lead boot", "--start", 1, "--end", 47,
            "--subdivisions", 2, "--out", result)
        report = json.loads(result.read_text("utf8"))
        self.assertEqual(report["samples"], 93)
        self.assertEqual([x["state"] for x in report["intervals"]], ["contact"])
        self.assertIn(23, report["intervals"][0]["edge_changes"])
        self.assertLess(report["largest_drift"], .0001)

    def test_bank_relay_and_errors(self):
        for key in ("bank", "relay"):
            scene = self.study(key)
            old = scene.read_bytes()
            self.launch("motion-templates", key, "--out", scene, ok=False)
            self.assertEqual(old, scene.read_bytes())
        self.launch("motion-templates", "bank", "--out", self.tmp / "bad.blend",
                    "--poses", POSES, ok=False)
