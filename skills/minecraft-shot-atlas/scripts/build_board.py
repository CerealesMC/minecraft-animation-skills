"""Build a three-frame contact sheet from a local clip for a separate personal atlas."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from find import ID, HERE, index_file


def sheet(clip, frames, temp):
    # Frame numbers count decoded video frames. Preserve presentation times for VFR.
    expr = "+".join("eq(n\\," + str(n - 1) + ")" for n in sorted(frames))
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-protocol_whitelist", "file,pipe",
           "-i", str(clip), "-map", "0:v:0", "-an", "-sn", "-dn",
           "-vf", f"select={expr},showinfo,scale=544:-2:flags=lanczos,setsar=1",
           "-frames:v", "3", "-fps_mode", "passthrough", str(temp / "frame-%d.png")]
    result = subprocess.run(cmd, capture_output=True, check=True, timeout=240)
    sec = re.findall(r"showinfo[^\n]*?\bpts_time:\s*([-0-9eE+.]+)", result.stderr.decode("utf8", "replace"))
    if len(sec) != 3:
        raise ValueError("Only %d of the selected frames were decoded." % len(sec))
    stamps = {n: float(t) for n, t in zip(sorted(frames), sec)}
    if min(stamps.values()) < 0:
        raise ValueError("Negative video timestamps. Normalize the clip first.")
    args = ["ffmpeg", "-nostdin", "-loglevel", "error"]
    for frame in frames:
        i = 1 + sorted(frames).index(frame)
        args.extend(["-i", str(temp / f"frame-{i}.png")])
    dest = temp / "board.jpg"
    subprocess.run(args + ["-filter_complex", "hstack=inputs=3", "-frames:v", "1", "-q:v", "2",
                           "-update", "1", str(dest)], check=True, capture_output=True, timeout=60)
    height = int.from_bytes((temp / "frame-1.png").read_bytes()[20:24], "big")
    return dest.read_bytes(), [stamps[n] for n in frames], height


def build(args):
    if not ID.fullmatch(args.id):
        raise ValueError("Use 2 to 47 lowercase letters, digits and hyphens, starting with a letter.")
    if min(args.frames) < 1 or len(set(args.frames)) != 3:
        raise ValueError("Choose three distinct positive frame numbers.")
    if not args.clip.is_file() or not args.title.strip():
        raise ValueError("Provide a local clip and title.")
    out = args.out.expanduser().resolve()
    if out.is_relative_to(HERE.parent if HERE.name == "scripts" else HERE):
        raise ValueError("Keep the new study outside the installed atlas.")
    file = out / "atlas.json"
    boards = out / "boards"
    if args.append:
        if file.is_symlink() or boards.is_symlink():
            raise ValueError("Unsafe output path.")
        doc, refs = index_file(file, check_all=True)
        if doc["edition"] != "custom" or args.id in refs or any(q["id"] == args.id for q in doc["shots"]):
            raise ValueError("Append requires a separate custom atlas and a fresh ID.")
        initial = file.read_bytes()
    elif out.exists():
        raise ValueError("Choose a new folder or use --append with a custom atlas.")
    else:
        doc = dict(schema=1, language="en", edition="custom", sources=[], shots=[])
        initial = None
    with tempfile.TemporaryDirectory() as name:
        image, times, h = sheet(args.clip.resolve(), args.frames, Path(name))
    rel = "boards/" + args.id + ".jpg"
    doc["sources"].append(dict(id=args.id, title=args.title, author="Local study", kind="study", rate=None))
    doc["shots"].append({
        "id": args.id, "source": args.id, "title": args.title, "topic": args.topic,
        "frames": args.frames, "seconds": times, "cell": [544, h], "board": rel,
        "sha256": hashlib.sha256(image).hexdigest(), "tags": args.tags.split(),
        "labels": args.labels, "ask": args.ask, "look": args.look, "try": args.trial,
        "check": args.check, "skill": "minecraft-shot-notes"
    })
    if not args.append:
        out.mkdir(parents=True, exist_ok=False)
    boards.mkdir(exist_ok=True)
    board = out / rel
    with board.open("xb") as f:
        f.write(image)
    try:
        with tempfile.TemporaryDirectory(dir=out) as name:
            stage = Path(name) / "atlas.json"
            stage.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
            if initial is not None and file.read_bytes() != initial or initial is None and file.exists():
                raise ValueError("The index changed. Retry the add.")
            os.replace(stage, file)
    except Exception:
        board.unlink()
        raise
    print(file)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("clip", type=Path)
    cli.add_argument("--frames", type=int, nargs=3, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--id", required=True)
    cli.add_argument("--title", required=True)
    cli.add_argument("--topic", default="review")
    cli.add_argument("--tags", default="")
    cli.add_argument("--labels", nargs=3, default=["Before", "Beat", "After"])
    cli.add_argument("--ask", default="What needs to change?")
    cli.add_argument("--look", default="Pending visual review.")
    cli.add_argument("--trial", default="Choose one variable to test.")
    cli.add_argument("--check", default="Review the three frames in motion.")
    cli.add_argument("--append", action="store_true")
    try:
        build(cli.parse_args())
    except subprocess.CalledProcessError as error:
        cli.error("FFmpeg could not decode the selection. " + error.stderr.decode("utf8", "replace")[-300:])
    except (OSError, KeyError, ValueError, TypeError, subprocess.TimeoutExpired) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()