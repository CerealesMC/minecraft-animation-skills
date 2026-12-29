"""Track a point through the shot camera and an optional locked-off view."""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy


def options():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("file", type=Path)
    ap.add_argument(
        "--ice",
        action="store_true",
        help="Enable the installed Ice Cube extension for this session.",
    )
    ap.add_argument(
        "--json",
        action="store_true",
        help="Print a machine-readable result after REPORT_JSON.",
    )
    return ap


def open_scene(ap):
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    p = a.file.resolve()
    if p.suffix.lower() != ".blend" or not p.is_file():
        ap.error("Choose an existing local .blend file.")
    if a.ice:
        import addon_utils

        mod = "bl_ext.user_default.ice_cube_rig"
        if not addon_utils.check(mod)[1]:
            addon_utils.enable(mod, default_set=True, persistent=True)
        if not addon_utils.check(mod)[1]:
            ap.error("Ice Cube is unavailable in this Blender installation.")
    bpy.ops.wm.open_mainfile(filepath=str(p), load_ui=False, use_scripts=False)
    return a, bpy.context.scene


def emit_report(data):
    print("REPORT_JSON " + json.dumps(data, ensure_ascii=False, allow_nan=False))


def choose(elements, name, role):
    if name:
        exact = [o for o in elements if o.name == name]
        options = exact or [o for o in elements if name.casefold() in o.name.casefold()]
    else:
        options = elements
    if len(options) != 1:
        names = ", ".join(o.name for o in (options or elements)[:7])
        raise ValueError(
            f"Specify a unique {role} ({len(options)} matches). Candidates: {names}"
        )
    return options[0]


def add_range(ap):
    ap.add_argument("--start", type=int)
    ap.add_argument("--end", type=int)
    ap.add_argument(
        "--subdivisions",
        type=int,
        default=1,
        help="Samples per frame, between 1 and 100.",
    )


def samples(sc, a):
    start = sc.frame_start if a.start is None else a.start
    end = sc.frame_end if a.end is None else a.end
    if (
        not sc.frame_start <= start <= end <= sc.frame_end
        or not 1 <= a.subdivisions <= 100
    ):
        raise ValueError(
            f"Frames must be within {sc.frame_start} to {sc.frame_end}, subdivisions within 1 to 100."
        )
    for i in range(start * a.subdivisions, end * a.subdivisions + 1):
        frame, part = divmod(i, a.subdivisions)
        sc.frame_set(frame, subframe=part / a.subdivisions)
        yield round(i / a.subdivisions, 6), bpy.context.evaluated_depsgraph_get()


def view(sc, graph, w, h):
    if not sc.camera:
        raise ValueError("No active camera on this frame.")
    cam = sc.camera.evaluated_get(graph)
    c = cam.data
    if c.type not in {"PERSP", "ORTHO"}:
        raise ValueError("Only perspective and orthographic cameras are supported.")
    projection = cam.calc_matrix_camera(
        graph,
        x=w,
        y=h,
        scale_x=sc.render.pixel_aspect_x,
        scale_y=sc.render.pixel_aspect_y,
    )
    inv = cam.matrix_world.normalized().inverted()
    return (sc.camera.name, inv.copy(), projection.copy(), c.clip_start, c.clip_end)


def project(params, pt, t, w, h):
    name, inv, projection, near, far = params
    local = inv @ pt
    z = -local.z
    result = {"frame": t, "camera": name, "depth": round(z, 6)}
    if z < near or z > far:
        return dict(result, status="outside depth range")
    clip = projection @ local.to_4d()
    x = (1 + clip.x / clip.w) * w / 2
    y = (1 - clip.y / clip.w) * h / 2
    d = min(x, w - x, y, h - y)
    return dict(
        result,
        status="in frame" if d >= 0 else "outside frame",
        margin_px=round(d, 4),
        x=round(x, 4),
        y=round(y, 4),
    )


def summarize(rows, cuts, sub):
    total = sum(r["status"] != "in frame" for r in rows)
    worst = min(
        (r for r in rows if "margin_px" in r),
        key=lambda r: r["margin_px"],
        default=None,
    )
    if worst is not None:
        worst = [worst["frame"], worst["margin_px"]]
    last = None
    fast = None
    cut_frames = []
    for r in rows:
        if last:
            cut = r["frame"] in cuts or last["camera"] != r["camera"]
            if cut:
                cut_frames.append(r["frame"])
            if not cut and "x" in r and "x" in last:
                v = round(math.hypot(r["x"] - last["x"], r["y"] - last["y"]) * sub, 3)
                r["px_per_frame"] = v
                if fast is None or v > fast[1]:
                    fast = [r["frame"], v]
        last = r
    return {
        "outside": total,
        "samples": len(rows),
        "min_margin": worst,
        "peak_speed": fast,
        "cuts": cut_frames,
    }


def main():
    ap = options()
    add_range(ap)
    ap.add_argument(
        "--target", required=True, help="Object, empty or armature to track."
    )
    ap.add_argument("--bone", help="For a rig, track the head of this bone.")
    ap.add_argument("--locked", type=int, help="Frame at which to lock a second view.")
    ap.add_argument(
        "--cuts", nargs="+", default=[], type=int, help="First frames after cut points."
    )
    a, sc = open_scene(ap)
    obj = choose(list(sc.objects), a.target, "target")
    if a.bone and (obj.type != "ARMATURE" or not obj.pose.bones.get(a.bone)):
        ap.error("Specify an armature and the exact bone name.")
    fac = sc.render.resolution_percentage / 100
    w, h = (
        max(1, int(z * fac)) for z in (sc.render.resolution_x, sc.render.resolution_y)
    )
    paths = {"animated": []}
    if a.locked is not None:
        if not sc.frame_start <= a.locked <= sc.frame_end:
            ap.error("Choose a reference frame inside the scene range.")
        sc.frame_set(a.locked)
        fixed = view(sc, bpy.context.evaluated_depsgraph_get(), w, h)
        paths["locked"] = []
    for t, graph in samples(sc, a):
        ob = obj.evaluated_get(graph)
        point = (
            ob.matrix_world @ ob.pose.bones[a.bone].head
            if a.bone
            else ob.matrix_world.translation
        )
        paths["animated"].append(project(view(sc, graph, w, h), point, t, w, h))
        if "locked" in paths:
            paths["locked"].append(project(fixed, point, t, w, h))
    active = summarize(paths["animated"], set(a.cuts), a.subdivisions)
    stats = {"animated": active}
    if "locked" in paths:
        stats["locked"] = summarize(
            paths["locked"], set(active["cuts"]), a.subdivisions
        )
    if a.json:
        emit_report(
            {
                "subject": obj.name,
                "bone": a.bone,
                "size": [w, h],
                "locked_frame": a.locked,
                "summary": stats,
                "tracks": paths,
                "region": bool(sc.render.use_border),
            }
        )
        return
    print(f"{obj.name} | {w} x {h} | origin at the top left")
    if sc.render.use_border:
        print("Render border enabled. Measurements refer to the full frame.")
    for k, v in stats.items():
        print(
            k,
            "| outside frame or depth range",
            v["outside"],
            "/",
            v["samples"],
            "| [frame, margin in pixels]",
            v["min_margin"],
            "| [frame, speed in pixels per frame]",
            v["peak_speed"],
        )
    print("An in-frame point can still be occluded.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Scene check failed: {exc}") from None
