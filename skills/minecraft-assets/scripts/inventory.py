"""Inspect materials and texture sources in a Blender scene without saving it."""

import argparse
import json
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


def walk_texture_nodes(tree, seen):
    if not tree or tree.as_pointer() in seen:
        return
    seen.add(tree.as_pointer())
    for n in tree.nodes:
        if n.type == "GROUP":
            yield from walk_texture_nodes(n.node_tree, seen)
        elif n.type == "TEX_IMAGE" and n.image:
            yield n


def source_status(image):
    if image.source in {"TILED", "SEQUENCE", "MOVIE"}:
        return "inspect frame sequence or tiles"
    if image.packed_file or len(image.packed_files):
        return "packed"
    if image.source != "FILE":
        return "internal"
    raw = image.filepath
    if not raw:
        return "missing"
    if raw.startswith("//") and not raw.startswith("///"):
        raw = bpy.path.abspath(raw, library=image.library)
    if raw.startswith(("\\\\", "//")):
        return "inspect network path"
    return "external" if Path(raw).is_file() else "missing"


def main():
    ap = options()
    ap.add_argument(
        "--object", default="", help="Filter by part of a mesh object name."
    )
    a, sc = open_scene(ap)
    rigs = [
        {"name": r.name, "bone": len(r.pose.bones)}
        for r in sc.objects
        if r.type == "ARMATURE"
    ]
    meshes = [
        o
        for o in sc.objects
        if o.type == "MESH" and a.object.casefold() in o.name.casefold()
    ]
    if a.object and not meshes:
        ap.error("No matching mesh in the active scene.")
    mats = {}
    no_uv = set()
    pack = set()
    for obj in meshes:
        for slot in obj.material_slots:
            m = slot.material
            if not m or not m.node_tree:
                continue
            if m not in mats:
                records = []
                for node in walk_texture_nodes(m.node_tree, set()):
                    im = node.image
                    s = source_status(im)
                    size = (
                        list(im.size)
                        if s in ("packed", "internal", "external")
                        else None
                    )
                    records.append(
                        {
                            "image": im.name,
                            "status": s,
                            "filter": node.interpolation,
                            "size": size,
                            "coordinates_connected": node.inputs[0].is_linked,
                        }
                    )
                mats[m] = {"material": m.name_full, "images": records, "objects": []}
                if m.get("texture_pack"):
                    pack.add(str(m["texture_pack"]))
            row = mats[m]
            if obj.name not in row["objects"]:
                row["objects"].append(obj.name)
            if not obj.data.uv_layers and any(
                not i["coordinates_connected"] for i in row["images"]
            ):
                no_uv.add(obj.name)
    entries = [m for m in mats.values() if m["images"]]
    images = [i for m in entries for i in m["images"]]
    missing = sorted({i["image"] for i in images if i["status"] == "missing"})
    filters = sorted({i["image"] for i in images if i["filter"] != "Closest"})
    other = sorted({i["image"] for i in images if i["status"].startswith("inspect ")})
    detail = {
        "meshes": len(meshes),
        "armatures": rigs,
        "declared_packs": sorted(pack),
        "materials": entries,
        "missing_images": missing,
        "other_filters": filters,
        "no_default_uv": sorted(no_uv),
        "review": other,
    }
    if a.json:
        emit_report(detail)
        return
    print(
        "Meshes",
        len(meshes),
        "| Armatures",
        len(rigs),
        "| Textured materials",
        len(entries),
    )
    for label, vals in (
        ("Declared packs", sorted(pack)),
        ("Missing images", missing),
        ("Filters to review", filters),
        ("Missing default UVs", sorted(no_uv)),
        ("Sources to review", other),
    ):
        print(label, len(vals), "|", ", ".join(vals[:6]) or "none")
    print("Nodes can be inactive. Check materials and UVs on rendered images.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Scene check failed: {exc}") from None
