"""Find a possible sound attack near a video frame or an equivalent point in a sound stem."""

import argparse
import json
import math
import shutil
import subprocess
import sys
from array import array
from fractions import Fraction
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


SR = 48000


def timestamp(file, video, frame, fps):
    if not video:
        if not fps:
            raise ValueError("Supply --fps for an audio-only file.")
        rate = Fraction(fps.replace(",", "."))
        if rate <= 0:
            raise ValueError("Specify a positive frame rate.")
        return float((frame - 1) / rate)
    if fps:
        raise ValueError(
            "Remove --fps for video. The script uses actual frame timestamps."
        )
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file,pipe",
        "-select_streams",
        str(video["index"]),
        "-show_frames",
        "-show_entries",
        "frame=best_effort_timestamp_time",
        "-of",
        "json",
        str(file),
    ]
    frames = json.loads(read_output(cmd))["frames"]
    if frame > len(frames) or "best_effort_timestamp_time" not in frames[frame - 1]:
        raise ValueError("Frame missing or timestamp unavailable.")
    return float(frames[frame - 1]["best_effort_timestamp_time"])


def measure(file, stream, t, ms):
    half = round(ms * SR / 1000)
    center = round(t * SR)
    start, end = max(0, center - half - 480), center + half + 480
    if end <= 0:
        raise ValueError("The window ends before the audio starts.")
    vf = f"aresample={SR},atrim=start_sample={start}:end_sample={end}"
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
            "0:" + str(stream["index"]),
            "-vn",
            "-af",
            vf,
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "pipe:1",
        ]
    )
    data = array("f")
    data.frombytes(raw)
    if sys.byteorder != "little":
        data.byteswap()
    n = len(data) // 2
    if not start <= center < start + n:
        raise ValueError("The selected instant falls outside the audio stream.")
    energy = [0.0]
    for k in range(0, len(data), 2):
        energy.append(energy[-1] + (data[k] ** 2 + data[k + 1] ** 2) / 2)
    width = SR // 200

    def rms(a, b):
        return math.sqrt(max(0, energy[min(n, b)] - energy[max(a, 0)]) / width)

    lo, hi = max(center - start - half, 0), min(center - start + half + 1, n)
    peak = max(abs(v) for v in data[2 * lo : 2 * hi])
    gain, j = max(
        (rms(i, i + width) - rms(i - width, i), i) for i in range(lo, hi, SR // 1000)
    )
    # Ignore near-silence and steady background sounds.
    hit = (j + start) / SR if gain > max(0.0001, peak * 0.015) else None
    return {
        "track_time_s": round(t, 7),
        "onset_s": round(hit, 7) if hit is not None else None,
        "offset_ms": round((hit - t) * 1000, 2) if hit is not None else None,
        "peak_dbfs": round(20 * math.log10(peak), 2) if peak else None,
        "rms_rise": round(gain, 7),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("file", type=Path)
    ap.add_argument("--frame", type=int, required=True)
    ap.add_argument("--fps", help="Only for audio files with no video stream.")
    ap.add_argument(
        "--window",
        type=int,
        default=100,
        help="Milliseconds on each side of the selected frame.",
    )
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not 1 <= a.frame or not 5 <= a.window <= 1500:
        ap.error("Frame numbers start at 1. Use a window of 5 to 1500 ms per side.")
    file = source(a.file)
    video, audio = meta(file)
    if not audio:
        ap.error("No audio track found.")
    t = timestamp(file, video, a.frame, a.fps)
    start = float(audio.get("start_time", 0)) if video else 0
    result = measure(file, audio, t - start, a.window)
    result.update(frame=a.frame, audio_start_s=start, half_window_ms=a.window)
    if a.json:
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    else:
        print("Frame", a.frame, "| time in track", result["track_time_s"], "s")
        if result["offset_ms"] is None:
            print("No clear onset in this window.")
        else:
            print(
                f"Possible onset {result['onset_s']:.4f} s | offset {result['offset_ms']:+.2f} ms"
            )
        if result["peak_dbfs"] is not None:
            print("Window peak", result["peak_dbfs"], "dBFS | check by ear.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ZeroDivisionError) as err:
        raise SystemExit(f"Check failed | {err}") from None
