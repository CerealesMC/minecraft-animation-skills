"""Make an offline HTML snapshot next to a custom atlas. Never edit the installed atlas."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from find import HERE, index_file


def insert(markup, tag, value):
    # User-authored notes stay in an inert JSON node.
    marker = r'(<script [^>]*id="' + tag + r'"[^>]*>).*?(</script>)'
    data = json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    data = data.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    result, n = re.subn(marker, lambda m: m[1] + data + m[2], markup, flags=re.S)
    if n != 1:
        raise ValueError("Reader template missing or ambiguous.")
    return result


def publish(path, lang=None):
    path = path.expanduser().resolve()
    base = HERE.parent / "assets" if HERE.name == "scripts" else HERE
    if path.is_relative_to(HERE.parent if HERE.name == "scripts" else HERE):
        raise ValueError("Choose a separate local atlas.")
    original, refs = index_file(path, check_all=True)
    if original.get("edition") != "custom" or not original["shots"]:
        raise ValueError("Select a custom atlas with at least one study.")
    lang = lang or original.get("language", "en")
    if lang not in {"en", "fr"}:
        raise ValueError("Choose en or fr.")
    view = dict(schema=1, edition="custom", language=lang, sources=[], shots=[])
    for ref in refs.values():
        if not all(isinstance(ref.get(k), str) for k in ("title", "author", "id")):
            raise ValueError("Expected a title, author and source ID.")
        view["sources"].append(dict(id=ref["id"], title=ref["title"], author=ref["author"], kind="study"))
    for shot in original["shots"]:
        cell = shot["cell"]
        if len(cell) != 2 or not all(type(n) is int and 0 < n <= 10000 for n in cell):
            raise ValueError("Invalid frame dimensions.")
        fields = "id source skill topic title labels tags look try check ask cell frames seconds board sha256"
        row = {k: shot[k] for k in fields.split()}
        view["shots"].append(row)
    source = (base / "index.html").read_text(encoding="utf8")
    out = insert(source, "library", view)
    out = insert(out, "motions", {"lessons": {}})
    out = re.sub(r'<html lang="(fr|en)">', '<html lang="' + lang + '">', out, count=1)
    raw = out.encode("utf8")
    name = "atlas-" + hashlib.sha256(raw).hexdigest()[:12] + ".html"
    target = path.parent / name
    if target.is_symlink() or (target.exists() and target.read_bytes() != raw):
        raise ValueError("Choose a new folder for this atlas.")
    if not target.exists():
        with target.open("xb") as f:
            f.write(raw)
    return target


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("index", type=Path)
    p.add_argument("--lang", choices=("en", "fr"))
    args = p.parse_args()
    try:
        print(publish(args.index, args.lang))
    except (KeyError, TypeError, OSError, ValueError, AttributeError) as err:
        p.error(str(err))
