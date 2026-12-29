---
name: minecraft-assets
description: Build or review Minecraft animation sets, props and character skins. Use for confusing geography, generic silhouettes, wrong item scale, missing textures or UV defects in Blender.
---

# Sets and props

Test the scene from the delivery camera. Put a character at the intended scale next to a doorway, a destination and a landmark that survives the reverse angle. Check the route at playback speed before adding detail.

- **Set.** Use an original block layout or a world the project can use. Give the foreground, action area and distant silhouette different depths. If a post hides the first beat, try moving the post first.
- **Character.** Check body type, sleeves and overlay UVs on the intended rig. A skin can carry a distant extra. Add geometry for a visible change in profile, grip, articulation or continuity.
- **Prop.** Identify the pack, version, model and pivot. Use an available item import when appropriate. For a custom item, match texel density and review it face-on, in profile and inside the hand.
- **Pixels.** Check pack order, animated atlas frames, mirrored UVs and cutout edges. Try nearest sampling on pixel art. Soft masks and data maps can need different filters. Inspect both a full-size still and the moving shot.

## Check a local scene

Run from this skill directory with Blender 5.x. Supply an absolute scene path when working elsewhere.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/inventory.py -- scene.blend
```

Add `--object "Roof"` to filter mesh names, `--ice` to enable an installed Ice Cube extension for this session, or `--json` for the full report. The tool reads the active scene without saving it.

Inspect the flagged nodes and the visible materials. Unused texture branches, generated mapping, linked instances and image sequences can change the result. A pack label alone does not establish provenance.
