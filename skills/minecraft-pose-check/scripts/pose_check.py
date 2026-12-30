"""Inspect an evaluated arm in Blender. Print triage signals, never edit or save the scene."""
from __future__ import annotations

import argparse
import collections
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

SCHEMA = "arm-review-1"
REASONS = {
    "wrist": "The hand folds away from the forearm. Check the palm and thumb in profile.",
    "elbow": "The arm folds tightly. Inspect the inner sleeve and the tool path.",
    "screen_fold": "The hand turns back over the forearm in projection.",
    "shortening": "A segment points into the lens. Check for a lost elbow or wrist.",
    "on_body": "The hand centre projects onto the torso. Check the silhouette and contrast.",
    "gap": "The evaluated chain has a gap. Check pivots and verify the selected bones.",
    "length": "An arm segment changes length relative to the first sample.",
    "snap": "An elbow or wrist angle changes abruptly inside this shot.",
    "grip_drift": "The prop marker moves relative to the palm during a held grip.",
    "grip_turn": "The prop turns relative to the palm during a held grip.",
    "reach": "The specified grip marker is far from the hand segment.",
    "contact": "The specified meshes share triangles in world space. Review the contact.",
    "offscreen": "The hand centre leaves the camera view.",
}


def parse():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("file", type=Path)
    ap.add_argument("--rig", help="Exact or unambiguous armature name")
    ap.add_argument("--side", choices=("left", "right", "both"), default="both")
    ap.add_argument("--chain", nargs=3, metavar=("UPPER", "LOWER", "HAND"),
                    help="Connected deform bones in shoulder-to-fingertip order")
    ap.add_argument("--start", type=int)
    ap.add_argument("--end", type=int)
    ap.add_argument("--subdivisions", type=int, choices=range(1, 9), default=1)
    ap.add_argument("--ice", action="store_true", help="Enable the installed Ice Cube extension in this process")
    ap.add_argument("--list", action="store_true", help="List possible rigs, bones and meshes")
    ap.add_argument("--camera", help="Use this fixed camera instead of timeline cameras")
    ap.add_argument("--torso", help="Evaluated body mesh for a screen-space overlap cue")
    ap.add_argument("--prop", help="Object carried throughout this interval by the chosen hand")
    ap.add_argument("--grip", nargs=3, type=float, metavar=("X", "Y", "Z"),
                    help="Known point on the handle in the prop's local coordinates")
    ap.add_argument("--avoid", action="append", default=[], metavar="MESH",
                    help="Check the prop surface against a nearby mesh. Repeat in obstacle order.")
    ap.add_argument("--collision", nargs=2, metavar=("MESH", "OBSTACLE"),
                    help="Check an explicit pair, e.g. blade and torso")
    ap.add_argument("--wrist", type=float, default=48, help="Review wrist bends over this many degrees")
    ap.add_argument("--elbow", type=float, default=135)
    ap.add_argument("--snap", type=float, default=32, help="Angle change per frame within a shot")
    ap.add_argument("--min-projection", type=float, default=.22)
    ap.add_argument("--grip-drift", type=float, default=.08, help="Fraction of forearm length")
    ap.add_argument("--grip-turn", type=float, default=12)
    ap.add_argument("--check-frame", action="store_true", help="Also flag a cropped hand")
    ap.add_argument("--out", type=Path, help="Create a new local JSON for review.py")
    ap.add_argument("--json", action="store_true", help="Print machine-readable data after REPORT_JSON")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    a.file = a.file.resolve()
    if not a.file.is_file() or a.file.suffix.lower() != ".blend":
        ap.error("Choose a local Blender file.")
    if a.chain and a.side == "both":
        ap.error("Name the side for a custom chain.")
    if a.prop and a.side == "both":
        ap.error("Choose one side for the held prop.")
    if a.avoid and not a.prop:
        ap.error("--avoid needs a mesh --prop.")
    if a.grip is not None and (not a.prop or not all(map(math.isfinite, a.grip))):
        ap.error("--grip needs --prop and three finite coordinates.")
    if not (0 <= a.wrist <= 180 and 0 <= a.elbow <= 180 and 0 < a.snap <= 1440
            and 0 <= a.min_projection <= 1 and 0 <= a.grip_drift <= 100 and 0 <= a.grip_turn <= 180):
        ap.error("Check angle and fraction limits.")
    if a.out:
        a.out = a.out.absolute()
        if a.out.suffix.lower() != ".json" or a.out.exists() or a.out.is_symlink():
            ap.error("Use a new local .json path.")
        if a.out.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
            ap.error("Keep reports outside the skill.")
    return a


