"""Make a private, self-contained still board from a pose report and optional local renders."""
from __future__ import annotations

import argparse
import base64
from fractions import Fraction
from html import escape
import json
import math
from pathlib import Path
import subprocess


def load(path):
    if path.suffix.lower() != ".json" or not path.is_file() or path.stat().st_size > 40_000_000:
        raise ValueError("Choose a local pose report up to 40 MB.")
    data = json.loads(path.read_text("utf-8-sig"))
    if (data.get("schema") != "arm-review-1" or not 0.1 <= data["aspect"] <= 10
            or not 1 <= data["fps"] <= 240 or not 1 <= len(data["samples"]) <= 40000):
        raise ValueError("Expected a report from pose_check.py.")
    return data


def movie_info(movie, data):
    if not movie:
        return
    if (not movie.is_file() or movie.suffix.lower() not in {".mp4", ".mov", ".mkv", ".webm", ".avi"}):
        raise ValueError("Provide a local video export.")
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
         "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate,sample_aspect_ratio",
         "-of", "json", str(movie.resolve())], timeout=30,
    )
    row = json.loads(raw)["streams"][0]
    sar = row.get("sample_aspect_ratio", "1:1")
    par = 1 if sar in {"N/A", "0:1"} else float(Fraction(sar.replace(":", "/")))
    if (abs(float(Fraction(row["avg_frame_rate"])) - data["fps"]) > .005
            or abs(row["width"] * par / row["height"] / data["aspect"] - 1) > .004):
        raise ValueError("Use the matching constant-rate film at its original aspect ratio.")


def jpeg(movie, k):
    if k < 0:
        raise ValueError("A requested frame falls before this export. Check --first.")
    # Select by decoded index so a slow seek never rounds across a cut.
    output = subprocess.check_output(
        ["ffmpeg", "-nostdin", "-v", "error", "-threads", "3", "-protocol_whitelist", "file,pipe",
         "-i", str(movie.resolve()), "-map", "0:v:0", "-an", "-sn", "-dn", "-map_metadata", "-1",
         "-vf", f"select=eq(n\\,{k}),scale=1024:-2:flags=area", "-frames:v", "1",
         "-pix_fmt", "yuvj420p", "-q:v", "3", "-c:v", "mjpeg", "-f", "image2pipe", "-"],
        timeout=120,
    )
    if not output.startswith(b"\xff\xd8") or not output.endswith(b"\xff\xd9"):
        raise ValueError(f"Could not decode video index {k}. Check the export and --first.")
    return "data:image/jpeg;base64," + base64.b64encode(output).decode("ascii")


def selected(data, side, frames):
    rows = {int(q["frame"]): q for q in data["samples"] if q["side"] == side and int(q["frame"]) == q["frame"]}
    if not rows:
        raise ValueError("The selected side is absent from this report.")
    if frames:
        chosen = sorted(set(int(n) for n in frames.split(",")))
        if not 1 <= len(chosen) <= 9 or len(chosen) != len(frames.split(",")) or not set(chosen) <= rows.keys():
            raise ValueError("Choose 1–9 distinct integer frames in the report.")
    else:
        candidates = [min(rows), max(rows, key=lambda n: rows[n]["wrist"]), max(rows)]
        candidates += [round(q["peak"]) for q in data["warnings"] if q["side"] == side]
        candidates += [round(min(rows) + (max(rows)-min(rows))*v) for v in (.5, .25, .75)]
        chosen = sorted(list(dict.fromkeys(n for n in candidates if n in rows))[:6])
    return [rows[k] for k in chosen]


