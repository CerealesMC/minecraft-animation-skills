---
name: minecraft-camera
description: Design or refine a Minecraft camera move in Blender. Use for tracking shots, flight paths, eye lines, screen direction and the cut between moving subjects.
---

# Camera

Identify what the audience should follow, what starts the move and what stops it. Keep a locked view for comparison.

1. Block the two endpoint compositions, subject size, horizon and focus target. Separate position, aim and roll. Inspect the paths between the poses before smoothing curves. For a close face, test camera distance together with focal length.
2. Keep room on the destination side. Use a near object for parallax and a stable landmark for direction. If a head target transmits every footstep, try following the larger body motion, then recover the eyes at the key moment.
3. For a moving trail, track the leading point through turns. For a flight, check the outside wing tip as well as the body. At a cut, compare subject position, gaze, speed and which side of the action axis the camera occupies.
4. Play the locked and moving versions at delivery size with motion blur and effects restored. Keep the move that reveals the action most clearly.

## Compare two views

Run from this skill directory with Blender 5.x. The command reads the file without saving changes.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/framing.py -- scene.blend --target Glider --start 8 --end 50 --locked 12 --subdivisions 2
```

This freezes a comparison view at frame 12 while the subject keeps moving. Use `--bone Head` on an armature, `--ice` for an installed Ice Cube extension, `--cuts 24 39` to exclude discontinuities made with the same camera object and `--json` for all samples.

Margins refer to a point in the full frame, measured from the top left. The point is the object origin or the bone head. Put a temporary marker on a tip if that is the point at risk. Check for occlusion and editorial crops in the render. A speed peak can be an intentional accent.

## Follow the whole line

Mark the nearest shoe, the leading face and the last follower in the delivery camera. Track the direction of travel independently of vertical body bounce. Compare the headroom at the start, the widest group spread and the final catch-up. The tightest edge margin can occur between those three poses.

At each close-up, check all four borders for a hand or a second face entering before its cue. At ground level, scrub the foreground at footfall. Shift a stem or change the sight line if it hides the planted edge. On the return to a wide shot, keep the slowest follower visible through takeoff, peak and landing. Check the shadow too.
