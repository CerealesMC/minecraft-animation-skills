# ![Minecraft Animation Skills](media/wordmark.svg)

<p align="center">
  <strong>Fifteen skills for animating and reviewing a Minecraft shot in Blender and After Effects.</strong><br>
  Find a gesture, inspect the key frames and try the timing on your own scene.
</p>

<p align="center">
  <a href="https://github.com/CerealesMC/minecraft-animation-skills/archive/refs/heads/main.zip"><strong>Download the kit</strong></a> &nbsp;·&nbsp;
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="#first-shot">First shot</a> &nbsp;·&nbsp;
  <a href="examples/README.md">28 boards</a> &nbsp;·&nbsp;
  <a href="#check-a-wrist">Pose Check</a> &nbsp;·&nbsp;
  <a href="#motion-studies">Motion studies</a> &nbsp;·&nbsp;
  <a href="#after-effects">After Effects</a> &nbsp;·&nbsp;
  <a href="#skills">Skills</a> &nbsp;·&nbsp;
  <a href="#credits">Credits</a>
</p>

![Four frames from La fugueuse, Le raccourci, FairyNetwork and Vanadia. A hammer lands, a wing skims the water, a face turns and a blade deflects an arrow.](media/workshop.jpg)

**Try it in a minute.** Open [a three-frame parry](#first-shot), then [browse all 28 boards](examples/README.md). Want to change the timing? Open a [Blender practice file](#motion-studies). To plan a shot from your own references, visit [Minecraft Animation Brain](https://github.com/CerealesMC/minecraft-animation-brain).

A skill is a short `SKILL.md` guide that tells an assistant how to approach one job. Some guides include a script that measures a scene, renders a comparison or creates a starting file. You can run the scripts yourself. Frame **1** is the first displayed image. Its start time is **0**.

## Install

[Download the full kit](https://github.com/CerealesMC/minecraft-animation-skills/archive/refs/heads/main.zip) and extract the folder. It contains 15 skills, six motion studies and the After Effects scripts. Four studies ship with a practice file. The [walking](examples/motion-studies/README.md#stride) and [expression](examples/motion-studies/README.md#glance) studies each build a new Blender file on your computer. You can browse all [28 boards](examples/README.md) on GitHub.

Extract the folder and open a terminal beside `install.py`. Use Python 3.10 or later. If your system calls it `python3`, use that command instead.

```sh
python install.py --all --target both --dry-run
python install.py --all --target both
```

| Client | Install for one client | Try a prompt |
| --- | --- | --- |
| [Codex CLI or IDE](https://learn.chatgpt.com/docs/build-skills) | `python install.py --all --target codex` | `$minecraft-shot-atlas arrow against a blade` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `python install.py --all --target claude` | `/minecraft-shot-atlas arrow against a blade` |

For a client that accepts individual skill uploads, run `python install.py --all --zip-dir uploads`. Choose one `minecraft-*.zip` in `uploads`. Blender and After Effects scripts run on a computer with those applications installed.

The default locations are `~/.agents/skills` and `~/.claude/skills`. The installer skips existing folders. To update one skill, back up your edits, move the previous copy out of the search path and run the installer again. If a new skill is missing, start a fresh session.

<details>
<summary><strong>Install in one project, choose a smaller set or export individual ZIPs</strong></summary>

```sh
python install.py --list
python install.py --project "/path/to/your-project" --workshop --target both
python install.py --production --target codex
python install.py animation camera lighting --target claude
python install.py --all --zip-dir uploads
```

- `--production` installs seven filmmaking guides. `--workshop` installs seven tools for working from examples. `--all` includes both sets and the notebook.
- `--project` uses an existing project directory. `--dry-run` previews changes. Codex is the default local client.
- `--zip-dir` builds one portable skill per ZIP. Each archive has one named folder with its guide and helpers. Only Codex installs include picker metadata.
- To install manually, copy a folder from [skills](skills) to the client's skills directory. Keep the assets and scripts beside the guide. Running local scene operations requires access to Blender or After Effects.

</details>

## First shot

Try this in Codex. In Claude Code, begin with `/minecraft-shot-atlas`.

```text
$minecraft-shot-atlas Find the moment the arrow hits the blade.
Look at the three frames and describe what changes around contact.
Use the parry study to try a slower recovery. Keep contact on 265.
Report what you checked and which frame still needs a human look.
```

After the lookup, switch to `$minecraft-motion-templates` or `/minecraft-motion-templates` to edit the parry. The command in [Motion studies](#motion-studies) builds it without an assistant.

The [Vanadia board](skills/minecraft-shot-atlas/assets/boards/blade-contact.jpg) shows a small gap at **264**, contact at **265** and a fan of sparks at **268**. Try the same check with the light layer off. A flash can hide a gap.

![Vanadia on frames 264, 265 and 268](skills/minecraft-shot-atlas/assets/boards/blade-contact.jpg)

## Shot atlas

[Browse the gallery on GitHub](examples/README.md) to view *Vanadia*, *La fugueuse*, *Le raccourci* and *FairyNetwork* alongside shot-specific checks.

Open [the reader](skills/minecraft-shot-atlas/assets/index.html) **locally** after extracting the repository. GitHub shows the HTML source. Keep the adjacent `boards` folder. The reader works offline.

- Search the **28 studies** by problem or gesture in English or French. Step through three images with the arrow keys. **Compare** pins a second study.
- Each card separates what you see, what you could change and how to check it. **Copy prompt** prepares a short instruction for your assistant.
- **Use poses** shows the key tracks on linked studies. Pick a starting frame and stretch the timing. Run the displayed command from the motion templates skill directory or export a single study as JSON.
- The command-line search returns at most two matches by default. It retrieves examples from a local index. Reading a card does not train the model.

```sh
python skills/minecraft-shot-atlas/scripts/find.py "flèche contre épée" --limit 1
python skills/minecraft-shot-atlas/scripts/find.py --id wing-skim --details
python skills/minecraft-shot-atlas/scripts/find.py --check
```

### Build your own collection

Pick three frames from a video you can use. The first command creates a JPEG board and a JSON index in a separate folder. The last one creates an offline HTML snapshot beside the index.

```sh
python skills/minecraft-shot-atlas/scripts/build_board.py scene.mp4 --out ../my-atlas --id jump --title "Jump from the wall" --frames 13 20 26 --labels Push Air Land --tags "jump landing" --topic posing
python skills/minecraft-shot-atlas/scripts/find.py --index ../my-atlas/atlas.json --id jump
python skills/minecraft-shot-atlas/scripts/reader.py ../my-atlas/atlas.json
```

Edit the observation, trial and check in your JSON, then rerun the reader command. Add `--lang fr` for French controls. Use `--append` and a new ID with the board builder for the next shot. Keep personal boards and notes outside the folders you share.

## Check a wrist

In *Vanadia*, the sword stayed in the hand while the wrist folded back. A grip check alone missed it. Across 85 samples of frames 152–173, peak wrist bend reached **93.9°**. Moving the lift to the shoulder and elbow brought the peak to **29.8°**. Those values describe one shot.

**Codex** &nbsp; `$minecraft-pose-check` &nbsp; · &nbsp; **Claude Code** &nbsp; `/minecraft-pose-check`

> Check the guard’s left wrist through the lift. Find the worst frame and show the frames around it with and without joint guides. Keep the first blade contact fixed.

For a local Blender scene, replace the example rig name and frame numbers. Run from the kit root.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/minecraft-pose-check/scripts/pose_check.py -- lift.blend --rig Guard --side left --start 152 --end 173 --subdivisions 4 --out lift.json
python skills/minecraft-pose-check/scripts/review.py lift.json --movie lift.mp4 --first 152 --frames 152,163,167,173 --output wrist.html
```

Here the clip starts at Blender frame 152. Use `--first 1` for a film starting at frame 1. Omit `--movie` for a joint diagram. Add `--other revised.json --other-movie revised.mp4` to compare matching passes. The [guide](skills/minecraft-pose-check/SKILL.md) covers custom bone names, Ice Cube and prop markers. Keep review boards private when they include frames from your film.

## Motion studies

Open [the player](examples/motion-studies/index.html) from the extracted folder to scrub each shot, see the keys and change playback speed offline. See the [exercise notes](examples/motion-studies/README.md) for the Blender 5.2 instructions.

| Hammer | Wing | Butterfly | Blade |
| --- | --- | --- | --- |
| [![Hammer on an anvil](examples/motion-studies/previews/strike-cover.jpg)](examples/motion-studies/strike.blend) | [![Bank over water](examples/motion-studies/previews/bank-cover.jpg)](examples/motion-studies/bank.blend) | [![A delayed response](examples/motion-studies/previews/relay-cover.jpg)](examples/motion-studies/relay.blend) | [![Parry at frame 265](examples/motion-studies/previews/parry-cover.jpg)](examples/motion-studies/parry.blend) |
| [strike.blend](examples/motion-studies/strike.blend) | [bank.blend](examples/motion-studies/bank.blend) | [relay.blend](examples/motion-studies/relay.blend) | [parry.blend](examples/motion-studies/parry.blend) |

Six Blender exercises combine sampled motion from original shots with new practice geometry. These commands run from the repository root. Blender must be on PATH or invoked by its full executable path.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P skills/minecraft-motion-templates/scripts/build.py -- parry --out parry.blend
blender -b --factory-startup --disable-autoexec parry.blend --python-exit-code 1 -P skills/minecraft-continuity/scripts/continuity.py -- --range 249 279 --pair Blade Bolt --first 265
```

The first command creates a new file. The second checks when the two evaluated meshes first intersect. In Blender, select **Blade** and open the Dope Sheet. Change its recovery. Check the contact again from the side after replacing the model.

| Study | Source frames¹ | One change to try |
| --- | --- | --- |
| [`strike` · La fugueuse](skills/minecraft-shot-atlas/assets/boards/anvil.jpg) | 8–43 | Hold the hammer near 14. Land at 23. Watch the block compress at 25. |
| [`bank` · Le raccourci](skills/minecraft-shot-atlas/assets/boards/wing-skim.jpg) | 167–194 | Lift the low wing at 182. Check whether the wake starts too early. |
| [`relay` · FairyNetwork](skills/minecraft-shot-atlas/assets/boards/crystal-landing.jpg) | 158–205 | Keep the butterfly landing at 178. Delay the crystal's response. |
| [`parry` · Vanadia](skills/minecraft-shot-atlas/assets/boards/blade-contact.jpg) | 249–279 | Add `--start 1 --stretch 2` with a new output name. Verify contact at 33. |
| [`stride` · À la file](skills/minecraft-shot-atlas/assets/boards/sole-roll.jpg) | 21–68 | Build the walk. Watch where the supporting foot changes edges near 32. |
| [`glance` · À la file](skills/minecraft-shot-atlas/assets/boards/soft-glance.jpg) | 511–575 | Play the nod, the glance and the head turn separately. Hold the mouth still for one pass. |

¹ *À la file* runs at 60 fps. The other four studies run at 30 fps.

### Check a planted foot

[![Mint and amber teaching boots on a marked floor](examples/motion-studies/previews/stride-cover.jpg)](examples/motion-studies/README.md#stride)

Run the [two commands in Stride](examples/motion-studies/README.md#stride) to build the scene and sample the sole between frames. Try removing the flat pose. Watch the toe lift or sink in side view, then compare the two reports. The **[animation skill](skills/minecraft-animation/SKILL.md)** explains the tolerance and the limits of this test.

## See the eye move

![A smile, a change of gaze and a late turn in À la file](skills/minecraft-shot-atlas/assets/boards/soft-glance.jpg)

[Build the expression exercise](examples/motion-studies/README.md#glance) or open the **Glance** tab in the offline player. A small amber signal marks the cue on a simple mechanical head. Both pupils travel on one control.

In *À la file*, look at the pupils at **535** and **550**. By **563** the head has followed. Try holding the mouth still while the eyes move. Show the shot without sound and ask which way the character will turn. Then switch to the [group response](skills/minecraft-shot-atlas/assets/boards/passing-the-step.jpg) and follow the last bird.

```sh
python skills/minecraft-shot-atlas/scripts/find.py "caneton imitation" --limit 1
python skills/minecraft-shot-atlas/scripts/find.py --id soft-glance --details
```

## After Effects

[Download Impact Timing](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.4.0/Impact-Timing.jsx) · [Impact Lights](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.4.0/Impact-Lights.jsx) · [Logo Landing](https://github.com/CerealesMC/minecraft-animation-skills/releases/download/v1.4.0/Logo-Landing.jsx)

Run a JSX file with **File → Scripts → Run Script File**. Select an animated layer and press **U** to inspect its keys.

| Script | What you can change |
| --- | --- |
| [Impact Timing](skills/minecraft-motion-templates/assets/Impact-Timing.jsx) | The 31-frame parry. Align the contact marker with your shot. The light peaks one frame later. Turn off **DIAGRAM** for transparency. |
| [Impact Lights](skills/minecraft-vfx/assets/Impact-Lights.jsx) | The hammer flash, rebound, glow and edge light from *La fugueuse*. [Preview the keys](media/keyframes.webp). |
| [Logo Landing](skills/minecraft-vfx/assets/Logo-Landing.jsx) | A rise, tilt and settle. Try **Demo** before applying the keys to a clean 2D layer. [Preview the motion](media/logo-landing.webp). |

## Skills

Click a name to read its instructions. Use the folder name after `$` in Codex or `/` in Claude Code. For example, use `$minecraft-camera Track the arrow from frame 206 to 220 and compare with a locked camera.`

| Production | Use it when… |
| --- | --- |
| [Storyboard](skills/minecraft-storyboard/SKILL.md) | A brief needs a shot list, durations or After Effects markers. |
| [Assets](skills/minecraft-assets/SKILL.md) | A route feels empty, the scale is wrong or a texture is missing. |
| [Animation](skills/minecraft-animation/SKILL.md) | A foot slides or a hand loses its prop between keys. |
| [Camera](skills/minecraft-camera/SKILL.md) | A fast move loses a wing tip or the viewer cannot follow the cut. |
| [Lighting](skills/minecraft-lighting/SKILL.md) | A face disappears into a bright background. |
| [VFX](skills/minecraft-vfx/SKILL.md) | An effect starts too soon or a loop has a visible seam. |
| [Sound](skills/minecraft-sound/SKILL.md) | A recorded transient feels early or late against the image. |

| Workshop | What it produces |
| --- | --- |
| [Shot atlas](skills/minecraft-shot-atlas/SKILL.md) | Relevant studies with their frame numbers and an exercise. |
| [Motion templates](skills/minecraft-motion-templates/SKILL.md) | Practice scenes built from sampled transforms and an editable impact diagram. |
| [Pose Check](skills/minecraft-pose-check/SKILL.md) | Wrist and elbow bends, grip drift, camera warnings and an offline before/after board. |
| [Acting](skills/minecraft-acting/SKILL.md) | A timing chart or a separate Blender guide for eyes, head, shoulders, brows and blink. Adapt the curves to your rig. |
| [Continuity](skills/minecraft-continuity/SKILL.md) | Intersecting frames for named meshes or a prop report across a cut. |
| [Lighting passes](skills/minecraft-lighting-passes/SKILL.md) | Cumulative lighting comparisons for one camera and pose. |
| [Sound sync](skills/minecraft-sound-sync/SKILL.md) | A calibration track or a WAV review mix and placement report for supplied cues. |

[Shot notes](skills/minecraft-shot-notes/SKILL.md) is the optional notebook. Save a correction by project and find it on the next pass. The notebook starts empty.

## Find your own style

The companion project, [Minecraft Animation Brain](https://github.com/CerealesMC/minecraft-animation-brain), includes a separate `minecraft-reference-scout` skill. Pick a framing choice and a timing choice from different boards. Combine them in one small exercise, then save the result to your own notebook. The fifteen skills here work independently.

## Credits

*À la file* uses [Rio’s Simplified MC Rig](https://riostarlin.gumroad.com/l/twbjuh) by Rio Starlin ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). We adapted the Maya model and eye sprites for Blender and rebuilt the controls. The `stride` and `glance` exercises use their own models and run without the rig.

*La fugueuse* used [Ice Cube by DarthLilo and contributors](https://github.com/DarthLilo/ice_cube) for body, hand and face controls, [MCprep by Patrick W. Crawford and contributors](https://theduckcow.com/dev/blender/mcprep/) for materials, and Minecraft Java Edition textures. The smith's skin, hammer and glowing cube were made for the shot. The pipeline includes [Blender](https://www.blender.org/) and [After Effects](https://www.adobe.com/products/aftereffects.html).

Separate look tests used [Sparkle by MrRobot and TylerBits](https://discord.gg/t7VuggrTJ8) for sky and light and [Bare Bones by RobotPants](https://modrinth.com/resourcepack/bare-bones) for simpler surfaces. The practice scenes work without these add-ons.

The boards use selected stills from *La fugueuse*, *Le raccourci*, *FairyNetwork*, *Vanadia* and *À la file*. Production scenes, full videos, maps, third-party rigs, audio, external study boards and saved review notes stay out of the pack.

<details>
<summary><strong>Run the checks</strong></summary>

```sh
python -m unittest discover -s tests -v
```

Tests create temporary files. Put Blender 5.x on PATH or set `BLENDER_BIN` to its executable. Install FFmpeg and FFprobe for media checks and Node.js for JSX syntax checks. Missing integrations are skipped. The test clip is generated locally. Inspect rendered poses and listen to the actual mix before delivery.

</details>

---

If these skills helped you finish a shot, give the project a star ⭐