def layer(row, aspect):
    height = round(1000 / aspect)
    def point(q):
        if q is None:
            return None
        if len(q) != 2 or any(type(c) not in (int, float) or not math.isfinite(c) for c in q):
            raise ValueError("Invalid screen coordinates.")
        return f"{q[0] * 1000:.2f},{q[1] * height:.2f}"

    def circle(xy, size, color):
        x, y = xy.split(",")
        return f'<circle cx="{x}" cy="{y}" r="{size}" fill="{color}" stroke="#10171f" stroke-width="2"/>'

    coords = [point(q) for q in row.get("xy", [])]
    if len(coords) != 4 or not any(coords):
        return '<span class="notice">Projection unavailable</span>'
    svg = [f'<svg viewBox="0 0 1000 {height}" role="img" aria-label="Shoulder to hand in camera view">']
    colors = ["#a3e8ff", "#a3e8ff", "#ffce64" if not row["flags"] else "#ff795e"]
    for i, (start, end) in enumerate(zip(coords, coords[1:])):
        if start and end:
            for width, color in ((11, "#041020dd"), (5, colors[i])):
                svg.append(f'<polyline points="{start} {end}" stroke="{color}" stroke-width="{width}" />')
    for i, xy in enumerate(coords):
        if xy:
            svg.append(circle(xy, 8 if i != 2 else 10, colors[min(i, 2)]))
    marker = point(row.get("marker"))
    if marker:
        svg.append(circle(marker, 5, "#edff9e"))
    return "".join(svg) + "</svg>"


STYLE = """
*{box-sizing:border-box}
:root{color-scheme:dark;--ink:#edf4f8;--muted:#a3b5c7;--line:#25313f;--mint:#98f2cd;--hot:#ffa17d}
body{margin:0;background:#0a1017;color:var(--ink);font:16px/1.45 system-ui,sans-serif}
main{max-width:1640px;padding:3vw 4vw;margin:auto}
h1,h2,p,article,figure{margin:0}
h1{font-size:clamp(32px,4.1vw,68px);letter-spacing:-.045em;line-height:1.1;margin:.2em 0}
h2{font-size:18px} small,nav a,b{font:600 13px/1.6 ui-monospace,Consolas,monospace;letter-spacing:.03em}
small,b{color:var(--mint)}p{color:var(--muted);max-width:78ch}
input{width:19px;height:19px;accent-color:var(--mint);margin:0 9px 0 0;vertical-align:middle}
label{cursor:pointer}a{color:inherit;text-decoration:none}
nav{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:12px 4vw;position:sticky;top:0;
z-index:5;margin:10px -4vw 0;background:#0a1017f7;border-bottom:1px solid var(--line)}
nav a{border:1px solid var(--line);border-radius:6px;padding:5px 10px;color:#dce8f6}
a:hover,a:focus-visible{color:var(--mint);border-color:currentColor}
nav label{margin-left:auto}main:has(#overlay:not(:checked)) svg.bones{display:none}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:16px}
section,header{padding:24px 0;scroll-margin-top:100px}section{border-bottom:1px solid var(--line)}
section:target h2{color:var(--mint)}.pair{margin-top:10px}
figure{background:#131e29;border-radius:10px;overflow:hidden}
.view{position:relative;background:radial-gradient(#1b3042,#08121a)}
.view>*{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.notice{display:grid;place-items:center;color:var(--muted)}
figcaption,.band{display:flex;gap:6px 16px;align-items:baseline;flex-wrap:wrap;padding:12px 16px}
figcaption span,.band span{font-variant-numeric:tabular-nums}
.hot{color:var(--hot)}.band{padding:0}.band strong{font-size:26px}
figure p{padding:0 16px 14px;font-size:14px}
footer{padding:28px 0 44px}footer p{margin:.4em 0}footer a{color:var(--mint)}
.trace{width:100%;background:#101a25;border-radius:6px;margin-top:10px}
@media(max-width:680px){nav{position:relative}nav label{margin:4px 0;flex-basis:100%}section{scroll-margin:10px}}
"""

FR = dict(wrist="poignet", elbow="coude", on_body="main sur le buste", gap="écart entre os",
          shortening="raccourci", screen_fold="pli à l’écran", length="longueur", snap="à-coup",
          grip_drift="glissement", grip_turn="rotation de la prise", contact="contact de surfaces",
          reach="distance à la poignée", offscreen="main hors champ")


