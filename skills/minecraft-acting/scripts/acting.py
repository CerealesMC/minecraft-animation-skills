"""Produce a small acting chart or add an unbound guide to a separate Blender copy."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

# Offsets below are authored at 30 fps. Each list is an independent channel.
BEATS = {
    "notice": {
        "eyes": [(0,0),(2,1),(5,.88),(10,.25),(15,.09)],
        "head": [(0,0),(3,0),(9,.94),(12,1.05),(16,1)],
        "shoulders": [(0,0),(6,0),(13,.34),(18,.32)],
        "brow": [(0,0),(3,.78),(6,1),(14,.37)],
        "close": [(0,0),(11,0),(13,1),(14,1),(17,0)],
    },
    "recoil": {
        "eyes": [(0,0),(1,.91),(4,.95),(8,.65),(14,.36)],
        "head": [(0,0),(1,.06),(4,-.43),(7,-.22),(11,.65),(15,1)],
        "shoulders": [(0,0),(2,-.03),(7,-.25),(16,.14)],
        "brow": [(0,0),(2,.9),(5,-.6),(9,-.34),(14,.32)],
        "close": [(0,0),(2,1),(4,1),(7,0)],
    },
    "commit": {
        "eyes": [(0,0),(2,.84),(7,.92),(14,.24),(18,0)],
        "head": [(0,0),(6,.02),(12,.76),(16,1)],
        "shoulders": [(0,0),(8,0),(16,.61),(22,.74)],
        "brow": [(0,0),(4,-.35),(7,-.82),(17,-.44)],
        "close": [(0,0),(5,0),(7,1),(10,0)],
    },
}
NAMES = dict(eyes="eyes_local_deg", head="head_world_deg",
             shoulders="shoulders_world_deg", brow="brow", close="close")


def plan(cue, turn, fps, mode, blink, speed):
    if cue < 1 or not 12 <= fps <= 240 or not math.isfinite(turn) or not 0 < abs(turn) <= 85:
        raise ValueError("Use a positive cue, 12–240 fps and a nonzero turn of at most 85 degrees.")
    if not .25 <= speed <= 3:
        raise ValueError("Use speed from 0.25 to 3.")
    eyes = math.copysign(min(abs(turn)*.58,16),turn)
    factors = dict(head=turn, shoulders=turn, eyes=eyes, brow=1, close=1)
    channels = {}
    for label, timing in BEATS[mode].items():
        if label == "close" and not blink:
            timing = [(0,0)]
        series = []
        for offset, value in timing:
            f = cue + round(offset*fps/(30*speed))
            if series:
                f = max(f, series[-1][0]+1)
            series.append([f,round(value*factors[label],4)])
        channels[NAMES[label]] = series
    return dict(cue=cue, mode=mode, fps=str(fps), channels=channels,
                last=max(v[-1][0] for v in channels.values()))


def write_copy(bpy, target, data):
    if not bpy.app.background or not bpy.data.filepath or target.suffix.lower() != ".blend":
        raise ValueError("Use a saved file in background mode and a new .blend path.")
    sc = bpy.context.scene
    if sc.frame_start > data["cue"] or sc.frame_end < data["last"]:
        raise ValueError("The guide would extend outside the scene.")
    guide = bpy.data.objects.new("Acting guide",None)
    sc.collection.objects.link(guide)
    guide.empty_display_type = "ARROWS"
    guide.empty_display_size = .19
    guide.hide_render = True
    guide["mode"] = data["mode"]
    for name, seq in data["channels"].items():
        for f, value in seq:
            guide[name] = float(value)
            guide.keyframe_insert(data_path='["'+name+'"]',frame=f,group="Performance")
    act = guide.animation_data.action
    act.name = "Acting / " + data["mode"]
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:
                        k.interpolation = "BEZIER"
                        k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
    sc.frame_set(sc.frame_current,subframe=sc.frame_subframe)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()), copy=True, relative_remap=True)
    if "FINISHED" not in result:
        raise RuntimeError("The Blender copy was not saved.")


def main():
    in_blender = "bpy" in sys.modules
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cue",type=int,required=True)
    ap.add_argument("--fps",type=Fraction)
    ap.add_argument("--turn",type=float,required=True)
    ap.add_argument("--mode",choices=BEATS,default="notice")
    ap.add_argument("--speed",type=Fraction,default=Fraction(1))
    ap.add_argument("--no-blink",action="store_true")
    ap.add_argument("--out",type=Path)
    ap.add_argument("--copy",type=Path)
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:] if in_blender and "--" in sys.argv else None)
    if args.copy and not in_blender:
        ap.error("--copy requires Blender.")
    for dst in (args.out,args.copy):
        if dst and (dst.exists() or dst.is_symlink() or not dst.parent.is_dir()):
            ap.error("Choose new output names in existing directories.")
    if args.out and args.out.suffix.lower() != ".json":
        ap.error("Use a .json chart.")
    fps = args.fps or Fraction(30)
    if args.fps is not None and args.fps <= 0:
        ap.error("Use a positive rate.")
    if in_blender:
        import bpy
        r = bpy.context.scene.render
        scene_rate = Fraction(r.fps,1)/Fraction(str(r.fps_base)).limit_denominator(10000)
        if args.fps is not None and abs(args.fps-scene_rate) > .001:
            ap.error("Use the scene frame rate.")
        fps = scene_rate
    result = plan(args.cue, args.turn, fps, args.mode, not args.no_blink, args.speed)
    if args.copy:
        write_copy(bpy,args.copy,result)
    text = json.dumps(result,ensure_ascii=True,indent=2)
    if args.out:
        with args.out.open("x",encoding="utf-8") as fp:
            fp.write(text+"\n")
    print(text)


if __name__ == "__main__":
    main()
