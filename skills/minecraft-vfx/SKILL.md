---
name: minecraft-vfx
description: Design Minecraft particles, water and trails. Add editable impact lights or a logo reveal in After Effects. Check timing, duplicate frames and loop seams.
---

# Effects and delivery

Identify the source, first visible instant and end of the effect. Review the clean action. If the cause is unclear, adjust the pose or framing before adding layers.

- **Impact.** Place the emitter on the surface that was struck. Separate the flash, the fragments flying out from the surface and the dust that lingers. Check reflected light and occlusion behind fingers. Stop emission before shrinking the remaining particles.
- **Water.** Order obstacles along the slope. Let the leading edge reach each one before the current takes over. Hold foam at collisions and give floating objects different delays. Turn off reflections briefly to read the flow.
- **Trail.** Sample the world path, inspect point spacing through turns, and separate tip, tail and fade. Check depth order where the trail crosses the character.
- **Loop.** Seed particles that should already be airborne on frame 1. Match population, light and velocity across the seam. Keep a duplicate return key outside the exported duration.

## Finish the shot

Conform the plate rate and dimensions. In After Effects, verify the origin and vertical axis of any projected points against the actual layer. Separate plate, color, diffusion, impact and sound. Inspect alpha edges against dark and bright backgrounds. Review with the glow off, then with the final composite. Reopen any editable handoff and verify its linked media.

## Apply editable lights in After Effects

Use [Impact Lights](assets/Impact-Lights.jsx) for a keyed flash, two bounces, a moving glow, a vignette or a bloom and exposure pass. Run the file via **File → Scripts → Run Script File**. Select **Demo** for a self-contained six-second composition. It works without an imported movie. Press **U** with the desired layers selected to inspect the keys.

For an existing composition, place the playhead on the impact for Brass or Ice, or at the start for the other presets. Select one unparented 2D layer to start a light at its current anchor, or use the composition center. The script samples the position once. Select the new layer and press **P** to adjust it. Crystal follows the example trajectory, so adapt its Position keys to the shot. Adjust the opacity under **T**. A single Undo removes the group.

The timing comes from a 30 fps shot. Keys retain their time offsets in seconds at other frame rates. The layer stops at the end of the composition. Leave six seconds of room for a complete light path. Use a clean plate for the finishing pass to avoid doubling an existing grade. This file runs in After Effects on the artist's machine. Deliver it as a file when the local app is unavailable.

## Animate a title or logo

Run [Logo Landing](assets/Logo-Landing.jsx) in After Effects. Use **Demo** to inspect the native lantern example without importing footage. For a shot, use one unlocked, visible, unparented 2D layer with joined Position dimensions. Set the resting position and scale first. Put the playhead at the desired entrance and choose **Apply**. Press **U** to review the rise, tilt and settle.

The move spans 87 samples at 30 fps. **Fit** shortens the move for a shorter layer. **Fade in** hides the layer before the entrance. Turn it off if opacity belongs to another animation. Turn off **Tilt** to leave Rotation alone. The script checks all channels it would touch before writing any keys. If a required channel has keys or an expression, use a fresh precomp or select another layer. A single Undo reverts the operation.

## Check the file

Use Python 3.10+, FFmpeg and FFprobe from this skill directory.

```sh
python scripts/check_export.py plan.mp4 --fps 30 --frames 180 --marker 76 --loop --audio
```

The frame count, frame timing and audio flags are optional assertions. Repeat `--marker` for additional events. Frame 1 is the first displayed frame. The optional loop check compares the last and first thumbnails with their neighbors.

The script reports candidate transitions from small RGB thumbnails. A flash or a cut can produce a legitimate peak. A held pose can produce a near-zero difference. Watch the seam in motion and check sound separately. A present audio stream can still be silent.
