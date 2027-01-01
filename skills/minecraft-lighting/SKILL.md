---
name: minecraft-lighting
description: Light a Minecraft shot in Blender or compare lighting passes. Use for a face lost in shadow, flat light, a moving emitter, fog, backlight or weak separation from the background.
---

# Lighting

Choose a few frames that capture the change, such as entering shadow, touching the source and looking back up. Lock color management, camera and exposure for the comparison.

1. Find a light source that belongs in the set. Start with the sky, sun or a large opening. Place the silhouette against a distinct value. Check how the two visible planes of a blocky face read.
2. Try a bounce from a lit surface to reveal the eyes. Preserve the contact shadow at the feet and beneath props. If attention drifts to the background, reduce its local contrast before pushing the key.
3. For a moving emitter, drive the light and visible source together. Review its path over the cheek, hand and set. Let distance and obstacles change the response. Check whether details return as the light recedes.
4. Compare small grayscale frames with and without glow. Watch the transition in motion for exposure jumps and flicker. Check pack order and emissive materials if one block behaves differently.

## Compare two patches

Run from this skill directory with Python 3.10+ and FFmpeg. Each rectangle uses left, top, width and height as percentages of the displayed image.

```sh
python scripts/contrast.py plan.mp4 --frames 12 15 18 --subject 42 28 10 17 --background 56 28 10 17
```

Omit `--frames` for a still. Pick patches that keep covering the same surfaces. The script downsamples to a fixed grid and reports grayscale codes from 0 to 255, signed median difference and the fraction near white. A negative difference means the subject patch is darker. Read those numbers as a comparison of SDR display renders. They cannot determine physical illumination, visual appeal or where the viewer looks.

## Let a small jump read

In a sunlit clearing, look for a stable patch of ground behind the shoes and a different value behind the airborne silhouette. Check the same frame in color and grayscale. If yellow feathers merge with yellow grass, try a cooler background plane or a gap in the reeds before adding another light.

Keep the sun direction across the cut. Compare both sides of a turning face and the shadow under the feet in the same render. Test a broad, low bounce for the eyes. Lower it until the dark pupil remains legible and the two facial planes still separate. Check the shoulder, the far cheek and the top plane for clipping.
