---
name: minecraft-storyboard
description: Plan an original Minecraft short, trailer or loop. Use for story structure, visual reveals, shot timing and After Effects markers.
---

# Storyboard

For an idea, give the premise and payoff. For a timed sequence, use the requested duration, frame rate and delivery format. Keep the story small enough for the viewer to see the decision that changes the outcome.

1. Establish a goal, a physical obstacle and the action that resolves it. If a bridge will collapse, show who needs to cross before revealing the broken rope.
2. Give each shot an opening pose, a closing pose and a reason to cut. Track screen direction, gaze, occupied hand and prop position across the cut. Try removing any shot that repeats information.
3. For a loop, choose a motion that restores the starting situation. Match velocity, contact, illumination and sound across the seam. For a trailer, let an early visual promise pay off in a later choice. Use narration where a voice adds information.
4. Review the reveal at thumbnail size and play through both sides of each cut. Identify what a viewer can infer with the audio muted.

## Check the timeline

Run this example from the skill directory with Python 3.10+. Replace the frame numbers with the actual edit.

```sh
python scripts/timing.py --fps 30 --seconds 6 --shot "1|Approach" --shot "56|Rope tightens" --shot "119|Landing" --marker "76|Snap" --ae markers.jsx
```

Frame 1 starts at zero. Each shot number is its first frame. End frames are inclusive. Adjust for a different scene start when moving into Blender. Use `--frames 180` instead of seconds for an exact count, `--fps 24000/1001` for a fractional rate, and `--json` for the timing data.

The optional JSX file creates a new marker composition when the user runs it in an open After Effects project. Set `--size 1920x1080` to match delivery. The script leaves an existing JSX file untouched. Check the comp rate and first marker before handing off.
