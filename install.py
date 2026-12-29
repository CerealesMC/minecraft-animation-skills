"""Install the selected Codex skills from this checkout. Python 3.10+, no downloads."""

import argparse
import shutil
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "skills"
PRODUCTION = ("storyboard", "assets", "animation", "camera", "lighting", "vfx", "sound")
AVAILABLE = (*PRODUCTION, "shot-notes")


def source_files(skill):
    """Copy just the entry point, interface and Python helpers."""
    if skill.is_symlink() or skill.resolve().parent != SOURCE.resolve():
        raise ValueError(f"Expected a regular skill directory: {skill.name}")
    scripts = sorted((skill / "scripts").glob("*.py"))
    files = [skill / "SKILL.md", skill / "agents/openai.yaml", *scripts]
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


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("names", nargs="*", metavar="SKILL", help=", ".join(AVAILABLE))
    group = cli.add_mutually_exclusive_group()
    group.add_argument(
        "--production", action="store_true", help="Install the seven production skills."
    )
    group.add_argument(
        "--all", action="store_true", help="Include the optional shot notebook."
    )
    group.add_argument("--list", action="store_true", help="List skill names and exit.")
    scope = cli.add_mutually_exclusive_group()
    scope.add_argument(
        "--project",
        type=Path,
        help="Install in an existing project's .agents/skills directory.",
    )
    scope.add_argument("--dest", type=Path, help="Set an explicit skills directory.")
    cli.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview destinations without writing files.",
    )
    args = cli.parse_args()
    if args.names and (args.all or args.production or args.list):
        cli.error("Use individual names or one group flag.")
    if args.list:
        print("\n".join("minecraft-" + s for s in AVAILABLE))
        return
    picks = AVAILABLE if args.all else PRODUCTION if args.production else args.names
    if not picks:
        cli.error("Choose skills by name, or use --production, --all or --list.")
    names = list(dict.fromkeys(s.removeprefix("minecraft-") for s in picks))
    if any(n not in AVAILABLE for n in names):
        cli.error("Unknown skill. Choose from " + ", ".join(AVAILABLE))
    if args.project and not args.project.expanduser().is_dir():
        cli.error("The project directory must already exist.")
    home = args.project.expanduser() if args.project else Path.home()
    dest = (
        args.dest.expanduser() if args.dest else home / ".agents" / "skills"
    ).resolve()
    queue = []
    for name in names:
        src = SOURCE / ("minecraft-" + name)
        files = source_files(src)
        dst = dest / src.name
        if dst.exists() or dst.is_symlink():
            print(f"Skipped existing {dst}")
            continue
        if dest.is_relative_to(SOURCE.resolve()):
            cli.error("Choose a destination outside this checkout's skills folder.")
        queue.append((src, files))
    for skill, files in queue:
        if not args.dry_run:
            dest.mkdir(parents=True, exist_ok=True)
            copy_skill(skill, files, dest)
        print("Would install" if args.dry_run else "Installed", dest / skill.name)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Installation stopped: {exc}") from None
