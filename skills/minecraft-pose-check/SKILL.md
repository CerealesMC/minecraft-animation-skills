---
name: minecraft-pose-check
description: Check Minecraft arm poses in Blender and final renders, especially a folded wrist, broken silhouette, disappearing elbow, slipping weapon or blade crossing another character. Use on Ice Cube or a named bone chain before rendering, after retiming or when a screenshot looks wrong. Compare matched takes and report exact frames for an animator.
---

# Pose Check

Start with the shot the viewer flagged. Keep the scene and previous render intact. If the only evidence is a still or a film, describe the visible outline and leave the 3D joint angle unmeasured. Find the shot in the editable scene if available.

## Inspect the right frames

1. Match the camera, side of the character, frame rate and first frame of the export. A horizontal flip can swap screen direction. At time `t` seconds use `first + floor(t * fps)` on an unretimed, constant-rate shot. Check either side of a cut.
2. Watch once at speed. Freeze the anticipation, contact, worst-looking pose and recovery. Trace the shoulder, elbow, wrist, grip and tool tip. Is the hand tucked into the sleeve, hiding behind the torso or bending back on itself? Check a side view and the delivery camera.
3. Identify the held interval and the bone axes before measuring. Mark the intended contact frame. Protect an intentional windup, impact, release or handoff. Split the scan at a change of grip.

## Run a read-only pass

Run these commands from this skill directory. Use a new local output path each time. Substitute the actual names and frames. Blender 5.x opens the file with embedded scripts disabled. Add `--ice` only for a scene requiring an already installed, trusted Ice Cube extension. Check the rig evaluates correctly.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/pose_check.py -- lift.blend --list
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/pose_check.py -- lift.blend --rig Guard --side left --start 152 --end 173 --subdivisions 4 --torso Chest --prop Sword --grip 0 0 0 --avoid BystanderHead --avoid Cape --out before.json
```

- Start with just `--rig` and the frame range for both arms. The default Ice Cube chain uses `Left Arm Upper Deform`, `Left Arm Lower Deform` and `Left Arm Wrist Control`, mirrored for the right. For a different rig use `--side right --chain "upper.R" "lower.R" "hand.R"`. Choose connected bones pointing from shoulder to fingers. A pole target or perpendicular control gives misleading angles.
- Choose one hand for `--prop`. The prop origin tracks drift. Give `--grip X Y Z` only for a known handle point in local prop coordinates. A point on the pommel gives a false reach warning. Use one `--avoid` per nearby obstacle mesh, in order. For a prop with separate parts, test the blade with `--collision Blade Head`. Skip intentional contact with the holding fingers. Test the impact target separately to verify the intended first touch.
- Use `--subdivisions 1` for an initial scan, then 2–8 for a short fast move. The two end frames are included. The timeline camera follows shot markers. `--camera` forces a specific view. `--check-frame` adds hand cropping to the alerts. `--json` prints the complete report.
- Start with review thresholds of 48° for the wrist, 135° for the elbow and 32° per frame for a sudden change in either bend. A straight chain reads 0°. Adjust `--wrist`, `--elbow` and `--snap` for the character. The spatial angle measures the change of direction between bones. Pure twist can still pinch a sleeve. Inspect the actual skin.
- Inspect a projected fold or shortening in motion. A torso overlap can be an intentional pose with good contrast. A mesh alert means sampled surfaces overlap. Containment, thin fast objects, transparent pixels, unsampled instants and compositing can change the visible result. Check separately when there is no matching perspective or orthographic camera.

## Compare and repair

Regenerate the report with identical settings on a revised copy. Make a private HTML board with Python 3.10+. Matching local movies need FFmpeg and FFprobe on PATH. Omit both movies for joint diagrams. Omit the second pass for a single review.

```sh
python scripts/review.py before.json --other after.json --movie before.mp4 --other-movie after.mp4 --first 1 --side left --frames 152,163,167,173 --output compare.html
```

`--first` gives the Blender frame at video index zero. For a standalone clip starting at 152, use `--first 152`. Use original uncropped frames before stabilizing, adding bars or changing speed. Specify up to nine whole frames or let the helper choose. For a subframe peak inspect both adjacent whole frames. Use `--lang fr` for a French board. Keep the report and its embedded stills with the local project.

If the prop is stable and the wrist folds, preserve the working edge at contact. Move the shoulder first, open the elbow, then align the palm with the forearm. Check pole direction, roll, sleeve deformation, thumb clearance and the grip in profile. Recheck the tip against nearby faces and capes after changing the arc. Use eye lines and silhouettes to choose between physically valid takes.

Return exact frame ranges, peak and units, a short description of what the viewer sees, the smallest useful correction and a matched recheck. Distinguish a rig warning from a visible defect. Hide the guides, inspect adjacent cuts and play at delivery speed before recommending a take. Never treat a clear report as artistic approval.
