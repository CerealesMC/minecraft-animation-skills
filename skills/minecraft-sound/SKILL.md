---
name: minecraft-sound
description: Design or check foley, ambience, perspective and sync in a Minecraft trailer or loop. Useful for a late hit, hidden footsteps, flat ambience or an audible seam.
---

# Sound design

List the beats that should be clear with eyes closed. Identify the cause, material, point of audition and frame of contact. Work with original sounds or audio the project has permission to use. Silent footage gives no evidence about its mix.

- Start with isolated gestures. Pick one layer for the transient, such as steel on timber. Separate approach, short impact and the vibration of the support. Leave room for the next beat.
- Let weight, pace and surface change repeated steps. A crowd often reads through a few close sounds and a broader response farther away. Match perspective to the camera.
- Across a cut, test an early entrance for the next ambience or a tail that carries over. Across a loop, wrap the tail in a working copy and listen through three passes.
- Keep useful stems separate. Review gestures alone, in context with ambience and speech, then at low volume and in mono. Check that a master and its component stems are not playing twice.

## Locate a possible attack

Run from this skill directory with Python 3.10+, FFmpeg and FFprobe. Frame 1 starts the edit.

```sh
python scripts/onset.py plan.mp4 --frame 76 --window 110
python scripts/onset.py impacts.wav --fps 30 --frame 76
```

The script looks for an energy rise near the selected frame. Positive offsets indicate a later candidate. The window is in milliseconds on each side of the target. Video input uses presentation timestamps and the first audio stream. For an audio stem aligned to the start of the edit, supply the edit rate.

A breath, reverb or a second impact can win the measurement. Confirm with the waveform and by ear before moving a clip. Preserve intentional leads and delays. Keep corrections local to the relevant sound.
