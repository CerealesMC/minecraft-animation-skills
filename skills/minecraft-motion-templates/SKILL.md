---
name: minecraft-motion-templates
description: Build Blender practice scenes from short motion samples of a hammer strike, glider bank, deflection or landing. Use for animation templates, key timing and an After Effects contact cue.
---

# Motion templates

These studies use selected transforms from original productions. The geometry, lighting and stage are new. Each camera follows the sampled motion. Blender interpolates between retained poses. The study omits actors, production scenes, soundtracks and video.

Run from this skill directory in a new Blender 5.x background session. The builder refuses to operate on an open file.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- strike --out strike.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --start 1 --stretch 2 --out slow.blend
```

| Study | Source frames at 30 fps | Edit to try |
| --- | --- | --- |
| `strike` | La fugueuse 8–43 | Hold the peak at 14 one frame longer. Keep contact at 23 and inspect compression at 25. |
| `bank` | Le raccourci 167–194 | Keep the far wing high. Move the near tip's contact window at 180–185, then check the silhouette. |
| `parry` | Vanadia 249–279 | Pin the bolt to the blade at 265. Widen the recovery after 268. |
| `relay` | FairyNetwork 158–205 | Hold the landing at 178. Move the crystal's light cue away from 191 and review the delay. |

In the shot atlas, choose **Use poses** on a linked study. The panel shows the source frames, tracks, markers and a command to rebuild the study. Downloading the JSON is optional. To use a saved or edited export, place it in this directory and pass its filename.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --poses parry.poses.json --out variation.blend
```

Keep the track names, rows and frame numbers intact. Edit a position or a rotation value. Normalize each WXYZ quaternion and keep scales positive. The JSON uses source frames even when the panel previews a slower playback. Use the command options to move the keys.

1. Keep a copy. In the Dope Sheet, move matching keys across the tracks. A stretch of two doubles each interval. The optional start changes the first frame. Markers follow the mapping.
2. Replace the study object by parenting your prop to it with the intended **local** offset. Hide only the guide mesh from renders. Keep its keys and pivot. For rigid tools, check wrist contact separately on the production rig.
3. Compare the first, contact and recovery frames from the camera and from the side. Recheck intermediate frames after changing the model or interpolation.
4. For compositing, run `assets/Impact-Timing.jsx` in After Effects. It creates a separate composition with editable cues. Align the contact marker to your shot before copying keys.

To inspect the numbers, open `assets/poses.json`. Locations are relative to the action. Rotations are WXYZ quaternions. Each camera includes a 36 mm equivalent focal length. Retain the frame range and check the action again after changing rigs.