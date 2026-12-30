"""Cumulative lighting comparisons from a saved Blender file."""
import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

import bpy


def select(steps, lamps):
    result = {}
    seen = set()
    for raw in steps:
        name, sep, spec = raw.partition("=")
        if not sep or not re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]{0,31}", name):
            raise ValueError("Step syntax: label=Light name*|Second light*")
        if name.lower() in {"base", *(k.lower() for k in result)}:
            raise ValueError("Use a unique step name other than base.")
        names = set()
        for pattern in spec.split("|"):
            matches = {n for n in lamps if fnmatch.fnmatchcase(n, pattern)}
            if not matches:
                raise ValueError("No light matches " + repr(pattern))
            names.update(matches)
        if names & seen:
            raise ValueError("Overlapping light groups: " + ", ".join(sorted(names & seen)))
        result[name] = sorted(names)
        seen.update(names)
    return result


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--step", action="append", default=[])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--frames", nargs="+", type=int)
    ap.add_argument("--scale", type=int, default=50)
    ap.add_argument("--samples", type=int)
    a = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    sc = bpy.context.scene
    lamps = {o.name: o for o in sc.objects if o.type == "LIGHT"}
    if a.list:
        for key, ob in sorted(lamps.items()):
            print(ob.data.type, key, sep="  ")
        return
    if not bpy.app.background or not bpy.data.filepath:
        ap.error("Use Blender background mode with a saved file.")
    if not a.frames or not a.out or not a.step:
        ap.error("Provide --frames, --step and --out.")
    if any(f < sc.frame_start or f > sc.frame_end for f in a.frames):
        ap.error("A requested frame is outside the scene.")
    if not 1 <= a.scale <= 100 or (a.samples is not None and a.samples < 1):
        ap.error("Scale must be 1–100 and samples positive.")
    if a.samples and sc.render.engine != "CYCLES":
        ap.error("Use --samples only for Cycles.")
    steps = select(a.step, lamps)
    selected = [n for group in steps.values() for n in group]
    if any(lamps[n].library and not lamps[n].override_library for n in selected):
        ap.error("Use editable local lights.")
    if a.out.exists() or a.out.is_symlink():
        ap.error("Choose a new folder.")
    a.out.mkdir(parents=True)
    report = {"steps": steps, "scale": a.scale, "engine": sc.render.engine, "comparisons": []}
    # Fresh background session, no file saves. Never run compositor file output nodes.
    sc.render.use_compositing = False
    sc.render.use_sequencer = False
    sc.render.use_stamp = False
    sc.render.use_border = False
    sc.render.resolution_percentage = a.scale
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.color_mode = "RGB"
    if a.samples:
        sc.cycles.samples = a.samples
        sc.cycles.adaptive_min_samples = min(a.samples, sc.cycles.adaptive_min_samples)
    start, sub = sc.frame_current, sc.frame_subframe
    try:
        for f in dict.fromkeys(a.frames):
            sc.frame_set(f)
            if not sc.camera:
                raise ValueError("No camera for frame %d" % f)
            original = {n: lamps[n].hide_render for n in selected}
            active = set()
            row = {"frame": f, "camera": sc.camera.name, "images": [],
                   "lights": {n: {"energy": lamps[n].data.energy,
                                  "type": lamps[n].data.type, "hidden": original[n]} for n in selected}}
            try:
                for number, (label, group) in enumerate([("base", []), *steps.items()]):
                    active.update(group)
                    expected = {n: original[n] or n not in active for n in selected}
                    for n, hidden in expected.items():
                        lamps[n].hide_render = hidden
                    bpy.context.view_layer.update()
                    if any(lamps[n].hide_render != expected[n] for n in selected):
                        raise RuntimeError("A driver or linked light prevents this comparison.")
                    name = f"{f:05d}-{number:02d}-{label}.png"
                    path = (a.out / name).resolve()
                    sc.render.filepath = str(path)
                    result = bpy.ops.render.render(write_still=True)
                    if "FINISHED" not in result or not path.exists() or path.stat().st_size == 0:
                        raise RuntimeError("Render failed: " + name)
                    if any(lamps[n].hide_render != expected[n] for n in selected):
                        raise RuntimeError("A light changed while rendering. Inspect its visibility keys.")
                    row["images"].append({"step": label, "file": name})
            finally:
                for n in selected:
                    lamps[n].hide_render = original[n]
            report["comparisons"].append(row)
    finally:
        sc.frame_set(start, subframe=sub)
    with (a.out / "passes.json").open("x", encoding="utf-8") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    run()
