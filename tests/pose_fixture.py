"""Tiny rig and blocks used only by the pose-check regression tests."""
import sys
from math import radians

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 8
scene.render.resolution_x, scene.render.resolution_y = 640, 360
bones = bpy.data.armatures.new("Arms")
rig = bpy.data.objects.new("Guard", bones)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for direction, x in [("Left", -1), ("Right", 1)]:
    prev = None
    for segment, a, b in [("Upper Deform", -1.5, -.5), ("Lower Deform", -.5, .5), ("Wrist Control", .5, 1.25)]:
        bone = bones.edit_bones.new(direction + " Arm " + segment)
        bone.head, bone.tail = (x, a, 0), (x, b, 0)
        if prev:
            bone.parent = prev
            bone.use_connect = True
        prev = bone
bpy.ops.object.mode_set(mode="OBJECT")
for direction in ("Left", "Right"):
    hand = rig.pose.bones[direction + " Arm Wrist Control"]
    hand.rotation_mode = "XYZ"
    for i, degrees in enumerate((0, 0, 45, 90, 45, 0, 90, 0), 1):
        hand.rotation_euler = (0, 0, radians(degrees)) if direction == "Left" else (0, radians(degrees), 0)
        hand.keyframe_insert(data_path="rotation_euler", frame=i)

for name, pos in (("Sword", (-1, .5, 0)), ("Player", (-.88, .55, .04)), ("Rock", (2.04, .52, -.04)),
                  ("Chest", (-1, .875, -.5))):
    bpy.ops.mesh.primitive_cube_add(size=.21, location=pos)
    item = bpy.context.object
    item.name = name
    if name == "Sword":
        item.keyframe_insert(data_path="location", frame=1)
        item.keyframe_insert(data_path="location", frame=6)
        item.location.x = 2
        item.keyframe_insert(data_path="location", frame=7)
for start in (1, 7):
    bpy.ops.object.camera_add(location=(0, 0, 8))
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 7
    scene.timeline_markers.new("Shot " + str(start), frame=start).camera = cam
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
