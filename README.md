# ![Minecraft Animation Skills](media/wordmark.svg)

<p align="center">
  <strong>Seven production skills and an optional shot notebook for Codex.</strong><br>
  Plan a cut, fix a slipping grip, follow a character through a turn, and check the final export.
</p>

<p align="center">
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="#test-a-contact">Test a contact</a> &nbsp;·&nbsp;
  <a href="#choose-a-skill">Choose a skill</a> &nbsp;·&nbsp;
  <a href="#tools-and-credits">Tools &amp; credits</a>
</p>

## Install

Each skill pairs a short production guide with a local tool. Start with one skill, or install the set. You can try the storyboard without Blender.

### One skill from Codex

Paste this into Codex to install the character animation skill. You need read access to this repository.

```text
$skill-installer Install the skill from this directory.
https://github.com/CerealesMC/minecraft-animation-skills/tree/main/skills/minecraft-animation
```

### The full set

[Download the ZIP](https://github.com/CerealesMC/minecraft-animation-skills/archive/refs/heads/main.zip), extract it, then open a terminal in the folder containing `install.py`. Run the following command with Python 3.10 or newer.

```sh
python install.py --all
```

Use `python3` if that is your Python 3 command. The installer copies the skill folders to `~/.agents/skills`. It skips existing folders and leaves your projects alone. In Codex, type `$minecraft-` to pick a skill. If the new skills are missing, restart Codex. [Codex skill locations and activation](https://learn.chatgpt.com/docs/build-skills)

<details>
<summary><strong>Choose individual skills, install for a project, or copy by hand</strong></summary>

Run one of these alternatives from the extracted folder.

```sh
python install.py --list
python install.py --production --dry-run
python install.py --production
python install.py animation camera lighting
python install.py --project "/path/to/your-project" animation camera
```

- `--production` installs the seven production skills. `--all` adds the optional notebook.
- `--dry-run` previews the destination without writing anything.
- `--project` puts the selected folders in that project's `.agents/skills`. The project directory must exist.
- To install manually, copy the folders you want from [skills](skills) into `~/.agents/skills` or the project's `.agents/skills`. Keep each `SKILL.md`, `agents` and `scripts` together.

Choose one installation location per skill to avoid duplicate entries. To remove a skill, remove only its own folder from the chosen location. Preserve any edits before replacing it.

</details>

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

## Choose a skill

Click any name for its workflow, command examples and measurement limits.

| Skill | When to use it |
| --- | --- |
| [`$minecraft-storyboard`](skills/minecraft-storyboard/SKILL.md) | Turn a premise into shots, check the timing and export After Effects markers. |
| [`$minecraft-assets`](skills/minecraft-assets/SKILL.md) | Stage a readable set and inspect texture paths, filters and UVs. |
| [`$minecraft-animation`](skills/minecraft-animation/SKILL.md) | Check a wrist, prop or planted foot between keyframes. Direct eyes and crowd reactions. |
| [`$minecraft-camera`](skills/minecraft-camera/SKILL.md) | Compare a moving camera with a locked view and find where a subject leaves frame. |
| [`$minecraft-lighting`](skills/minecraft-lighting/SKILL.md) | Separate a silhouette from its background and compare two patches across frames. |
| [`$minecraft-vfx`](skills/minecraft-vfx/SKILL.md) | Tie particles and light to contact, then review cuts and loop timing. |
| [`$minecraft-sound`](skills/minecraft-sound/SKILL.md) | Find a likely impact in a mix or isolated stem and check its timing by ear. |
| [`$minecraft-shot-notes`](skills/minecraft-shot-notes/SKILL.md) | Keep feedback by project and revisit earlier decisions. The notebook starts empty. |

### Work on your own scene

Give Codex the file, the action and the frame range. Here’s a prompt for a project containing a file named `workshop.blend`.

```text
$minecraft-animation In workshop.blend, the lever slips during frames 18–27.
Find the rig and wrist, then check the grip between frames. Correct it in a
copy and show me the pose before contact, at contact and on the way back.
```

The Blender checks read the scene without saving it. They measure points, angles and sampled intersections. Review the rendered pose to judge weight, expression and occlusion.

## Tools and credits

The guides work independently. The timing and notebook scripts use Python 3.10+ with the standard library. Scene checks run inside [Blender](https://www.blender.org/download/) 5.x. The media checks use FFmpeg and FFprobe. After Effects is optional for opening the generated JSX markers.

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
