---
name: minecraft-lighting-passes
description: Render a controlled sequence of lighting comparisons from a saved Blender scene. Use to diagnose an unreadable face, weak rim light or unclear source before grading.
---

# Lighting passes

Work on a saved copy in background mode. Start with a readable pose, then test its neighbours. List the available light names to choose matching groups.

```sh
blender -b --disable-autoexec shot.blend --python-exit-code 1 -P scripts/passes.py -- --list
blender -b --disable-autoexec shot.blend --python-exit-code 1 -P scripts/passes.py -- --frames 18 23 29 --step "edge=Rim*" --step "spark=Fire*|Contact*" --out comparisons --scale 50 --samples 24
```

- The first image mutes every matched light. Each subsequent step restores one group up to its original visibility. The final image uses the scene's light flags. Unmatched lights, world illumination and emissive meshes stay present in every image.
- Use unique labels, exact names or case-sensitive shell patterns. A vertical bar joins patterns in one step. No light can belong to multiple groups. The output folder must be new.
- Keep the lens, exposure, frame and subject identical within a row. Compare the eye, edge of the hand and brightest patch. A reflection on the face should point back to the source. Watch for a rim that attracts attention before the action.
- Read the report for the active camera, grouped light names, current energy and render flags. Energy units differ by light type. The script skips the sequencer and compositor for a direct lighting comparison. Hidden collections and shader emission can still affect the interpretation.
- If a light's render visibility is keyed, inspect its evaluation or use an unkeyed duplicate for tests. Confirm the exported frame and the sequence at normal speed. Do not assume the brightest variant is the best.

Run without `--samples` for scene sampling settings. Cycles supports a sample cap for faster reviews. The script leaves the source file intact.
