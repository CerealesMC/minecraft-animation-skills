import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "minecraft-animation" / "scripts" / "sole.py"
spec = importlib.util.spec_from_file_location("sole", SCRIPT)
sole = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sole)
BLENDER = os.environ.get("BLENDER_BIN") or shutil.which("blender")


def sample(t, heel, toe, x=0.0):
    return t, {0: (x, 0, heel), 1: (x, 1, heel), 2: (x + 1, 0, toe), 3: (x + 1, 1, toe)}


class Plant(unittest.TestCase):
    def test_roll_does_not_invent_drift(self):
        report = sole.analyze([sample(1, 0, .4), sample(2, 0, .2), sample(3, 0, 0),
                               sample(4, .2, 0), sample(5, .4, 0)])
        self.assertEqual(report["landings"], [])
        self.assertEqual(report["largest_drift"], 0)
        self.assertEqual(report["intervals"][0]["edge_changes"], [3, 4])

    def test_cumulative_slip_liftoff_and_swing(self):
        report = sole.analyze([sample(1, 0, .3), sample(2, 0, .2, .1), sample(3, 0, .1, .2),
                               sample(4, .1, .3, .5), sample(5, 0, .5, 1), sample(6, 0, .3, 1)])
        self.assertAlmostEqual(report["largest_drift"], .2)
        self.assertEqual(report["drift_frame"], 3)
        self.assertEqual(report["landings"], [5])
        self.assertEqual(report["intervals"][-1]["drift"], 0)

    def test_subframe_lift_during_edge_change(self):
        scan = [sample(32, 0, .006), sample(32.5, .003, .003), sample(33, .006, 0)]
        before = sole.analyze(scan)
        self.assertEqual(before["landings"], [33])
        self.assertIsNone(before["largest_drift"])
        scan[1] = sample(32.5, 0, 0)
        after = sole.analyze(scan)
        self.assertEqual(after["landings"], [])
        self.assertEqual(after["largest_drift"], 0)

    def test_penetration_and_empty_measurements(self):
        r = sole.analyze([sample(2, .9, 1), sample(3, 1.1, 1.1)], floor=1)
        self.assertEqual([s["state"] for s in r["intervals"]], ["below", "air"])
        self.assertIsNone(r["largest_drift"])
        for invalid in ([], [sample(1, 0, 0), sample(1, 0, 0)], [sample(1, 0, float("nan"))],
                        [sample(1, 0, 0), (2, {5: (0, 0, 0)})]):
            with self.assertRaises(ValueError):
                sole.analyze(invalid)
        with self.assertRaises(ValueError):
            sole.analyze([sample(1, 0, 0)], tolerance=-1)


@unittest.skipUnless(BLENDER, "Set BLENDER_BIN or put Blender 5.x on PATH")
class BlenderPlant(unittest.TestCase):
    def test_evaluated_platform_and_safe_report(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "deck.blend"
            result = Path(work) / "motion.json"
            cmd = [BLENDER, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1"]
            code = (
                "import bpy as b; b.ops.wm.read_factory_settings(use_empty=True); "
                "b.ops.object.empty_add(); deck=b.context.object; deck.name='Deck'; "
                "b.ops.mesh.primitive_cube_add(size=1,location=(0,0,.5)); "
                "boot=b.context.object; boot.name='Boot'; boot.parent=deck; "
                "deck.keyframe_insert('location',frame=1); deck.location.x=2; "
                "deck.keyframe_insert('location',frame=3); "
                f"b.ops.wm.save_as_mainfile(filepath={str(path)!r})"
            )
            subprocess.run([*cmd, "--python-expr", code], check=True, capture_output=True)
            original = path.read_bytes()
            base = [*cmd, "-P", str(SCRIPT), "--", str(path), "--mesh", "Boot",
                    "--start", "1", "--end", "3", "--subdivisions", "4"]
            run = subprocess.run([*base, "--out", str(result), "--support", "Deck"],
                                 check=True, capture_output=True)
            self.assertIn(b"SOLE ", run.stdout)
            content = result.read_bytes()
            self.assertEqual(json.loads(content)["samples"], 9)
            self.assertAlmostEqual(json.loads(content)["largest_drift"], 0, places=5)
            world = subprocess.run(base, check=True, capture_output=True)
            record = next(r for r in world.stdout.splitlines() if r.startswith(b"SOLE "))
            self.assertAlmostEqual(json.loads(record[5:])["largest_drift"], 2, places=4)
            existing = subprocess.run([*base, "--out", str(result)], capture_output=True)
            self.assertNotEqual(existing.returncode, 0)
            self.assertEqual(result.read_bytes(), content)
            self.assertEqual(path.read_bytes(), original)
