# ![Minecraft Animation Skills](media/wordmark.svg)

<p align="center">
  <strong>Seven production skills and an optional shot notebook for Codex and Claude.</strong><br>
  Plan a cut, fix a slipping grip, follow a character through a turn, and check the final export.
</p>

<p align="center">
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="#test-a-contact">Test a contact</a> &nbsp;·&nbsp;
  <a href="#after-effects-keyframes">After Effects</a> &nbsp;·&nbsp;
  <a href="#choose-a-skill">Choose a skill</a> &nbsp;·&nbsp;
  <a href="#tools-and-credits">Tools &amp; credits</a>
</p>

## Install

Start with one skill or install the whole set. The storyboard works without Blender. Both After Effects scripts also run on their own.

| Where you work | Fastest start | How to call the skill |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `python install.py --all --target codex` | `$minecraft-animation` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python install.py --all --target claude` | `/minecraft-animation` |
| [Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) on the web or desktop | Upload an individual skill ZIP from the [release](https://github.com/CerealesMC/minecraft-animation-skills/releases/tag/v1.2.0) | Enable the skill and describe the shot. |
| After Effects | [Impact Lights](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/Impact-Lights.jsx) · [Logo Landing](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/Logo-Landing.jsx) | **File → Scripts → Run Script File** |

### Codex and Claude Code

[Download the repository](https://github.com/CerealesMC/minecraft-animation-skills/archive/refs/heads/main.zip), extract it and open a terminal next to `install.py`. Use Python 3.10 or later. Replace `python` with `python3` if needed. For both clients in one step, run

```sh
python install.py --all --target both
```

The installer copies guides, scripts and related assets into `~/.agents/skills` for Codex and `~/.claude/skills` for Claude Code. Only the Codex copy includes its picker metadata. Existing skill folders are skipped so your edits survive. Start a fresh session if a new command is missing.

<details>
<summary><strong>Choose specific skills, preview changes, or install in one project</strong></summary>

```sh
python install.py --list
python install.py --production --target both --dry-run
python install.py animation camera lighting --target claude
python install.py --project "/path/to/your-project" --target both animation vfx
```

- `--production` installs seven production skills. `--all` includes the optional notebook. Codex remains the default target.
- `--project` uses the existing project's `.agents/skills` and/or `.claude/skills` directories. `--dry-run` previews changes.
- For a manual install, copy a skill folder from [skills](skills) to the appropriate location. Keep its scripts and assets with `SKILL.md`. Use one location per skill and client. To update a skipped skill, save any edits and move its old folder out of the search path before installing again.

To install one skill through Codex with repository access, paste this prompt.

```text
$skill-installer Install the skill from this directory.
https://github.com/CerealesMC/minecraft-animation-skills/tree/main/skills/minecraft-animation
```

</details>

### Claude uploads

In Claude, open **Customize → Skills**, choose **Upload a skill**, then upload one ZIP from the table below. Enable the skill and try “Plan a six-second shot with a hammer strike at frame 23.” Availability depends on workspace settings. A web session can review a plan or prepare files. Running Blender and After Effects requires access to those apps.

To build the same individual archives locally, run `python install.py --all --zip-dir uploads`. Each ZIP has one folder containing its own `SKILL.md`. Use a fresh destination when rebuilding.

## Test a contact

*La fugueuse* is the short used to test these tools. The smith's hammer hits at **frame 23**. At **111**, the cube is just above her thumb. At **135**, it lands back on the anvil.

To test the same timing with your own material, place a six-second loop at 30 fps beside this README as `shot.mp4`. Pick a take with a contact at frame 23 or change the expected numbers below. Use `$minecraft-sound` in Codex.

```text
$minecraft-sound Check the strike at frame 23 in shot.mp4.
How far is the audio attack from the visible contact?
```

With FFmpeg and FFprobe on PATH you can check both timing and export directly.

```sh
python skills/minecraft-sound/scripts/onset.py shot.mp4 --frame 23
python skills/minecraft-vfx/scripts/check_export.py shot.mp4 --fps 30 --frames 180 --audio --loop
```

Frame 1 starts at zero. At 30 fps, frame 23 starts at 0.733 seconds. Listen before moving the sound.

## After Effects keyframes

### Logo Landing

[**Download Logo Landing.jsx**](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/Logo-Landing.jsx) · [Read the script](skills/minecraft-vfx/assets/Logo-Landing.jsx)

A short rise, a slight overshoot and a slow settle. The move uses 18 Scale keys and 13 Position keys from a trailer end card. The demo draws a lantern in After Effects. No external artwork is needed.

![A pixel lantern rises, tilts and settles into position on a dark blue field.](media/logo-landing.webp)

1. In After Effects, choose **File → Scripts → Run Script File** and select the JSX. Choose **Demo** to study the keys.
2. For your own shot, place one unlocked 2D image, text, shape or precomp layer where you want it to finish. Keep it unparented and its Position dimensions joined.
3. Select the layer, move the playhead to the entrance, run the script and choose **Apply**. Press **U** to edit the keys. One Undo restores the layer.

The full move takes 2.9 seconds at 30 fps. **Fit** shortens it for a tighter cut. **Fade in** hides the layer before the playhead. Switch it off to preserve the layer's opacity. **Tilt** controls the small rotation. The script checks for existing keys and expressions on every channel it would change and stops before overwriting anything.

### Impact Lights

[**Download Impact Lights.jsx**](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/Impact-Lights.jsx) · [Read the script](skills/minecraft-vfx/assets/Impact-Lights.jsx)

Open After Effects and choose **File → Scripts → Run Script File**. Pick **Demo** to build a six-second study. The cyan square shows the crystal’s actual screen path from *La fugueuse*. Select a layer and press **U** to inspect its keys. The demo uses native layers, masks and effects. It needs no footage or third-party plug-ins.

![A cyan square follows the crystal's trajectory, with the warm strike and blue rebound isolated on a dark background.](media/keyframes.webp)

| Preset | Playhead | What you can edit |
| --- | --- | --- |
| Brass | First hit | Amber burst with five opacity keys from the hammer strike. |
| Ice | First bounce | Blue flash followed by a smaller echo ten source frames later. |
| Crystal | Start | 181 Position and Scale samples including the return key, plus the glow envelope. |
| Indigo | Start | Feathered blue vignette with a six-second opacity curve. |
| Finish | Start | Adjustment layer with keyed Glow and Exposure. |

For your shot, place the playhead, optionally select an unparented 2D layer and run the script again. Choose a preset and set its strength. A selected anchor gives the light its starting point. It samples once. Press **P** to adjust Position or **T** for Opacity. Crystal follows the example path until you change those keys. One Undo removes the new group.

Timing follows the original 30 fps shot in seconds. At other rates some keys fall between frames. Leave room before and after the hit for the whole effect. The script was tested in After Effects 2022 with a 30 fps demo, a 24 fps portrait comp and a 60 fps boundary test.

## Choose a skill

Click any name for its workflow, command examples and measurement limits.

| Skill | When to use it | Claude ZIP |
| --- | --- | --- |
| [`minecraft-storyboard`](skills/minecraft-storyboard/SKILL.md) | Turn a premise into shots, check the timing and export After Effects markers. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-storyboard.zip) |
| [`minecraft-assets`](skills/minecraft-assets/SKILL.md) | Stage a readable set and inspect texture paths, filters and UVs. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-assets.zip) |
| [`minecraft-animation`](skills/minecraft-animation/SKILL.md) | Check a wrist, prop or planted foot between keyframes. Direct eyes and crowd reactions. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-animation.zip) |
| [`minecraft-camera`](skills/minecraft-camera/SKILL.md) | Compare a moving camera with a locked view and find where a subject leaves frame. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-camera.zip) |
| [`minecraft-lighting`](skills/minecraft-lighting/SKILL.md) | Separate a silhouette from its background and compare two patches across frames. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-lighting.zip) |
| [`minecraft-vfx`](skills/minecraft-vfx/SKILL.md) | Animate logo reveals, sparks and impact lights. Check cuts and loops. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-vfx.zip) |
| [`minecraft-sound`](skills/minecraft-sound/SKILL.md) | Find a likely impact in a mix or isolated stem and check its timing by ear. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-sound.zip) |
| [`minecraft-shot-notes`](skills/minecraft-shot-notes/SKILL.md) | Keep feedback by project and revisit earlier decisions. The notebook starts empty. | [Download](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.2.0/minecraft-shot-notes.zip) |

### Work on your own scene

Give the assistant the file, the action and the frame range. Here’s a prompt for a project containing a file named `workshop.blend`.

```text
$minecraft-animation In workshop.blend, the lever slips during frames 18–27.
Find the rig and wrist, then check the grip between frames. Correct it in a
copy and show me the pose before contact, at contact and on the way back.
```

The Blender checks read the scene without saving it. They measure points, angles and sampled intersections. Review the rendered pose to judge weight, expression and occlusion.

## Tools and credits

The guides work independently. The timing and notebook scripts use Python 3.10+ with the standard library. Scene checks run inside [Blender](https://www.blender.org/download/) 5.x. The media checks use FFmpeg and FFprobe. Use After Effects for the generated markers, editable lights and logo reveals.

**Used on *La fugueuse***

| Tool | Role in the shot |
| --- | --- |
| [Ice Cube 2.1.1](https://github.com/DarthLilo/ice_cube) by DarthLilo and contributors | The smith's body, fingers, wrist and facial controls. |
| [MCprep 3.6.3](https://theduckcow.com/dev/blender/mcprep/) by Patrick W. Crawford and contributors | Material setup for the workshop, including the anvil and lantern. |
| [Blender](https://www.blender.org/) and [After Effects](https://www.adobe.com/products/aftereffects.html) | Animation and Cycles rendering, followed by compositing and sound assembly. |

The smith's skin, hammer and glowing cube were made for this shot. The workshop uses Minecraft Java Edition 1.19.3 block textures and models.

**Also used in separate look tests**

- [Sparkle](https://discord.gg/t7VuggrTJ8) by MrRobot and TylerBits. The link opens the **releases** channel in OR Beyond. Version 1.4.0 was used for sky and lighting tests.
- [Bare Bones](https://modrinth.com/resourcepack/bare-bones) by RobotPants. This resource pack helped test simpler surfaces and color separation.

<details>
<summary><strong>Run the tests locally</strong></summary>

From the repository root, run the following command.

```sh
python -m unittest discover -s tests -v
```

The suite uses temporary files. Media tests run when FFmpeg and FFprobe are on your PATH. Blender tests use a small scene built from scratch. Put Blender 5.x on your PATH or set `BLENDER_BIN` to the executable. Tests for unavailable tools are skipped.

</details>

Full videos, source scenes, add-ons, texture packs and saved production notes stay outside the distribution. If you use Shot Notes, keep its SQLite file outside your repository.

---

If these skills helped you finish a shot, give the project a star ⭐
