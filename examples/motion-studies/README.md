# Motion studies

Open [the player](index.html) after extracting the whole folder. No server, login or add-on is required. Select a study, use the arrow keys to step, or play it at full, half or quarter speed. **Keys** shows the sampled poses. The player holds for six extra frames when a loop ends. This pause is only for inspection.

Four exercises ship as practice files. Build the last two with [Stride](#stride) and [Glance](#glance) below. Each one uses a simple new stage, editable meshes, independent actions, lights and a camera. No production scene, character rig, map, soundtrack or full film is included. Frames start at 1. Stride and Glance run at 60 fps. The other four exercises run at 30 fps.

| Study | Blender file | Selected frames | What to look for |
| --- | --- | --- | --- |
| Vanadia | [parry.blend](parry.blend) | 249–279 | Leave space at 264, meet at 265 and follow the direction of the deflection at 268. |
| La fugueuse | [strike.blend](strike.blend) | 8–43 | Compare the hang at 14 with the approach at 22. The hammer meets its target at 23. Compression peaks at 25. |
| Le raccourci | [bank.blend](bank.blend) | 167–194 | Watch the lower wing at the surface and the opposite tip in silhouette. The wide view makes both visible. |
| FairyNetwork | [relay.blend](relay.blend) | 158–205 | The visitor brakes and lands. The crystal responds later. Try offsetting only that light. |
| À la file | [Build stride](#stride) | 21–68 | Follow the heel and toe across the marks before the other foot takes the weight. |
| À la file | [Build glance](#glance) | 511–575 | Shift the eyes before the turn and watch the mouth follow. |

## In Blender

1. Open a study in Blender 5.2. Press Numpad 0 for the camera and Space to play. Choose the rendered viewport or F12 to see the study lights. The embedded text called **Start here.txt** lists the cues.
2. Select an animated object in **01 Motion** and open the Dope Sheet. Move one key or a related group. Leave the contact marker in place for the first test. The displayed examples use linear interpolation between the sampled keys.
3. For a tool replacement, align the new prop at contact and parent it to the guide while preserving the world transform. Hide the original mesh in the render. Check the new silhouette from the side, then inspect the hand on your own rig.
4. Save a copy with a new filename. The previews remain unchanged and can serve as a baseline. The Blender output path is relative to the study.

**AI prompt to try**

```text
Open a copy of parry.blend. Test Blade against Bolt over 249–279.
Move the recovery four frames later without moving contact.
Compare the approach, first touch and separation from a second angle.
Report the first intersecting frame and one visible tradeoff.
```

The optional minecraft-continuity skill checks the evaluated mesh surfaces at integer frames. To verify the original parry, run this from the continuity skill folder with Blender on PATH. Supply the real path to this exercise.

```sh
blender -b --factory-startup --disable-autoexec "/path/to/parry.blend" --python-exit-code 1 -P scripts/continuity.py -- --range 249 279 --pair Blade Bolt --first 265
```

## In After Effects

Run [Impact-Timing.jsx](Impact-Timing.jsx) through **File → Scripts → Run Script File**. The script adds a 31-frame composition, a second diagram composition and editable lights. It has no external media dependencies.

**Contact** is at 16/30 seconds, the seventeenth sample. **Peak light** follows one frame later. The markers refer to the production timing. The simplified Blender blade and the 2D diagram have different outlines. Use the first contact as the common anchor. Disable **DIAGRAM** for transparency, replace the pivot motion and check your own shot before copying any flashes.

## Motion data

[poses.json](poses.json) holds just the sampled curves. The first column is a source frame, followed by XYZ position, a WXYZ quaternion and XYZ scale. A child track uses its parent’s coordinate system. In Glance, Gaze follows Blink, which follows Head. The camera replaces scale with lens in millimetres on a 36 mm sensor and two shifts. To regenerate a study, run the builder bundled with the minecraft-motion-templates skill from its own folder.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --start 1 --stretch 2 --out slow.blend
```

In the slower version contact moves to 33. The command uses the bundled curves. The separate `--poses` option accepts a **single-study export** from the atlas. Keep the four-study library intact.

CerealesMC · Minecraft Animation Skills

## Stride

Open the [60 fps walk](index.html#stride) from the full download. Step through the mint heel at 21, the flat sole at 32 and the transfer to the second foot at 44. The camera moves, so use the floor marks to judge slip.

This exercise uses a pair of teaching shapes and the beat spacing of *À la file*. Rebuild it locally from the root of this repository. The first command creates a fresh file. The second samples quarter frames and compares each supporting vertex with its own earlier position.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/minecraft-motion-templates/scripts/build.py -- stride --out stride.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/minecraft-animation/scripts/sole.py -- stride.blend --mesh "Lead boot" --start 21 --end 44 --subdivisions 4 --out stride-report.json
```

Expect one continuous contact and a change of supporting edge around 32. Try raising the mint boot slightly at 32 and repeat the test with a different output name. Can you see the same gap in a side view?

## Glance

[![Study head reacting to an amber signal](previews/glance-cover.jpg)](index.html#glance)

Open [the player](index.html#glance) from the extracted folder. Select **Glance** and slow it to half speed. At 525 the eyelids close. By 535 both pupils are visible again. At 545 an amber cue appears to the left. Look for the eyes moving first, then the tilt of the head and the change in the mouth.

Run this from the repository root with Blender 5.2 on your PATH.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/minecraft-motion-templates/scripts/build.py -- glance --out glance.blend
```

- Move **Gaze** along its local X axis. It drives both pupils. On this stage keep X between −0.11 and +0.11 so the pupils stay inside the whites.
- **Gaze** is a child of **Blink**. **Blink** and the separate closed **Lids** inherit **Head**. Keep the two lid actions together if you retime the blink.
- Select **Head** in the Dope Sheet. Shift the keys from 551 onward four frames later. Keep **Signal** and **Gaze** fixed. Play both versions and compare the instant when you understand what the character has noticed.
- Set the end frame to 579 to include the delayed keys. Cover the mouth and watch once more.

The motion uses the timing of *À la file* on a new mechanical head. The visual cue replaces a sound so the exercise works silently. The transforms belong to this study. To apply it to another rig, transfer the intervals and check the result through that shot’s camera.