def unique(items, name, role):
    matches = [ob for ob in items if ob.name == name]
    if not matches:
        matches = [ob for ob in items if not name or name.casefold() in ob.name.casefold()]
    if len(matches) != 1:
        raise ValueError(f"Need a unique {role}. Use --list to see candidates.")
    return matches[0]


def chain_for(rig, side, explicit):
    names = explicit or [side.title() + " Arm " + tail for tail in ("Upper Deform", "Lower Deform", "Wrist Control")]
    if len(set(names)) != 3 or not all(rig.pose.bones.get(name) for name in names):
        raise ValueError(f"Check the {side} chain with --list. Use --chain for a different rig.")
    return names


def angle(x, y):
    if min(x.length, y.length) < 1e-8:
        raise ValueError("A bone has zero length. Choose a directional hand bone.")
    return math.degrees(x.angle(y))


def hit_meshes(meshes, dg, cache):
    from mathutils.bvhtree import BVHTree
    trees = []
    for ob in meshes:
        if ob.name in cache:
            trees.append(cache[ob.name])
            continue
        m = ob.evaluated_get(dg)
        vs = [m.matrix_world @ v.co for v in m.data.vertices]
        if not vs or not len(m.data.polygons):
            raise ValueError("Collision checks require visible polygon geometry.")
        trees.append(BVHTree.FromPolygons(vs, [p.vertices[:] for p in m.data.polygons]))
        cache[ob.name] = trees[-1]
    return bool(trees[0].overlap(trees[1]))


def grip_signals(row, ref, prop, hand_frame, tip, length, a):
    local = Vector(a.grip or (0.0, 0.0, 0.0))
    point = prop.matrix_world @ local
    anchor = hand_frame.inverted() @ point
    rel = hand_frame.to_quaternion().inverted() @ prop.matrix_world.to_quaternion()
    if "anchor" not in ref:
        ref.update(anchor=anchor.copy(), rotation=rel.copy())
    drift = (ref["anchor"] - anchor).length / ref["local_length"]
    turn = math.degrees(ref["rotation"].rotation_difference(rel).angle)
    turn = min(turn, abs(360 - turn))
    row.update(grip_drift=round(drift, 5), grip_turn=round(turn, 2))
    if drift > a.grip_drift:
        row["flags"].append("grip_drift")
    if turn > a.grip_turn:
        row["flags"].append("grip_turn")
    if a.grip is not None:
        origin = hand_frame.translation
        segment = tip - origin
        t = max(0., min(1., (point - origin).dot(segment) / segment.length_squared))
        reach = (point - origin - t * segment).length / length
        row["grip_distance"] = round(reach, 4)
        if reach > .5:
            row["flags"].append("reach")
    return point


def project(scene, cam, points, row, a, torso, marker):
    if not cam or cam.data.type not in ("PERSP", "ORTHO"):
        row["view"] = "unavailable"
        return
    def xy(p):
        uv = world_to_camera_view(scene, cam, p)
        if not cam.data.clip_start < uv.z < cam.data.clip_end:
            return None
        return [round(uv.x, 6), round(1.0 - uv.y, 6)]
    def ray(p):
        if cam.data.type == "ORTHO":
            return cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        return (p - cam.matrix_world.translation).normalized()

    q = [xy(p) for p in points]
    row.update(view="camera", xy=q)
    if marker is not None:
        row["marker"] = xy(marker)
    middle = (points[2] + points[3]) / 2
    hit = xy(middle)
    if hit is None or any(v < 0 or v > 1 for v in hit):
        row["view"] = "outside"
        if a.check_frame:
            row["flags"].append("offscreen")
        return
    if torso is not None and len(torso.data.polygons):
        direction = ray(middle)
        origin = middle - direction * (middle - cam.matrix_world.translation).length
        inv = torso.matrix_world.inverted()
        ok, face, _, _ = torso.ray_cast(inv @ origin, (inv.to_3x3() @ direction).normalized())
        if ok:
            depth = (torso.matrix_world @ face - middle).dot(direction)
            row["torso"] = "in front" if depth < 0 else "behind"
            row["flags"].append("on_body")
    segments = zip(points, points[1:])
    factors = [(y - x).normalized().cross(ray((x + y) * .5)).length for x, y in segments]
    row["projection"] = [round(x, 3) for x in factors]
    if min(factors) < a.min_projection:
        row["flags"].append("shortening")
    if all(q):
        r = scene.render
        aspect = r.resolution_x * r.pixel_aspect_x / (r.resolution_y * r.pixel_aspect_y)
        xyw = [Vector((x * aspect, y)) for x, y in q]
        low, hand = xyw[2] - xyw[1], xyw[3] - xyw[2]
        if min(low.length, hand.length) > 1e-6:
            row["screen_wrist"] = round(angle(low, hand), 2)
            if row["screen_wrist"] >= 85:
                row["flags"].append("screen_fold")


