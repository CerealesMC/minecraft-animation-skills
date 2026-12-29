"""Build a shot list from one-based start frames. Frame 1 begins at time zero."""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def positive(s):
    try:
        q = Fraction(s.replace(",", "."))
        if q > 0:
            return q
    except (ZeroDivisionError, ValueError):
        pass
    raise argparse.ArgumentTypeError("Use a positive number, such as 30 or 24000/1001.")


def point(s):
    n, _, label = s.partition("|")
    if not n.strip().isdigit() or not label.strip() or any(ord(c) < 32 for c in label):
        raise argparse.ArgumentTypeError('Use a frame and a name, like "1|Start".')
    return int(n), label.strip()


def jsx(data):
    # Serialize marker labels as JSON strings. Never execute their contents.
    cues = {}
    for p in data["shots"]:
        cues[p["start"]] = [p["title"]]
    for r in data["markers"]:
        cues.setdefault(r["frame"], []).append(r["title"])
    settings = [
        data["size"],
        data["frames"],
        float(Fraction(data["fps"])),
        [[n - 1, " / ".join(labels)] for n, labels in sorted(cues.items())],
    ]
    template = """(function (a) {
  if (!app.project) throw Error("Open a project first.");
  app.beginUndoGroup("Shot markers");
  var comp = null;
  try {
    var fps = a[2], n = a[1], cues = a[3];
    comp = app.project.items.addComp("Shot markers", a[0][0], a[0][1], 1, n / fps, fps);
    if (Math.abs(comp.frameDuration * fps - 1) * n > 0.01) throw Error("After Effects rounded the frame rate.");
    comp.duration = comp.frameDuration * n;
    comp.displayStartTime = 0;
    for (var i = 0; i < cues.length; ++i) {
      comp.markerProperty.setValueAtTime(cues[i][0] * comp.frameDuration, new MarkerValue(cues[i][1]));
    }
    comp.openInViewer();
  } catch (e) {
    if (comp) comp.remove();
    throw e;
  } finally { app.endUndoGroup(); }
})(__SETTINGS__);
"""
    return template.replace("__SETTINGS__", json.dumps(settings, ensure_ascii=True))


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--fps", type=positive, required=True)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--seconds",
        type=positive,
        help="Duration in seconds, rounded to the nearest frame.",
    )
    group.add_argument("--frames", type=int)
    ap.add_argument("--shot", type=point, action="append", default=[])
    ap.add_argument("--marker", type=point, action="append", default=[])
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument(
        "--ae", type=Path, help="Write a new JSX marker script for After Effects."
    )
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    total = int(a.seconds * a.fps + Fraction(1, 2)) if a.seconds else a.frames
    if total < 1:
        ap.error("The requested duration is shorter than one frame.")
    size = a.size.lower().split("x")
    if len(size) != 2 or not all(v.isdigit() and 4 <= int(v) <= 30000 for v in size):
        ap.error("Use dimensions such as 1920x1080.")
    shots = a.shot or [(1, "Single shot")]
    start = [n for n, _ in shots]
    if start[0] != 1 or start != sorted(set(start)):
        ap.error("Start at 1 and supply increasing shot starts.")
    if any(n < 1 or n > total for n, _ in shots + a.marker):
        ap.error(f"Markers and shots must fall between frames 1 and {total}.")

    def time_at(n):
        return round(float((n - 1) / a.fps), 8)

    result = {
        "fps": str(a.fps),
        "frames": total,
        "seconds": time_at(total + 1),
        "size": list(map(int, size)),
        "shots": [],
        "markers": [],
    }
    for (n, label), end in zip(shots, start[1:] + [total + 1]):
        result["shots"].append(
            {
                "title": label,
                "start": n,
                "end": end - 1,
                "frames": end - n,
                "seconds": time_at(n),
                "end_exclusive_s": time_at(end),
            }
        )
    for n, label in sorted(a.marker, key=lambda z: z[0]):
        result["markers"].append({"frame": n, "title": label, "seconds": time_at(n)})
    if a.ae:
        if (
            a.ae.suffix.lower() != ".jsx"
            or not 1 <= a.fps <= 99
            or total / a.fps > 10800
        ):
            ap.error(
                "Use a new .jsx file, 1 to 99 fps and a composition up to 3 hours."
            )
        try:
            with a.ae.open("x", encoding="ascii", newline="\n") as stream:
                stream.write(jsx(result))
        except OSError as e:
            ap.error(str(e))
    if a.json:
        print(json.dumps(result, ensure_ascii=False))
        return
    print(f"{total} frames | {a.fps} fps | {time_at(total + 1):.6f} s")
    for p in result["shots"]:
        print(f"{p['start']:5} - {p['end']:5}  {p['seconds']:9.4f} s  {p['title']}")
    for r in result["markers"]:
        print(f"  + {r['frame']:5}  {r['seconds']:9.4f} s  {r['title']}")
    if a.ae:
        print("Created", a.ae.name)


if __name__ == "__main__":
    main()
