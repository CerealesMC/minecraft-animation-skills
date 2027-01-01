"""Measure contact on evaluated block feet, in the coordinate system of the floor."""

import argparse
import json
import math
from pathlib import Path
import sys


def analyze(samples, *, floor=0.0, tolerance=0.001, edge_band=0.00002):
    """Take ordered (frame, {stable vertex id: (x,y,z)}) samples.

    A rolling foot changes its lowest edge. Compare each supporting vertex to
    itself for the duration of uninterrupted contact. Never subtract the two
    edge centers. Units are those of the supplied coordinates.
    """
    if not all(math.isfinite(n) for n in (floor, tolerance, edge_band)):
        raise ValueError("Distances must be finite")
    if tolerance < 0 or edge_band < 0:
        raise ValueError("Distances must be nonnegative")
    anchors, intervals, strikes = {}, [], []
    ids = prev = None
    lowest = math.inf
    peak = seen = 0
    at = which = None
    limits = {}
    for frame, points in samples:
        if not points or not math.isfinite(frame) or (prev is not None and frame <= prev):
            raise ValueError("Expected an ordered series of nonempty frames")
        if ids is None:
            ids = set(points)
        if ids != set(points):
            raise ValueError("Vertex set changed during the shot")
        if not all(len(p) == 3 and all(map(math.isfinite, p)) for p in points.values()):
            raise ValueError("Expected finite XYZ positions")
        height = min(p[2] for p in points.values()) - floor
        lowest = min(lowest, height)
        state = "air" if height > tolerance else "below" if height < -tolerance else "contact"
        edge = set()
        if state == "contact":
            edge = {i for i, p in points.items() if p[2] - floor <= min(tolerance, height + edge_band)}
        if intervals and state == "contact" and intervals[-1]["state"] == "air":
            strikes.append(frame)
        if not intervals or intervals[-1]["state"] != state:
            intervals.append({"state": state, "first": frame, "last": frame, "samples": 0,
                              "edge_changes": [], "comparisons": 0, "drift": None})
        row = intervals[-1]
        row["last"] = frame
        row["samples"] += 1
        if anchors and edge and edge != set(anchors):
            row["edge_changes"].append(frame)
        fresh = {}
        for i in sorted(edge):
            xy = tuple(points[i][:2])
            if i in anchors:
                dist = math.dist(anchors[i], xy)
                row["comparisons"] += 1
                row["drift"] = max(row["drift"] or 0.0, dist)
                if at is None or dist > peak:
                    peak, at, which = dist, frame, i
            fresh[i] = anchors.get(i, xy)
        anchors = fresh
        if not seen:
            limits["first"] = frame
        seen += 1
        prev = frame
    if not seen:
        raise ValueError("No samples")
    limits["last"] = prev
    return dict(samples=seen, **limits, lowest_height=lowest, floor=floor, tolerance=tolerance,
                edge_band=edge_band, landings=strikes, intervals=intervals,
                largest_drift=peak if at is not None else None,
                drift_frame=at, drift_vertex=which)


def evaluate(scene, mesh, support, start, end, steps, indices):
    import bpy
    count = None
    for tick in range(start * steps, end * steps + 1):
        frame, frac = divmod(tick, steps)
        scene.frame_set(frame, subframe=frac / steps)
        deps = bpy.context.evaluated_depsgraph_get()
        obj = mesh.evaluated_get(deps)
        world = obj.matrix_world
        if support is not None:
            world = support.evaluated_get(deps).matrix_world.inverted() @ world
        vertices = obj.data.vertices
        if count is None:
            count = len(vertices)
            if indices and (min(indices) < 0 or max(indices) >= count):
                raise ValueError("A vertex index is out of range")
        if count != len(vertices):
            raise ValueError("Vertex count changed during the shot")
        points = {i: tuple(world @ vertices[i].co) for i in (indices or range(count))}
        yield tick / steps if frac else frame, points


def main(args):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--mesh", required=True, help="one mesh containing a single foot")
    parser.add_argument("--vertices", nargs="+", type=int, help="sole indices in an evaluated mesh")
    parser.add_argument("--support", help="optional rigid platform. Its local Z is up")
    parser.add_argument("--floor", type=float, default=0, help="height of the support plane")
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--subdivisions", type=int, default=1)
    parser.add_argument("--tolerance", type=float, default=0.001, help="vertical contact tolerance")
    parser.add_argument("--edge-band", type=float, default=0.00002, help="height above the lowest vertex")
    parser.add_argument("--out", type=Path, help="write a new JSON file")
    options = parser.parse_args(args)
    if options.end < options.start or options.subdivisions < 1:
        parser.error("Expected start <= end and positive subdivisions")
    if options.support == options.mesh:
        parser.error("Use a separate support object")
    if not options.scene.is_file() or options.scene.suffix.lower() != ".blend":
        parser.error("Expected a local .blend file")
    if options.out and options.out.suffix.lower() != ".json":
        parser.error("Use a new .json file for --out")
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(options.scene.resolve()), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    mesh = scene.objects.get(options.mesh)
    if mesh is None or mesh.type != "MESH":
        parser.error("Choose an existing mesh in the active scene")
    support = scene.objects.get(options.support) if options.support else None
    if options.support and support is None:
        parser.error("Support object not found in the active scene")
    positions = evaluate(scene, mesh, support, options.start, options.end,
                         options.subdivisions, options.vertices)
    report = analyze(positions, floor=options.floor, tolerance=options.tolerance,
                     edge_band=options.edge_band)
    report.update(mesh=mesh.name, support=options.support, subdivisions=options.subdivisions,
                  units="support local" if support is not None else "world")
    if options.out:
        with options.out.open("x", encoding="utf8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False, allow_nan=False)
            f.write("\n")
    print("SOLE", json.dumps(report, allow_nan=False))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
