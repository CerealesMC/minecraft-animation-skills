---
name: minecraft-sound-sync
description: Place user-supplied sound effects at animation frames with sample accuracy. Use for Foley offsets, impact sync, a cue sheet or a silent edit that needs timing clicks.
---

# Sound sync

Start with the first visible point of contact. Use the sound skill or an audio editor to find the attack inside each recording. The strongest peak can arrive after the first audible transient. Decide which moment supports the action.

Run from this skill directory with Python 3.10+.

```sh
python scripts/sync.py assets/cues.csv --fps 30 --frames 540 --out calibration --clicks
python scripts/sync.py my-shot/cues.csv --fps 24000/1001 --frames 144 --out my-shot/review
```

Copy the CSV to a working folder. Give each row a unique name, a one-based contact frame, a relative WAV name, an anchor in milliseconds inside that sound, gain in dB, pan from −1 to +1 and an optional timing bias in milliseconds. Positive bias delays the anchor. Use only sounds you can use. The example names are placeholders. Calibration works without recordings and replaces each cue with a short click.

- Put mono or stereo **48 kHz, 16-bit PCM WAV** files below the CSV folder. The tool rejects compressed or mismatched inputs. Keep every action as its own take. Cut and fade long tails before export.
- Read `timing.json`. It records placement, source offsets, trims and the common gain applied to avoid sample clipping. First sample = round((frame − 1) × 48000 / fps). Rates can be fractions.
- Check `review.wav` against the action once dry and again with ambience. Use `--stems` to isolate cues. If a sound masks the beat, adjust that cue and use a fresh output folder. Leave loudness mastering to the final mix.
- Report any intentional delay separately from the measured frame. Never ship a calibration track as a finished soundtrack.

## Match a moving group

Rebuild footfall times after retiming the body. A step begins at the first load on the floor. Track heel and toe through the rock as one contact. The frame of a new landing and the first sample in a recording can differ. Align the intended attack inside the clip with the landmark. In a 60 fps edit at 48 kHz, frame 21 begins at sample 16000, counting from zero.

Listen once with the music muted. Thin out background steps that mask the leader. For a reaction to an unseen group, place a distinctive call before the eyes shift, then check the answering motion in picture. Preserve intentional silence during flight.
