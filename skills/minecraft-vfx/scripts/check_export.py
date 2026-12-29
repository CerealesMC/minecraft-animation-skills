"""Inspect transitions, stream timing and the loop seam of a local video."""

import argparse
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from statistics import median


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


def meta(file):
    args = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file,pipe",
        "-show_streams",
        "-show_entries",
        "stream=index,codec_type,codec_name,avg_frame_rate,r_frame_rate,time_base,start_time,duration,width,height,sample_rate,channels:stream_disposition=attached_pic",
        "-of",
        "json",
        str(file),
    ]
    streams = json.loads(read_output(args))["streams"]
    video = next(
        (
            s
            for s in streams
            if s["codec_type"] == "video"
            and not s.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    return video, audio


def transitions(file, stream):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-protocol_whitelist",
        "file,pipe",
        "-i",
        str(file),
        "-map",
        "0:" + str(stream["index"]),
        "-an",
        "-vf",
        "scale=64:36:flags=area,format=rgb24",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "pipe:1",
    ]

    def gap(a, b):
        return round(sum(abs(x - y) for x, y in zip(a, b)) / len(a), 4)

    first, last = None, None
    scores = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            while True:
                raw = proc.stdout.read(64 * 36 * 3)
                if not raw:
                    break
                if len(raw) != 64 * 36 * 3:
                    raise ValueError("Partial frame.")
                if first is None:
                    first = raw
                else:
                    scores.append(gap(last, raw))
                last = raw
        except BaseException:
            proc.terminate()
            raise
        if proc.wait():
            raise ValueError("Could not decode the full clip.")
    if not scores:
        raise ValueError("At least two frames are required.")
    return scores, gap(last, first)


def timing(file, stream, rate):
    raw = read_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-protocol_whitelist",
            "file,pipe",
            "-select_streams",
            str(stream["index"]),
            "-show_frames",
            "-show_entries",
            "frame=best_effort_timestamp",
            "-of",
            "json",
            str(file),
        ]
    )
    stamps = [r.get("best_effort_timestamp") for r in json.loads(raw)["frames"]]
    if any(n is None for n in stamps) or len(stamps) < 2:
        return len(stamps), None
    tick = Fraction(stream["time_base"])
    # Allow one tick for container rounding between presentation timestamps.
    errors = [
        i + 1
        for i, ts in enumerate(stamps)
        if i
        and (
            ts <= stamps[i - 1]
            or abs((ts - stamps[0]) * tick - Fraction(i) / rate) > tick
        )
    ]
    return len(stamps), errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("file", type=Path)
    ap.add_argument("--fps", help="Expected rate, e.g. 30 or 30000/1001.")
    ap.add_argument("--frames", type=int, help="Expected frame count.")
    ap.add_argument("--marker", action="append", type=int, default=[])
    ap.add_argument("--audio", action="store_true", help="Require an audio stream.")
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    file = source(a.file)
    v, audio = meta(file)
    if not v:
        ap.error("No video stream.")
    scores, joint = transitions(file, v)
    count = 1 + len(scores)
    if any(f < 1 or f > count for f in a.marker):
        ap.error(f"Use markers between 1 and {count}.")

    def entry(n):
        return {
            "frame": n,
            "difference": joint
            if n == 1 and a.loop
            else None
            if n == 1
            else scores[n - 2],
        }

    issues = []
    if a.frames is not None and a.frames != count:
        issues.append(f"{count} frames decoded, expected {a.frames}")
    if a.audio and not audio:
        issues.append("Missing audio stream")
    if a.fps:
        rate = Fraction(a.fps.replace(",", "."))
        if rate <= 0:
            ap.error("A positive frame rate is required.")
        n, errs = timing(file, v, rate)
        if n != count or errs is None:
            issues.append("Incomplete timestamps")
        elif errs:
            issues.append(
                f"Frame timing differs from {rate} fps near frames {errs[:5]}"
            )
    indices = sorted(range(2, count + 1), key=lambda n: -scores[n - 2])
    rep = {
        n: [entry(j) for j in range(max(1, n - 2), min(n + 2, count) + 1)]
        for n in a.marker
    }
    stable = [i + 2 for i, x in enumerate(scores) if x == 0]
    recap = {
        "frames": count,
        "video": v,
        "audio": audio,
        "median_difference": median(scores),
        "markers": rep,
        "biggest_changes": [entry(i) for i in indices[:5]],
        "matching_thumbnails": stable,
        "warnings": issues,
    }
    if a.loop:
        recap["seam"] = {
            "last_to_first": joint,
            "neighbors": scores[-2:] + [joint] + scores[:2],
        }
    if a.json:
        print(json.dumps(recap, ensure_ascii=False))
    else:
        print(
            f"{count} frames | {v['width']} x {v['height']} | average {v['avg_frame_rate']} fps | audio",
            audio["codec_name"] if audio else "none",
        )
        print(
            "Median difference",
            median(scores),
            "| review transitions near",
            indices[:5],
        )
        print("Identical adjacent thumbnails", len(stable), stable[:5])
        if a.loop:
            print("Last to first", joint, "| neighbors", recap["seam"]["neighbors"])
        for n, values in rep.items():
            print("Marker", n, "|", [(r["frame"], r["difference"]) for r in values])
        for issue in issues:
            print("Warning |", issue)
    if issues:
        raise SystemExit(2)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ZeroDivisionError) as err:
        raise SystemExit(f"Check failed | {err}") from None
