"""Read evaluated meshes in a saved Blender file. Frames are inclusive."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--range", dest="span", type=int, nargs=2, metavar=("FROM", "TO"))
    parser.add_argument("--pair", nargs=2, action="append", default=[], metavar=("MESH", "OTHER"))
    parser.add_argument("--prop", action="append", default=[])
    parser.add_argument("--cuts", type=int, nargs="+")
    parser.add_argument("--distance", type=float, default=0.35)
    parser.add_argument("--degrees", type=float, default=35)
    parser.add_argument("--epsilon", type=float, default=0.00002)
    parser.add_argument("--out", type=Path)
    tests = parser.add_mutually_exclusive_group()
    tests.add_argument("--first", type=int)
    tests.add_argument("--clear", action="store_true")
    opt = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not opt.pair and not opt.prop:
        parser.error("Provide one or more mesh pairs or a prop.")
    if opt.pair and not opt.span:
        parser.error("Use --range FROM TO to bound the mesh scan.")
    if bool(opt.prop) != bool(opt.cuts):
        parser.error("Use --prop and --cuts together.")
    if opt.first is not None and len(opt.pair) != 1:
        parser.error("--first needs a single mesh pair.")
    if opt.clear and not opt.pair:
        parser.error("--clear needs a mesh pair.")
    if any(not math.isfinite(x) or x < 0 for x in (opt.distance, opt.degrees, opt.epsilon)):
        parser.error("Use finite nonnegative thresholds.")
    if opt.out and (opt.out.exists() or opt.out.suffix.lower() != ".json"):
        parser.error("Choose a new .json report file.")
    return opt


def runs(frames):
    spans = []
    for f in frames:
        if spans and f == spans[-1][1] + 1:
            spans[-1][1] = f
        else:
            spans.append([f, f])
    return spans


def mesh_tree(ob, dg, eps):
    ev = ob.evaluated_get(dg)
    me = ev.data
    if not len(me.polygons):
        raise ValueError("Mesh has no surface at the sample frame: " + ob.name)
    return BVHTree.FromPolygons(
        [ev.matrix_world @ v.co for v in me.vertices],
        [face.vertices[:] for face in me.polygons], epsilon=eps,
    )


def state(ob, dg):
    ev = ob.evaluated_get(dg)
    p, q, scale = ev.matrix_world.decompose()
    slots = [s.material.name if s.material else None for s in ev.material_slots]
    return (p, q, scale, slots, bool(ev.hide_render))


def inspect(sc, opt):
    lo, hi = opt.span or (sc.frame_start, sc.frame_end)
    if not sc.frame_start <= lo <= hi <= sc.frame_end:
        raise ValueError("Interval must fit the scene.")
    if opt.first is not None and not lo <= opt.first <= hi:
        raise ValueError("Expected impact lies outside the scan.")
    cuts = sorted(set(opt.cuts or []))
    if any(f <= lo or f > hi for f in cuts):
        raise ValueError("Each cut needs both frames inside the range.")
    meshes = {x for pair in opt.pair for x in pair}
    for name in meshes | set(opt.prop):
        if name not in sc.objects:
            raise ValueError("Unknown scene object: " + name)
        if name in meshes and sc.objects[name].type != "MESH":
            raise ValueError("A pair needs two mesh objects: " + name)
    if any(a == b for a, b in opt.pair):
        raise ValueError("An object cannot be checked against itself.")
    frames = set(range(lo, hi + 1)) if meshes else set()
    sides = {i for c in cuts for i in (c - 1, c)}
    hits = [[] for _ in opt.pair]
    props = {}
    for f in sorted(frames | sides):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        if f in frames:
            trees = {n: mesh_tree(sc.objects[n], dg, opt.epsilon) for n in meshes}
            for k, (a, b) in enumerate(opt.pair):
                if trees[a].overlap(trees[b]):
                    hits[k].append(f)
        if f in sides:
            props[f] = {n: state(sc.objects[n], dg) for n in opt.prop}
    errors, checks, rows = [], [], []
    for (a, b), seq in zip(opt.pair, hits):
        first = seq[0] if seq else None
        checks.append(dict(pair=[a,b], first=first, frames=len(seq), intervals=runs(seq)))
        if opt.clear and seq:
            errors.append(f"{a} / {b} first intersection at {first}")
        if opt.first is not None and first != opt.first:
            errors.append(f"Expected {opt.first}, measured {first}")
    for t in cuts:
        for name in opt.prop:
            x, r, s, m, h = props[t-1][name]
            y, q, v, n, k = props[t][name]
            distance = (x-y).length
            angle = math.degrees(r.rotation_difference(q).angle) % 360
            angle = min(angle, 360-angle)
            flags = [label for test, label in [
                (distance > opt.distance, "translation"), (angle > opt.degrees, "rotation"),
                ((s-v).length > 0.01, "scale"), (h != k, "render flag"), (m != n, "material"),
            ] if test]
            rows.append(dict(cut=t, prop=name, distance=round(distance, 6),
                             degrees=round(angle, 3), review=flags))
    return dict(range=[lo,hi], epsilon=opt.epsilon, pairs=checks, cuts=rows, failures=errors)


def main():
    opt = arguments()
    sc = bpy.context.scene
    before = sc.frame_current, sc.frame_subframe
    try:
        result = inspect(sc, opt)
    finally:
        sc.frame_set(before[0], subframe=before[1])
    payload = json.dumps(result, ensure_ascii=True, indent=2)
    print(payload)
    if opt.out:
        with opt.out.open("x", encoding="utf-8") as fp:
            fp.write(payload + "\n")
    if result["failures"]:
        raise RuntimeError("Requested continuity check failed. See the report.")


if __name__ == "__main__":
    main()
