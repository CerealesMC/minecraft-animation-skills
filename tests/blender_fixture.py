"""Build a small test scene in an empty background Blender process."""

import sys
from pathlib import Path

import bpy

target = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
if target.exists() or target.suffix != ".blend":
    raise ValueError("Use an unused .blend path")
if not bpy.app.background:
    raise RuntimeError("Run inside a fresh background process")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 9
scene.render.resolution_percentage = 100
scene.render.resolution_x = 960
scene.render.resolution_y = 540


def cube(name, location, size):
    bpy.ops.mesh.primitive_cube_add(size=size, location=location)
    item = bpy.context.object
    item.name = name
    return item


platform = cube("Deck", (0, 0, 0), 0.1)
for frame in range(1, 10):
    platform.location.x = frame - 1
    platform.keyframe_insert("location", frame=frame)
scene.frame_set(1)
bpy.ops.object.armature_add()
rig = bpy.context.object
rig.name = "Rider"
rig.data.bones[0].name = "Foot"
rig.parent = platform
prop = cube("Lever", (0, 0, 0), 0.25)
prop.parent = platform
edge = cube("Visor", (2.5, 0, 0), 0.21)
for layer in list(edge.data.uv_layers):
    edge.data.uv_layers.remove(layer)
mat = bpy.data.materials.new("Test")
mat.use_nodes = True
missing = bpy.data.images.new("Missing", 16, 16)
missing.source = "FILE"
missing.filepath = "//absent.png"
texture = mat.node_tree.nodes.new("ShaderNodeTexImage")
texture.image = missing
texture.interpolation = "Linear"
edge.data.materials.append(mat)


def camera(name, x):
    lens = bpy.data.cameras.new(name)
    lens.type = "ORTHO"
    lens.ortho_scale = 6
    obj = bpy.data.objects.new(name, lens)
    scene.collection.objects.link(obj)
    obj.location = (x, 0, 5)
    return obj


moving = camera("Follow", 0)
moving.parent = platform
other = camera("Reverse", 5.5)
scene.camera = moving
for frame, cam in [(1, moving), (6, other)]:
    scene.timeline_markers.new(cam.name, frame=frame).camera = cam
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
