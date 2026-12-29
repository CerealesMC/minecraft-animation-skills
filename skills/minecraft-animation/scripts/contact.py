"""Track a prop relative to a bone, or measure a planted point over a frame range."""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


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


def triangles(ob, graph):
    from mathutils.bvhtree import BVHTree

    eo = ob.evaluated_get(graph)
    if eo.type != "MESH":
        raise ValueError(
            "Both prop and obstacle must be meshes for intersection tests."
        )
    m = eo.matrix_world
    verts = [m @ v.co for v in eo.data.vertices]
    if not verts or not eo.data.polygons:
        raise ValueError(f"No mesh faces to test on {ob.name}.")
    bounds = [(min(coords), max(coords)) for coords in zip(*verts)]
    surfaces = BVHTree.FromPolygons(verts, [p.vertices[:] for p in eo.data.polygons])
    return surfaces, bounds


def boxes_overlap(one, two):
    return all(max(a, c) <= min(b, d) for (a, b), (c, d) in zip(one, two))


def direction(v):
    if v.length < 1e-9:
        raise ValueError("Cannot measure a zero-length direction.")
    return v.normalized()


def main():
    ap = options()
    add_range(ap)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--rig", help="Full armature name or a unique substring.")
    ap.add_argument(
        "--bone", help="Reference bone. Defaults to the Ice Cube wrist control."
    )
    ap.add_argument("--prop", help="Object to track relative to the chosen bone.")
    ap.add_argument("--side", choices=["right", "left"], default="right")
    ap.add_argument("--axis", choices=list("XYZ"), default="X")
    ap.add_argument(
        "--obstacle",
        action="append",
        default=[],
        help="Mesh to test against the prop. Repeat for more obstacles.",
    )
    ap.add_argument("--support", help="Reference object for a moving platform.")
    ap.add_argument(
        "--tail", action="store_true", help="Track the bone tail instead of the head."
    )
    a, sc = open_scene(ap)
    objects = list(sc.objects)
    rigs = [o for o in objects if o.type == "ARMATURE"]
    if a.list:
        info = {o.name: [b.name for b in o.pose.bones] for o in rigs}
        meshes = [o.name for o in objects if o.type in {"MESH", "EMPTY"}]
        if a.json:
            emit_report({"rigs": info, "objects": meshes})
        else:
            for name, bones in list(info.items())[:12]:
                print(
                    name,
                    len(bones),
                    "bones |",
                    ", ".join(b for b in bones if "Wrist Control" in b),
                )
            print(
                "Objects",
                len(meshes),
                "|",
                ", ".join(meshes[:24]),
                "| --json for the full list",
            )
        return
    if not a.prop and not a.bone:
        ap.error("Specify a prop with --prop or track a point with --bone.")
    if (a.support or a.tail) and a.prop or (a.obstacle and not a.prop):
        ap.error(
            "Use --support and --tail for planted points only. --obstacle requires --prop."
        )
    rig = choose(rigs, a.rig, "armature")
    side = "Right" if a.side == "right" else "Left"
    bone = a.bone or side + " Arm Wrist Control"
    if not rig.pose.bones.get(bone):
        ap.error(f"Bone not found on {rig.name} | {bone}. Try --list --json.")
    tool = choose(objects, a.prop, "prop") if a.prop else None
    support = choose(objects, a.support, "support") if a.support else None
    obstacles = [choose(objects, name, "obstacle") for name in a.obstacle]
    if tool and tool in obstacles:
        ap.error("The prop cannot be its own obstacle.")
    axis = "XYZ".index(a.axis)
    rows = []
    first = None
    for t, graph in samples(sc, a):
        arm = rig.evaluated_get(graph)
        world = arm.matrix_world
        bones = arm.pose.bones
        pb = bones[bone]
        current = {"frame": t}
        if tool:
            mat = tool.evaluated_get(graph).matrix_world
            ref = world @ pb.matrix
            rel = ref.inverted() @ mat
            p, q = rel.translation.copy(), rel.to_quaternion().normalized()
            if first is None:
                first = (p, q)
            dq = first[1].rotation_difference(q)
            current["rotation_deg"] = round(
                math.degrees(2 * math.atan2(Vector(dq[1:]).length, abs(dq.w))), 6
            )
            index = bones.get(side + " Index 1")
            pinky = bones.get(side + " Pinky 1")
            if index and pinky:
                u = direction(world.to_3x3() @ (index.head - pinky.head))
                v = direction(mat.to_3x3().col[axis])
                current["shaft_fingers_deg"] = round(
                    math.degrees(math.atan2(u.cross(v).length, abs(u.dot(v)))), 6
                )
            if obstacles:
                mesh, box = triangles(tool, graph)
                current["intersections"] = []
                current["bounds_only"] = []
                for obstacle in obstacles:
                    other, other_box = triangles(obstacle, graph)
                    if mesh.overlap(other):
                        current["intersections"].append(obstacle.name)
                    elif boxes_overlap(box, other_box):
                        # A contained mesh need not intersect any surface at this sample.
                        current["bounds_only"].append(obstacle.name)
        else:
            p = world @ (pb.tail if a.tail else pb.head)
            if support:
                p = support.evaluated_get(graph).matrix_world.inverted() @ p
            if first is None:
                first = (p, None)
        current["displacement"] = round((p - first[0]).length, 8)
        rows.append(current)
    maxima = {}
    for k in ("displacement", "rotation_deg", "shaft_fingers_deg"):
        if k in rows[0]:
            peak = max(rows, key=lambda item: item[k])
            maxima[k] = {"value": peak[k], "frame": peak["frame"]}
    touch = {
        o.name: [r["frame"] for r in rows if o.name in r.get("intersections", [])]
        for o in obstacles
    }
    review = {
        o.name: [r["frame"] for r in rows if o.name in r.get("bounds_only", [])]
        for o in obstacles
    }
    data = {
        "rig": rig.name,
        "bone": bone,
        "prop": tool.name if tool else None,
        "support": support.name if support else None,
        "maxima": maxima,
        "intersections": touch,
        "bounds_only": review,
        "samples": rows,
    }
    if a.json:
        emit_report(data)
        return
    print(
        f"{rig.name} | {bone} | {len(rows)} samples from {rows[0]['frame']} to {rows[-1]['frame']}"
    )
    for k, v in maxima.items():
        print(k, v["value"], "peak at frame", v["frame"])
    for k, v in touch.items():
        print(k, "| Surface intersection samples", len(v), v[:6])
        if review[k]:
            print(
                k,
                "| Bounding boxes only, inspect visually",
                len(review[k]),
                review[k][:6],
            )
    if obstacles:
        print(
            "For fast motion, narrow the range and increase --subdivisions. A clean sample cannot exclude contact between samples."
        )
    print(
        "Movement is relative to the first pose. Inspect the actual surfaces and pivots in the render."
    )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Scene check failed: {exc}") from None
