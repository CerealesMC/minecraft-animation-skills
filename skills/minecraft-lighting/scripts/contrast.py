"""Compare the brightness of two patches across selected frames of a display render."""

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def source(path, commands=("ffmpeg", "ffprobe")):
    file = path.expanduser().resolve()
    if not file.is_file():
        raise ValueError("Local file not found.")
    if any(not shutil.which(command) for command in commands):
        raise ValueError("Required on PATH | " + ", ".join(commands))
    return file


def read_output(cmd):
    run = subprocess.run(
        cmd, capture_output=True, check=False, stdin=subprocess.DEVNULL
    )
    if run.returncode:
        raise ValueError(
            run.stderr.decode("utf-8", "replace").strip()[-450:] or "Decoding failed."
        )
    return run.stdout


# Use relative patch sizes for renders of different dimensions.
W, H = 384, 216


def rectangle(vals):
    x, y, w, h = vals
    if not (0 <= x < x + w <= 100 and 0 <= y < y + h <= 100):
        raise ValueError(
            "Each rectangle must fit in the frame using percentages from 0 to 100."
        )
    a, b = round(W * x / 100), round(H * y / 100)
    c, d = round(W * (x + w) / 100), round(H * (y + h) / 100)
    if c <= a or d <= b:
        raise ValueError("Patch too small for the sampling grid.")
    return a, b, c, d


def measure(rgb, box):
    l, t, r, b = box
    gray = []
    for y in range(t, b):
        for x in range(l, r):
            offset = 3 * (y * W + x)
            red, green, blue = rgb[offset : offset + 3]
            gray.append((2126 * red + 7152 * green + 722 * blue + 5000) // 10000)
    gray.sort()

    def q(f):
        return gray[round(f * (len(gray) - 1))]

    return {
        "p10": q(0.10),
        "median": q(0.5),
        "p90": q(0.90),
        "white_pct": round(100 * sum(g >= 250 for g in gray) / len(gray), 2),
        "black_pct": round(100 * sum(g <= 5 for g in gray) / len(gray), 2),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("file", type=Path)
    ap.add_argument(
        "--frames", nargs="+", type=int, default=[1], help="The first frame is 1."
    )
    ap.add_argument("--subject", nargs=4, type=float, required=True)
    ap.add_argument("--background", nargs=4, type=float, required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    file = source(a.file, ("ffmpeg",))
    frames = sorted(set(a.frames))
    if frames[0] < 1 or len(frames) > 60:
        ap.error("Choose 1 to 60 positive frame numbers.")
    subject, background = rectangle(a.subject), rectangle(a.background)
    where = "+".join(f"eq(n,{n - 1})" for n in frames)
    vf = f"select='{where}',scale={W}:{H}:flags=area,format=rgb24"
    raw = read_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-protocol_whitelist",
            "file,pipe",
            "-i",
            str(file),
            "-map",
            "0:v:0",
            "-an",
            "-vf",
            vf,
            "-fps_mode",
            "passthrough",
            "-frames:v",
            str(len(frames)),
            "-f",
            "rawvideo",
            "pipe:1",
        ]
    )
    step = 3 * W * H
    if len(raw) != step * len(frames):
        ap.error(
            f"{len(raw) // step} of {len(frames)} frames found. Check the clip length."
        )
    report = []
    for j, n in enumerate(frames):
        frame = raw[j * step : (j + 1) * step]
        u, v = measure(frame, subject), measure(frame, background)
        delta = u["median"] - v["median"]
        report.append({"frame": n, "subject": u, "background": v, "delta": delta})
        if not a.json:
            print(
                f"{n:5} | subject {u['median']:3} | background {v['median']:3} | difference {delta:+4} | near white {u['white_pct']}% / {v['white_pct']}%"
            )
    if a.json:
        print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ZeroDivisionError) as err:
        raise SystemExit(f"Check failed | {err}") from None
