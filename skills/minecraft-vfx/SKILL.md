---
name: minecraft-vfx
description: Design Minecraft particles, impacts, water and trails. Finish a Blender shot in After Effects or check a video export for timing issues, repeated frames and a bad loop seam.
---

# Effects and delivery

Identify the source, first visible instant and end of the effect. Review the clean action. If the cause is unclear, adjust the pose or framing before adding layers.

- **Impact.** Place the emitter on the surface that was struck. Separate the flash, the fragments flying out from the surface and the dust that lingers. Check reflected light and occlusion behind fingers. Stop emission before shrinking the remaining particles.
- **Water.** Order obstacles along the slope. Let the leading edge reach each one before the current takes over. Hold foam at collisions and give floating objects different delays. Turn off reflections briefly to read the flow.
- **Trail.** Sample the world path, inspect point spacing through turns, and separate tip, tail and fade. Check depth order where the trail crosses the character.
- **Loop.** Seed particles that should already be airborne on frame 1. Match population, light and velocity across the seam. Keep a duplicate return key outside the exported duration.

## Finish the shot

Conform the plate rate and dimensions. In After Effects, verify the origin and vertical axis of any projected points against the actual layer. Separate plate, color, diffusion, impact and sound. Inspect alpha edges against dark and bright backgrounds. Review with the glow off, then with the final composite. Reopen any editable handoff and verify its linked media.

## Check the file

Use Python 3.10+, FFmpeg and FFprobe from this skill directory.

```sh
python scripts/check_export.py plan.mp4 --fps 30 --frames 180 --marker 76 --loop --audio
```

The frame count, frame timing and audio flags are optional assertions. Repeat `--marker` for additional events. Frame 1 is the first displayed frame. The optional loop check compares the last and first thumbnails with their neighbors.

The script reports candidate transitions from small RGB thumbnails. A flash or a cut can produce a legitimate peak. A held pose can produce a near-zero difference. Watch the seam in motion and check sound separately. A present audio stream can still be silent.
