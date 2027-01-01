---
name: minecraft-acting
description: Block a character reaction with eye, head, shoulder, eyebrow and blink timing for a Minecraft rig. Use for stiff expressions, a delayed glance or a readable reaction before a cut.
---

# Acting

Read the intention in one sentence. What did the character notice, where is it, and when should the audience know? Check the eyes at final viewing size before adding detail. A two-pixel pupil cannot describe a subtle arc.

Use Python 3.10+ from this skill folder. Set `--cue` to the first frame that can motivate the response. The result is an editable starting point. Positive yaw means screen right in the timing chart. Convert sign and range to the actual rig and camera.

```sh
python scripts/acting.py --cue 35 --turn 34 --fps 30 --mode notice --out notice.json
python scripts/acting.py --cue 35 --turn -24 --fps 30 --mode recoil --out recoil.json
blender -b --disable-autoexec actor.blend --python-exit-code 1 -P scripts/acting.py -- --cue 35 --turn 34 --mode notice --copy guide.blend
```

The last command creates a separate Blender file with a non-rendering empty called **Acting guide**. Inspect its custom properties in the Graph Editor. The script does not assume bone names or change existing animation. Check the resulting file before rendering. A copy linked to assets still needs the original media.

1. For a glance, lead with the pupils, then the skull and shoulders. For a recoil, protect the eyes first. For a decision, hold the gaze and let the shoulders commit. Review the quiet pose before the cue.
2. Block just those poses on the rig. `head_world_deg` includes the shoulder turn. Subtract the shoulder angle once if the head inherits the torso. The eye channel is a local offset and close is 0 for open, 1 for shut. Adapt to the rig. Avoid pushing the pupils past the lids.
3. Watch muted. A blink that covers the only readable reaction costs the beat. Move or remove it, then check the cut and the next pose.
4. Deliver the chosen frames and a plain-language reason for changing their spacing. Treat these timings as an exercise, never as a fixed acting rule.

## Keep the eyes on one target

In a three-quarter view, pick the on-screen location of the thing the character sees. Inspect one eye at a time against the head turn. If both pupils point inward and the target is distant, try the same lateral offset in both eyes. Check the atlas under the final lens. Remove any duplicate eyes painted into the skin.

Test a small nod with the same pupil size throughout. Add one blink on the nod, reopen on the same target, then let a new sound pull the gaze offscreen. Hold back the shoulder turn until the second target is clear. Compare neutral and smiling mouths at thumbnail size. A single missed glance can change who appears to be speaking.

In the `soft-glance` study, the eyes reopen toward the little bird and move farther left before the mouth opens. Try hiding the mouth. Can a viewer still point to the new source of attention?

## Practice a change of target

When `minecraft-motion-templates` is installed, build its `glance` exercise on a fresh file. The simplified training head uses a visible amber cue at 545. Compare 535, 550 and 563 with the `soft-glance` study in `minecraft-shot-atlas`, if available. The exercise runs at 60 fps. Move the head keys while leaving the cue fixed. If the blink masks the first glance, move the blink earlier and watch the old target once before turning. Review both eyes and the mouth on a small screen.