def measure(rig, names, side, frame, camera, shot, prev, ref, a, extras):
    bones = [rig.pose.bones[name] for name in names]
    upper, lower, hand = bones
    matrix = rig.matrix_world
    lines = [(matrix @ b.head, matrix @ b.tail) for b in bones]
    dirs = [y - x for x, y in lines]
    elbow, wrist = angle(*dirs[:2]), angle(*dirs[1:])
    points = [lines[0][0], lines[0][1], lines[1][1], lines[2][1]]
    lengths = [d.length for d in dirs]
    gap = max((x[1] - y[0]).length for x, y in zip(lines, lines[1:])) / lengths[1]
    hand_frame = matrix @ hand.matrix
    if not ref:
        ref.update(lengths=lengths, local_length=(hand_frame.inverted().to_3x3() @ dirs[1]).length)
    stretch = max(abs(x / y - 1) for x, y in zip(lengths[:2], ref["lengths"][:2]))
    flags = []
    row = dict(frame=frame, side=side, shot=shot, elbow=round(elbow, 2), wrist=round(wrist, 2),
               gap=round(gap, 4), length_change=round(stretch, 4), flags=flags)
    for name, val, limit in (("gap", gap, .1), ("elbow", elbow, a.elbow),
                             ("wrist", wrist, a.wrist), ("length", stretch, .05)):
        if val > limit:
            flags.append(name)
    scene, torso, prop, collision = extras
    marker = None
    if prop is not None:
        marker = grip_signals(row, ref, prop, hand_frame, points[-1], lengths[1], a)
    flags.extend(collision)
    if prev and prev["shot"] == shot:
        diff = max(abs(wrist - prev["wrist"]), abs(elbow - prev["elbow"]))
        delta = diff / (frame - prev["frame"])
        row["angular_speed"] = round(delta, 2)
        if delta > a.snap:
            flags.append("snap")
    project(scene, camera, points, row, a, torso, marker)
    return row

def summarize(rows, subdivisions):
    out = []
    for side in sorted(set(row["side"] for row in rows)):
        current = {}
        for row in rows:
            if row["side"] != side:
                continue
            for flag in row["flags"]:
                value = {"snap": "angular_speed", "length": "length_change", "reach": "grip_distance",
                         "screen_fold": "screen_wrist"}.get(flag, flag)
                score = row.get(value, 0)
                if flag == "shortening":
                    score = 1 - min(row["projection"])
                interval = current.get(flag)
                if (not interval or row["shot"] != interval["shot"]
                        or row["frame"] - interval["end"] > 1 / subdivisions + .00001):
                    interval = dict(side=side, issue=flag, shot=row["shot"], start=row["frame"],
                                    peak=row["frame"], value=score)
                    out.append(interval)
                    current[flag] = interval
                interval["end"] = row["frame"]
                if score > interval["value"]:
                    interval.update(peak=row["frame"], value=score)
    return sorted(out, key=lambda x: (x["start"], x["side"], x["issue"]))


