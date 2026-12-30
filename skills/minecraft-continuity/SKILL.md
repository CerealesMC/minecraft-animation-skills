---
name: minecraft-continuity
description: Inspect mesh intersections and prop continuity in a Blender shot. Use when a sword clips a sleeve, a hand misses a prop, or an item jumps across a cut.
---

# Continuity

Run from this skill directory in a fresh Blender background process on a saved copy. Identify the actual render meshes in the Outliner. One object often contains the visible blade and a hand control can be an empty. Inspect the visible mesh.

```sh
blender -b --disable-autoexec shot.blend --python-exit-code 1 -P scripts/continuity.py -- --range 21 33 --pair Head Target --first 23
blender -b --disable-autoexec shot.blend --python-exit-code 1 -P scripts/continuity.py -- --range 1 48 --pair Sword Body --pair Sword Floor --clear --prop Sword --cuts 24 --out check.json
```

1. Start with the contact and one frame on each side. Check additional pairs over the entire follow-through. Name the meshes and the interval in the result.
2. For a cut, supply its first incoming frame. The report compares evaluated transforms, assigned materials and render flags at the exit and entrance. Translation is in scene units. There is no universal jump threshold. Tune distance and rotation to the action.
3. Check the flagged frames from the camera. An intended impact can intersect. A cut to a new lens can change screen position without moving the object. Check the grip, screen direction, silhouette and weight in playback.
4. Return the first unexpected frame, one specific adjustment and a second check after the edit. Preserve the original file.

Surface intersections use evaluated polygons, including deformations. Complete containment, texture alpha, hidden collections, modifiers that run only during rendering and events between samples can escape this check. A report with no intersections only describes the supplied pairs at integer frames. The script writes the report before failing a requested assertion. It never saves the scene.
