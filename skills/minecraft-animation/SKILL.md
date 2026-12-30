---
name: minecraft-animation
description: Animate Minecraft characters, creatures or groups in Blender. Diagnose a sliding grip, rigid walk, drifting foot, mechanical crowd or unreadable facial reaction. Includes optional Ice Cube checks.
---

# Character animation

Locate the active rig, controls and skin. Preserve a baseline and change a copy. Judge the pose at delivery size with a locked camera before changing the camera move.

- **Hands.** Place the working face of the tool at contact. Fit the shaft between the palm and fingers. Shape the thumb in opposition. Give one control ownership of the prop during the hold. For a two-handed grip, target the other hand to a point on the shaft. Avoid constraint cycles. Match world pose and velocity when switching to a free prop.
- **Weight.** Identify anticipation, contact, compression and recovery. Move the torso to leave room at the elbow. Track the planted point in the support's space until the pivot rolls onto the toes. For a creature, shift the pelvis over the loaded foot and follow the turn through the neck and tail.
- **Face.** Decide what the character has noticed. Test the eyes leading the head, check eyelids halfway through a blink, and uncover the eyes at the reaction. Keep the skin and animated facial features from doubling up.
- **Crowd.** Start reactions from a visible cause. Offset head turns, weight shifts and first steps by distance and sight lines. Review the background silhouettes in motion.

For a locked grip with a bent wrist, inspect the elbow and hand in profile and from the delivery camera. If installed, use `minecraft-pose-check` on that interval before approving the pose.

## Inspect a hold or plant

Run from this skill directory with Blender 5.x. Each command opens a local file without saving it. Replace the example names with the scene's controls. Add `--ice` if the rig needs the installed Ice Cube extension to evaluate.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/contact.py -- scene.blend --list
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/contact.py -- scene.blend --rig Rider --prop Lever --side right --axis X --start 8 --end 24 --subdivisions 4 --obstacle Visor
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/contact.py -- scene.blend --rig Rider --bone "Left Leg IK" --support Bridge --start 8 --end 13
```

Pick the prop's longitudinal local axis. For a custom rig specify the wrist with `--bone`. On a compatible hand the extra angle compares the shaft with the line across the finger bases. An intentional tilt is valid. Compare changes over the interval that should stay fixed.

Without a prop, the tool tracks the bone head or its tail with `--tail`. Distances use the chosen reference space. A control can be stable while the sole slides. For an obstacle, the report separates actual surface crossings from `bounds_only` samples. Overlapping boxes can mean empty space or a fully enclosed mesh. For fast motion, narrow the interval and try `--subdivisions 8` or higher. Inspect the mesh between keys even when no crossing was sampled.