def inspect(a, s):
    objects = list(s.objects)
    rigs = [o for o in objects if o.type == "ARMATURE"]
    meshes = [o for o in objects if o.type == "MESH"]
    if a.list:
        return {"rigs": {rig.name: [p.name for p in rig.pose.bones] for rig in rigs},
                "meshes": [o.name for o in meshes], "cameras": [o.name for o in objects if o.type == "CAMERA"]}
    rig = unique(rigs, a.rig, "armature")
    torso = unique(meshes, a.torso, "torso mesh") if a.torso else None
    prop = unique(objects, a.prop, "prop") if a.prop else None
    pair = [unique(meshes, name, "collision mesh") for name in (a.collision or ())]
    obstacles = [unique(meshes, name, "obstacle mesh") for name in a.avoid]
    if obstacles and (prop.type != "MESH" or prop in obstacles or len(set(obstacles)) != len(obstacles)):
        raise ValueError("Choose a mesh prop and different obstacle meshes.")
    reasons = REASONS.copy()
    for i in range(1, len(obstacles) + 1):
        reasons[f"obstacle_{i}"] = f"The prop surface intersects the mesh in --avoid position {i}."
    if pair and pair[0] == pair[1]:
        raise ValueError("Choose two different meshes for the collision test.")
    fixed = unique([o for o in objects if o.type == "CAMERA"], a.camera, "camera") if a.camera else None
    first = s.frame_start if a.start is None else a.start
    last = s.frame_end if a.end is None else a.end
    div = a.subdivisions
    if not s.frame_start <= first <= last <= s.frame_end or (last - first) * div >= 20000:
        raise ValueError("Use an ordered range within the scene and at most 20,000 sample times.")
    sides = ("left", "right") if a.side == "both" else (a.side,)
    names = {side: chain_for(rig, side, a.chain) for side in sides}
    markers = sorted({m.frame for m in s.timeline_markers if m.camera})
    rows, prev = [], {}
    refs = collections.defaultdict(dict)
    cameras = {}
    import bisect
    for tick in range(first * div, last * div + 1):
        k, sub = divmod(tick, div)
        s.frame_set(k, subframe=sub / div)
        dg = bpy.context.evaluated_depsgraph_get()
        camera = fixed or s.camera
        cam = camera.evaluated_get(dg) if camera else None
        cache = {}
        hit = ["contact"] if pair and hit_meshes(pair, dg, cache) else []
        for index, target in enumerate(obstacles, 1):
            if hit_meshes((prop, target), dg, cache):
                hit.append(f"obstacle_{index}")
        extras = (s, torso.evaluated_get(dg) if torso else None, prop.evaluated_get(dg) if prop else None, hit)
        shot = (bisect.bisect_right(markers, k), camera.name if camera else None)
        number = cameras.setdefault(shot, len(cameras) + 1)
        for side in sides:
            row = measure(rig.evaluated_get(dg), names[side], side, round(tick / div, 6), cam, number,
                          prev.get(side), refs[side], a, extras)
            prev[side] = row
            rows.append(row)
    intervals = summarize(rows, div)
    coverage = collections.Counter(q["view"] for q in rows)
    return dict(schema=SCHEMA, fps=round(s.render.fps / s.render.fps_base, 6),
                aspect=round(s.render.resolution_x * s.render.pixel_aspect_x /
                             (s.render.resolution_y * s.render.pixel_aspect_y), 6),
                first=first, last=last, subdivisions=div, checks=dict(wrist=a.wrist, elbow=a.elbow,
                snap=a.snap, min_projection=a.min_projection, prop=bool(prop), grip=a.grip is not None,
                grip_drift=a.grip_drift, grip_turn=a.grip_turn, torso=bool(torso), collision=bool(pair), obstacles=len(obstacles),
                check_frame=a.check_frame),
                views=dict(coverage), total=len(rows), flagged=sum(bool(q["flags"]) for q in rows),
                warnings=intervals, reasons={f: reasons[f] for f in sorted({c["issue"] for c in intervals})},
                samples=rows)


def main():
    a = parse()
    if a.ice:
        import addon_utils
        mod = "bl_ext.user_default.ice_cube_rig"
        if not addon_utils.check(mod)[1]:
            addon_utils.enable(mod, default_set=True, persistent=True)
        if not addon_utils.check(mod)[1]:
            raise RuntimeError("The installed Ice Cube extension could not be enabled.")
    bpy.ops.wm.open_mainfile(filepath=str(a.file), load_ui=False, use_scripts=False)
    result = inspect(a, bpy.context.scene)
    text = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with a.out.open("x", encoding="utf8") as f:
            f.write(text + "\n")
    if a.json or a.list:
        print("REPORT_JSON " + text, flush=True)
    else:
        print(f"{result['total']} arm samples, {result['flagged']} flagged. Review the final image at speed.")
        if result["views"].get("unavailable") or result["views"].get("outside"):
            print("Camera coverage", result["views"], "Inspect unseen poses manually.")
        for item in result["warnings"][:35]:
            print(f"{item['side']}  {item['start']:g}–{item['end']:g}  {item['issue']}  peak {item['peak']:g}")
        if len(result["warnings"]) > 35:
            print("Use --out or --json for all intervals.")


if __name__ == "__main__":
    main()