def metric(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Invalid measurement.")
    return value


def trace(data, side, fr):
    rows = [q for q in data["samples"] if q["side"] == side]
    limit = metric(data["checks"]["wrist"])
    first, last = metric(rows[0]["frame"]), metric(rows[-1]["frame"])
    def point(k, value):
        return f'{10+580*(k-first)/max(1,last-first):.2f},{100-0.5*value:.2f}'
    path = " ".join(point(metric(q["frame"]), metric(q["wrist"])) for q in rows)
    caption = "Flexion du poignet et seuil" if fr else "Wrist bend and threshold"
    return (f'<svg class="trace" viewBox="0 0 600 110" role="img" aria-label="{caption}">'
            f'<polyline points="{point(first,limit)} {point(last,limit)}" stroke="#ffa17d" '
            f'stroke-dasharray="5 5" stroke-width="1.5"/>'
            f'<polyline points="{path}" stroke="#91eac7" stroke-width="2.5" fill="none"/></svg>')


def document(passes, side, first, fr):
    def l(en, french):
        return french if fr else en
    def fmt(x):
        t = f"{metric(x):.1f}"
        return t.replace(".", ",") if fr else t
    frames = [int(q["frame"]) for q in passes[0][1]]
    title = l("Read the wrist", "Le poignet, image par image")
    lang = l("en", "fr")
    hand = (l("Left arm", "Bras gauche") if side == "left" else l("Right arm", "Bras droit"))
    fps = metric(passes[0][0]["fps"])
    links = "".join(f'<a href="#f{k}">{k:03d}</a>' for k in frames)
    html = [f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" '
            'content="default-src \'none\'; img-src data:; style-src \'unsafe-inline\'; base-uri \'none\'">'
            f'<title>{title} · Pose Check</title><style>{STYLE}</style><main id="top">'
            f'<small>POSE CHECK &nbsp; / &nbsp; {hand.upper()} &nbsp; / &nbsp; {fps:g} FPS</small>'
            f'<h1>{title}</h1><p>',
            l("Follow the blue arm to the palm. Hide the guides to judge the silhouette. "
              "The numbers describe the pose in 3D. The camera can make the bend look larger or smaller.",
              "Suis le bras bleu jusqu’à la main. Masque les repères pour juger la silhouette. "
              "Les angles sont mesurés en 3D. La perspective peut accentuer ou atténuer le pli."),
            f'</p><nav>{links}<label><input id="overlay" type="checkbox" checked>',
            l("Joint guides", "Afficher les articulations"), '</label></nav><header class="pair">']
    for data, chosen, movie, name in passes:
        rows = [r for r in data["samples"] if r["side"] == side]
        peak = max(rows, key=lambda r: metric(r["wrist"]))
        n = sum(bool(q["flags"]) for q in rows)
        html += [f'<article><div class="band"><b>{name}</b><strong>{fmt(peak["wrist"])}°</strong>',
                 l("Peak at frame", "Pic à l’image"), f' {metric(peak["frame"]):g}</div>',
                 trace(data, side, fr),
                 f'<p>{n} / {len(rows)} ', l("samples flagged", "mesures signalées"), ' · ',
                 l("Wrist threshold", "Seuil du poignet"), f' {metric(data["checks"]["wrist"]):g}°</p></article>']
    html.append("</header>")
    for i, k in enumerate(frames):
        html += [f'<section id="f{k}"><h2>Image ' if fr else f'<section id="f{k}"><h2>Frame ',
                 f'{k:03d} &nbsp; <small>{(k-first)/fps:.3f} s</small></h2><div class="pair">']
        for data, chosen, movie, name in passes:
            row = chosen[i]
            flags = [escape(str(FR.get(f, f) if fr else f.replace("_", " "))) for f in row["flags"]]
            aspect = metric(data["aspect"])
            html.append(f'<figure><div class="view" style="aspect-ratio:{aspect:.6f}">')
            if movie:
                html.append(f'<img loading="lazy" alt="{name} · {k}" src="{jpeg(movie,k-first)}">')
            svg = layer(row, aspect).replace("<svg ", '<svg class="bones" ')
            if fr:
                svg = svg.replace("Projection unavailable", "Projection indisponible").replace(
                    "Shoulder to hand in camera view", "De l’épaule à la main, vue caméra")
            html += [svg, f'</div><figcaption><b>{name}</b><span>', l("Wrist", "Poignet"),
                     f' {fmt(row["wrist"])}°</span><span>', l("Elbow", "Coude"),
                     f' {fmt(row["elbow"])}°</span>']
            if "screen_wrist" in row:
                html += ['<span>', l("Wrist on screen", "Poignet à l’écran"),
                         f' {fmt(row["screen_wrist"])}°</span>']
            html.append("</figcaption>")
            if flags:
                html.append('<p class="hot">' + " · ".join(flags) + '</p>')
            elif row.get("view") != "camera":
                html.append('<p>' + l("Check framing manually", "Vérifier le cadre à l’œil") + '</p>')
            else:
                html.append('<p>' + l("No signal here", "Aucune alerte ici") + '</p>')
            html.append("</figure>")
        html.append('</div></section>')
    html += ['<footer><p>', l("Orange marks a sample to inspect. A green dot tracks the prop origin or the chosen grip. "
             "Inspect the frames between stills and play the shot at speed before signing off.",
             "L’orange indique un instant à examiner. Le point vert suit l’origine de l’objet ou le repère de prise choisi. "
             "Vérifie les images intermédiaires et revois le geste à vitesse normale."),
             '</p><p><a href="#top">↑ ', l("Back to the curve", "Revoir la courbe"), '</a></p></footer></main></html>']
    return "".join(html)


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("report", type=Path)
    ap.add_argument("--side", choices=("left", "right"))
    ap.add_argument("--frames", help="1–9 comma-separated whole frame numbers")
    ap.add_argument("--movie", type=Path, help="Optional, matching constant-rate local film")
    ap.add_argument("--other", type=Path, help="Second report for a matched comparison")
    ap.add_argument("--other-movie", type=Path)
    ap.add_argument("--first", type=int, default=1, help="Blender frame at video index 0")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--lang", choices=("en", "fr"), default="en")
    a = ap.parse_args()
    if a.other_movie and not a.other:
        ap.error("--other-movie needs --other.")
    target = a.output.absolute()
    if (target.suffix.lower() != ".html" or target.exists() or target.is_symlink()
            or target.resolve().is_relative_to(Path(__file__).resolve().parents[1])):
        ap.error("Choose a new local HTML file outside this skill.")
    try:
        data = load(a.report)
        side = a.side or data["samples"][0]["side"]
        if side not in ("left", "right"):
            raise ValueError("Arm side unavailable.")
        frames = selected(data, side, a.frames)
        movie_info(a.movie, data)
        fr = a.lang == "fr"
        names = ("AVANT", "APRÈS") if fr else ("BEFORE", "AFTER")
        passes = [(data, frames, a.movie, names[0] if a.other else "POSE")]
        if a.other:
            other = load(a.other)
            for field in ("fps", "aspect", "first", "last", "subdivisions", "checks"):
                if data[field] != other[field]:
                    raise ValueError("Match frame ranges, settings, frame rate and aspect before comparing.")
            movie_info(a.other_movie, other)
            same = selected(other, side, ",".join(str(int(q["frame"])) for q in frames))
            passes.append((other, same, a.other_movie, names[1]))
        html = document(passes, side, a.first, fr)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf8") as out:
            out.write(html + "\n")
        print(f"Private board created with {len(frames)} time points. Check the exported shot at speed.")
    except (KeyError, IndexError, TypeError, AttributeError, ArithmeticError, OSError,
            ValueError, subprocess.SubprocessError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
