---
name: minecraft-motion-templates
description: Build Blender practice scenes from short motion samples of a hammer strike, glider bank, deflection, landing, rolling foot plant or change of gaze. Use for animation templates, key timing and an After Effects contact cue.
---

# Motion templates

These six exercises use new geometry, lighting and stages. Four use selected transforms from original productions. Stride and Glance use newly keyed teaching models with their own cameras. They share timing cues with the film. Blender interpolates between retained poses. Production rigs, source scenes, soundtracks and video stay outside the skill.

Run from this skill directory in a new Blender 5.x background session. The builder refuses to operate on an open file.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- strike --out strike.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- stride --out stride.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- glance --out glance.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --start 1 --stretch 2 --out slow.blend
```

| Study | Source frames (30 fps unless noted) | Edit to try |
| --- | --- | --- |
| `strike` | La fugueuse 8–43 | Hold the peak at 14 one frame longer. Keep contact at 23 and inspect compression at 25. |
| `bank` | Le raccourci 167–194 | Keep the far wing high. Move the near tip's contact window at 180–185, then check the silhouette. |
| `parry` | Vanadia 249–279 | Pin the bolt to the blade at 265. Widen the recovery after 268. |
| `relay` | FairyNetwork 158–205 | Hold the landing at 178. Move the crystal's light cue away from 191 and review the delay. |
| `stride` | À la file 21–68 at 60 fps | Follow the mint sole from heel to toe before the amber boot takes the load at 44. |
| `glance` | À la file 511–575 at 60 fps | Shift Head after the eyes. Keep the cue still. |

In the shot atlas, choose **Use poses** on a linked study. The panel shows the source frames, tracks, markers and a command to rebuild the study. Downloading the JSON is optional. To use a saved or edited export, place it in this directory and pass its filename.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --poses parry.poses.json --out variation.blend
```

Keep the track names, rows and frame numbers intact. Edit a position or a rotation value. Normalize each WXYZ quaternion and keep scales positive. The JSON uses source frames even when the panel previews a slower playback. Use the command options to move the keys.

1. Keep a copy. In the Dope Sheet, move matching keys across the tracks. A stretch of two doubles each interval. The optional start changes the first frame. Markers follow the mapping.
2. Replace the study object by parenting your prop to it with the intended **local** offset. Hide only the guide mesh from renders. Keep its keys and pivot. For rigid tools, check wrist contact separately on the production rig.
3. Compare the first, contact and recovery frames from the camera and from the side. Recheck intermediate frames after changing the model or interpolation.
4. For compositing, run `assets/Impact-Timing.jsx` in After Effects. It creates a separate composition with editable cues. Align the contact marker to your shot before copying keys.

To inspect the numbers, open `assets/poses.json`. The location, WXYZ quaternion and scale belong to the parent space of each object. This is world space for unparented objects. In Glance, the pupils are local to Blink, which is local to Head. The last three fields on a camera track store focal length and two lens shifts for a 36 mm sensor. Retain the frame range and check the action again after changing rigs.

## Retiming a walk

In `stride`, step through 21, 32 and 44. The mint boot rolls over a fixed mark, the other boot passes underneath, and the weight changes sides. Build a second copy with `--start 1 --stretch 2`. The same poses now land on 1, 23 and 47. Change the timing of the swinging boot alone and look for the instant when neither foot supports the weight.

Keep the ground marks fixed. With `minecraft-animation` installed, run `scripts/sole.py` from that skill on the mesh `Lead boot`. Its first full contact should span 21–44 in the normal exercise. The geometry and camera are teaching aids. Only the timing is shared with the film.

## Separate the eyes and head

In `glance`, the amber signal is a timing guide. Look at **Gaze** in local X at 545 and 550. The pupils share a control parented to **Blink**. **Blink** and **Lids** both inherit **Head**. Keep the lid actions together. Move the **Head** keys after 550 four frames later. Compare the gaze before and after at normal speed. A legible glance still works when the mouth is hidden.

The practice geometry limits the local pupil offset to ±0.11 units. Set a separate limit on any other model. Use the skill `minecraft-acting` to plan an alternate cue before moving a production control.
