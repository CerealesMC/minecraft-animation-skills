# Motion studies

Open [the player](index.html) after extracting the whole folder. No server, login or add-on is required. Select a study, use the arrow keys to step, or play it at full, half or quarter speed. **Keys** shows the sampled poses. The player holds for six extra frames when a loop ends. This pause is only for inspection.

These four files are exercises rebuilt from selected motion keys. Each one uses a simple new stage, editable meshes, independent actions, lights and a camera. No production scene, character rig, map, soundtrack or full film is included. All frame numbers below are one-based at 30 fps.

| Study | Blender file | Selected frames | What to look for |
| --- | --- | --- | --- |
| Vanadia | [parry.blend](parry.blend) | 249–279 | Leave space at 264, meet at 265 and follow the direction of the deflection at 268. |
| La fugueuse | [strike.blend](strike.blend) | 8–43 | Compare the hang at 14 with the approach at 22. The hammer meets its target at 23. Compression peaks at 25. |
| Le raccourci | [bank.blend](bank.blend) | 167–194 | Watch the lower wing at the surface and the opposite tip in silhouette. The wide view makes both visible. |
| FairyNetwork | [relay.blend](relay.blend) | 158–205 | The visitor brakes and lands. The crystal responds later. Try offsetting only that light. |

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

[poses.json](poses.json) holds just the sampled curves. The first column is a source frame, followed by XYZ position in study coordinates, a WXYZ quaternion and XYZ scale. The camera replaces scale with lens in millimetres on a 36 mm sensor and two shifts. To regenerate a study, run the builder bundled with the minecraft-motion-templates skill from its own folder.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build.py -- parry --start 1 --stretch 2 --out slow.blend
```

In the slower version contact moves to 33. The command uses the bundled curves. The separate `--poses` option accepts a **single-study export** from the atlas. Keep the four-study library intact.

CerealesMC · Minecraft Animation Skills
