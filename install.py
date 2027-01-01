"""Install skills for Codex or Claude Code, or build individual upload ZIPs."""

import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "skills"
PRODUCTION = ("storyboard", "assets", "animation", "camera", "lighting", "vfx", "sound")
WORKSHOP = ("shot-atlas", "motion-templates", "acting", "continuity", "lighting-passes", "sound-sync", "pose-check")
AVAILABLE = (*PRODUCTION, "shot-notes", *WORKSHOP)
SCRIPTS = {
    "storyboard": ("timing.py",),
    "assets": ("inventory.py",),
    "animation": ("contact.py", "sole.py"),
    "camera": ("framing.py",),
    "lighting": ("contrast.py",),
    "vfx": ("check_export.py",),
    "sound": ("onset.py",),
    "shot-notes": ("notes.py",),
    "acting": ("acting.py",),
    "pose-check": ("pose_check.py", "review.py"),
    "continuity": ("continuity.py",),
    "lighting-passes": ("passes.py",),
    "motion-templates": ("build.py",),
    "sound-sync": ("sync.py",),
    "shot-atlas": ("build_board.py", "find.py", "reader.py"),
}
ASSETS = {
    "minecraft-vfx": ("Impact-Lights.jsx", "Logo-Landing.jsx"),
    "minecraft-shot-atlas": ("atlas.json", "index.html"),
    "minecraft-motion-templates": ("poses.json", "Impact-Timing.jsx"),
    "minecraft-sound-sync": ("cues.csv",),
}


def source_files(skill, client="codex"):
    """Use a small allowlist. The Codex interface file is client-specific."""
    if skill.is_symlink() or skill.resolve().parent != SOURCE.resolve():
        raise ValueError(f"Expected a regular skill directory: {skill.name}")
    scripts = [skill / "scripts" / s for s in SCRIPTS[skill.name.removeprefix("minecraft-")]]
    files = [skill / "SKILL.md", *scripts]
    if client == "codex":
        files.append(skill / "agents/openai.yaml")
    for filename in ASSETS.get(skill.name, ()):
        files.append(skill / "assets" / filename)
    if skill.name == "minecraft-shot-atlas":
        import hashlib
        import json
        import re
        atlas = skill / "assets" / "atlas.json"
        if atlas.parent.is_symlink() or atlas.is_symlink() or not atlas.resolve().is_relative_to(skill.resolve()):
            raise ValueError("Expected a local atlas file.")
        data = json.loads(atlas.read_text(encoding="utf-8"))
        if data.get("edition") != "workshop" or not data.get("shots"):
            raise ValueError("The bundled atlas must be the workshop edition.")
        if any(s.get("kind") != "study" or "url" in s for s in data["sources"]):
            raise ValueError("Expected workshop studies only.")
        for row in data["shots"]:
            sheet = row["board"]
            if not re.fullmatch(r"boards/[a-z][a-z0-9-]{1,46}[.]jpg", sheet):
                raise ValueError("Unexpected board name.")
            photo = atlas.parent / sheet
            if photo.is_symlink() or photo.parent.is_symlink() or not photo.resolve().is_relative_to(skill.resolve()):
                raise ValueError("Expected a local study image.")
            if hashlib.sha256(photo.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Study image has changed: {sheet}")
            files.append(photo)
        if len(files) != len(set(files)):
            raise ValueError("Duplicate board in catalog.")
    if not scripts:
        raise ValueError(f"No helper found for {skill.name}")
    for file in files:
        if file.is_symlink() or file.parent.is_symlink() or not file.is_file():
            raise ValueError(f"Missing or linked skill file: {file}")
        if not file.resolve().is_relative_to(skill.resolve()):
            raise ValueError(f"Unexpected path: {file}")
    return files


def copy_skill(skill, files, parent):
    # Stage in the destination filesystem so a partial copy is never discoverable.
    target = parent / skill.name
    with tempfile.TemporaryDirectory(dir=parent, prefix=".install-") as tmp:
        stage = Path(tmp) / skill.name
        for src in files:
            dst = stage / src.relative_to(skill)
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(src, dst)
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"Destination appeared during installation: {target}")
        stage.rename(target)


def package(skill, files, target):
    """Write one reproducible archive with the skill folder at its root."""
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for file in files:
            entry = zipfile.ZipInfo(file.relative_to(SOURCE).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            data = file.read_bytes()
            if file.suffix != ".jpg":
                data = data.replace(b"\r\n", b"\n")
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("names", nargs="*", metavar="SKILL", help=", ".join(AVAILABLE))
    group = cli.add_mutually_exclusive_group()
    group.add_argument(
        "--production", action="store_true", help="Install the seven production skills."
    )
    group.add_argument(
        "--all", action="store_true", help="Install production, notebook and workshop skills."
    )
    group.add_argument("--workshop", action="store_true", help="Use just the seven workshop skills.")
    group.add_argument("--list", action="store_true", help="List skill names and exit.")
    cli.add_argument(
        "--target", choices=("codex", "claude", "both"),
        help="Local client to install for. The default is codex.",
    )
    scope = cli.add_mutually_exclusive_group()
    scope.add_argument(
        "--zip-dir", type=Path,
        help="Build one standalone ZIP per skill for upload to Claude.",
    )
    scope.add_argument(
        "--project",
        type=Path,
        help="Install in an existing project instead of the user home directory.",
    )
    scope.add_argument("--dest", type=Path, help="Set an explicit skills directory.")
    cli.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview destinations without writing files.",
    )
    args = cli.parse_args()
    if args.names and (args.all or args.production or args.workshop or args.list):
        cli.error("Use individual names or one group flag.")
    if args.list:
        print("\n".join("minecraft-" + s for s in AVAILABLE))
        return
    picks = AVAILABLE if args.all else PRODUCTION if args.production else WORKSHOP if args.workshop else args.names
    if not picks:
        cli.error("Choose skills by name, or use --production, --workshop, --all or --list.")
    names = list(dict.fromkeys(s.removeprefix("minecraft-") for s in picks))
    if any(n not in AVAILABLE for n in names):
        cli.error("Unknown skill. Choose from " + ", ".join(AVAILABLE))
    if args.project and not args.project.expanduser().is_dir():
        cli.error("The project directory must already exist.")
    if args.zip_dir and args.target:
        cli.error("--zip-dir is a separate export. Omit --target.")
    if args.dest and args.target == "both":
        cli.error("Use --project or the default home for two clients.")
    home = args.project.expanduser() if args.project else Path.home()
    roots = {"codex": ".agents", "claude": ".claude"}
    clients = list(roots) if args.target == "both" else [args.target or "codex"]
    queue = []
    for client in clients:
        parent = args.zip_dir or args.dest or (home / roots[client] / "skills")
        dest = parent.expanduser().resolve()
        if dest.is_relative_to(SOURCE.resolve()):
            cli.error("Choose a destination outside this checkout's skills folder.")
        for name in names:
            src = SOURCE / ("minecraft-" + name)
            files = source_files(src, "claude" if args.zip_dir else client)
            dst = dest / (src.name + ".zip" if args.zip_dir else src.name)
            if dst.exists() or dst.is_symlink():
                print(f"Skipped existing {dst}")
                continue
            queue.append((src, files, dst))
    for skill, files, dst in queue:
        if args.dry_run:
            print("Would package" if args.zip_dir else "Would install", dst)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if args.zip_dir:
            package(skill, files, dst)
            print("Packaged", dst)
        else:
            copy_skill(skill, files, dst.parent)
            print("Installed", dst)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Installation stopped: {exc}") from None
