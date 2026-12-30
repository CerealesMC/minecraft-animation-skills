"""Align PCM transients to a frame clock. No external libraries."""
import argparse
from array import array
import csv
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys
import wave

RATE = 48000
FIELDS = "cue,frame,file,anchor_ms,gain_db,pan,bias_ms".split(",")


def take(path):
    if not path.is_file() or path.suffix.lower() != ".wav":
        raise ValueError(f"Expected a local WAV file: {path.name}")
    with wave.open(str(path), "rb") as f:
        c = f.getnchannels()
        if (f.getframerate(), f.getsampwidth(), f.getcomptype()) != (RATE, 2, "NONE") or c not in (1,2):
            raise ValueError("Recordings must be 48 kHz, 16-bit PCM mono or stereo.")
        if f.getnframes() > 120*RATE:
            raise ValueError("Trim individual recordings to at most two minutes.")
        buf = array("h", f.readframes(f.getnframes()))
        if len(buf) != c*f.getnframes():
            raise ValueError("Incomplete PCM data.")
    if sys.byteorder != "little":
        buf.byteswap()
    return buf, c


def save(path, samples, gain):
    buf = array("h", (max(-32768,min(32767,round(v*gain))) for v in samples))
    if sys.byteorder != "little":
        buf.byteswap()
    with path.open("xb") as fp, wave.open(fp,"wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(buf.tobytes())


def read_rows(sheet):
    with sheet.open("r", encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        if reader.fieldnames != FIELDS:
            raise ValueError("CSV header must be " + ",".join(FIELDS))
        rows = list(reader)
    if not rows or any(None in x or None in x.values() for x in rows):
        raise ValueError("Expected complete CSV cues.")
    return rows


def render(a):
    if a.fps <= 0 or a.frames < 1 or a.frames/a.fps > 600:
        raise ValueError("Use a positive frame rate and a shot up to 600 seconds.")
    length = round(RATE*a.frames/a.fps)
    if length < 1 or a.fps > RATE:
        raise ValueError("Frame rate is too high.")
    if a.out.exists() or a.out.is_symlink():
        raise ValueError("Choose a new output folder.")
    root = a.sheet.resolve().parent
    seen, report = set(), []
    def layers(log):
        for row in rows:
            name = row["cue"]
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,49}",name) or (log and name.lower() in seen):
                raise ValueError("Use a unique alphanumeric cue name for each action.")
            seen.add(name.lower())
            frame = int(row["frame"])
            anchor = Fraction(row["anchor_ms"])
            bias = Fraction(row["bias_ms"] or "0")
            level, pan = float(row["gain_db"]),float(row["pan"])
            if not 1 <= frame <= a.frames or not -1 <= pan <= 1 or not -120 <= level <= 24 or anchor < 0:
                raise ValueError("Invalid frame, anchor, pan or gain for " + name)
            target = round((frame-1)*RATE/a.fps + bias*RATE/1000)
            if not 0 <= target < length:
                raise ValueError("The target lies outside the shot: " + name)
            path = Path(row["file"])
            if path.is_absolute() or path.drive or not (root/path).resolve().is_relative_to(root):
                raise ValueError("Use a relative WAV path inside the cue folder.")
            if a.clicks:
                src, channels, mark = array("h",[14800,-12500,8100,-5100,3100,-1800,900,-450]),1,0
            else:
                src, channels = take(root/path)
                mark = round(anchor*RATE/1000)
            count = len(src)//channels
            if mark >= count:
                raise ValueError("Anchor beyond end of " + name)
            start = target - mark
            lo, hi = max(0,-start), min(count,length-start)
            gain = 10**(level/20)
            left = gain * math.sqrt(min(1,1-pan))
            right = gain * math.sqrt(min(1,1+pan))
            if log:
                report.append(dict(cue=name,frame=frame,target_sample=target,bias_ms=float(bias),
                                   anchor_sample=mark,start_sample=start,trim_head=lo,trim_tail=count-hi))
            def part(src=src, channels=channels, lo=lo, hi=hi, start=start, left=left, right=right):
                for i in range(lo,hi):
                    j = i*channels
                    yield 2*(start+i), src[j]*left, src[j+channels-1]*right
            yield name, part()
    rows = read_rows(a.sheet)
    mix = array("f", [0.0]) * (length*2)
    peak = 0.0
    for name, part in layers(True):
        for j,l,r in part:
            mix[j] += l
            mix[j+1] += r
            peak = max(peak,abs(l),abs(r))
    peak = max(peak, max(mix), -min(mix))
    scale = min(1.0, 30500/max(peak,1))
    a.out.mkdir(parents=True)
    save(a.out/"review.wav",mix,scale)
    del mix
    if a.stems:
        for name, part in layers(False):
            track = array("f", [0.0]) * (length*2)
            for j,l,r in part:
                track[j],track[j+1] = l,r
            save(a.out/("cue-"+name+".wav"),track,scale)
            del track
    data = dict(mode="calibration" if a.clicks else "recordings",rate=RATE,fps=str(a.fps),
                samples=length,frames=a.frames,gain=scale,cues=report)
    with (a.out/"timing.json").open("x", encoding="utf-8") as fp:
        json.dump(data,fp,indent=2)
    print(len(report),data["mode"],"cues,",length,"samples per channel")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sheet",type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--frames",required=True,type=int)
    p.add_argument("--fps",required=True,type=Fraction)
    p.add_argument("--clicks",action="store_true")
    p.add_argument("--stems",action="store_true")
    try:
        render(p.parse_args())
    except (ValueError, OSError, ZeroDivisionError, OverflowError, wave.Error, EOFError) as exc:
        p.error(str(exc))
