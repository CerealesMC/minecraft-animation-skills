"""Search the smallest useful slice of a local shot atlas. Standard library only."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL = HERE / "atlas.json"
BUNDLED = HERE.parent / "assets" / "atlas.json"
DEFAULT = LOCAL if LOCAL.exists() else BUNDLED
GROUPS = """
wing wings elytra elytres elytre aile ailes
bank turn virage tourne virer roulis inclinaison
water surface eau river riviere fleuve wake sillage canal
splash spray eclaboussures ecume gouttes gerbe
fly flight flying glide planeur vol voler envol
strike hit frappe impact frapper coup choc
hold holding held grip grasp prise saisir tient tenir
hammer mallet marteau masse
hands hand main mains doigt doigts gant glove poing
wrist poignet handle manche
effect effects vfx fx effet effets particule particules particles
spark sparks etincelles etincelle eclats
fire feu flamme flames braise braises embers
arrow bolt fleche projectile carreau trait
sword blade lame epee tranchant fil
block deflection parry parade parer deflect devier deviation
collision clipping clip clips intersection traverse transperce
timing rythme weight poids
boot foot step boots feet steps pas pied pieds bottes appuis marche
bow arc draw tirer corde
sfx audio foley sound son bruitage bruitages
loop boucle raccord seam cycle
blink clignement cligner paupiere paupieres
face eyes eye regard visage yeux oeil
smile sourit sourire
reaction acting jeu expression react reagir rigide rigid raide
camera cadrage cadre angle optique
pan panoramique suivi travelling tracking follow suivre
focus mise nettete net point flou
lighting light lumiere lumieres eclairage
reflection reflet reflets joue cheek
castle city village chateau ville cite decor decors map
transition wipe passage masque cache cut coupe
fall landing land touch atterrissage poser pose reception
butterfly papillon insecte
flash glow eclat lueur halo
crowd foule troupe groupe figurants
jump leap sauter saut
duck duckling ducklings bird birds caneton canetons oiseau oiseaux
walk walking gait stride demarche marche foulee
heel toe sole soles semelle semelles talon pointe
gaze pupils pupil eyes regard yeux pupille pupilles
wobble mimic copy imitate imitation imiter rattraper vaciller
follower followers file groupe troupe group flock retardataire
goggles lunettes
""".strip().splitlines()
IGNORED = set("a an the on off and in at to with of for how do i my from it in this is or la le les un une des du dans sur et au en de que qui mon ma les pour comment avec il me l d qu je quand plus trop fait ca bien".split())
ID = re.compile(r"[a-z][a-z0-9-]{1,46}\Z")


def words(value):
    raw = unicodedata.normalize("NFKD", value.casefold().replace("œ", "oe"))
    raw = "".join(c for c in raw if not unicodedata.combining(c))
    return set(re.findall("[a-z0-9]+", raw)) - IGNORED


def index_file(file, check_all=False):
    doc = json.loads(file.read_text(encoding="utf-8-sig"))
    if doc["schema"] != 1 or not isinstance(doc["shots"], list):
        raise ValueError("Expected shot atlas schema 1.")
    refs = {s["id"]: s for s in doc["sources"]}
    if len(refs) != len(doc["sources"]):
        raise ValueError("Duplicate source.")
    seen = set()
    for row in doc["shots"]:
        code = row["id"]
        if not ID.fullmatch(code) or code in seen or row["source"] not in refs:
            raise ValueError("Invalid shot ID or source.")
        seen.add(code)
        if row["board"] != "boards/" + code + ".jpg":
            raise ValueError("Unexpected board path.")
        for k in ("title", "topic", "ask", "look", "try", "check", "skill"):
            if not isinstance(row[k], str):
                raise ValueError("Expected a text field.")
        if len(row["seconds"]) != 3 or not all(isinstance(t, (float, int)) and math.isfinite(t) and t >= 0 for t in row["seconds"]):
            raise ValueError("Expected three timestamps.")
        if "frames" in row and (len(row["frames"]) != 3 or not all(type(t) is int and t > 0 for t in row["frames"])):
            raise ValueError("Expected three one-based frames.")
        if len(row["labels"]) != 3 or not all(isinstance(v, str) for v in row["labels"] + row["tags"]):
            raise ValueError("Expected three labels and a list of tags.")
        if check_all:
            board_path(file, row)
    return doc, refs


def board_path(file, row):
    path = file.parent / row["board"]
    if path.is_symlink() or path.parent.is_symlink() or not path.resolve().is_relative_to(file.parent.resolve()):
        raise ValueError("Unsafe board path.")
    if not path.is_file() or path.stat().st_size > 12_000_000:
        raise ValueError("Board missing or too large.")
    raw = path.read_bytes()
    if not raw.startswith(b"\xff\xd8") or hashlib.sha256(raw).hexdigest() != row["sha256"]:
        raise ValueError("Board integrity check failed for " + row["id"])
    return path


def lookup(doc, refs, query, topic=None, source=None, code=None):
    terms = words(query)
    families = [set(t.split()) for t in GROUPS]
    options = {t: set().union(*(g for g in families if t in g)) - {t} for t in terms}
    ranked = []
    for ordinal, row in enumerate(doc["shots"]):
        if code and code != row["id"]:
            continue
        if topic and topic != row["topic"] or source and source != row["source"]:
            continue
        author = refs[row["source"]]
        core = words(" ".join([row["id"], row["topic"], row["title"], row["skill"], *row["tags"]]))
        hint = words(" ".join([author["title"], author["author"], row["ask"], *row["labels"]]))
        body = words(" ".join([row["look"], row["try"], row["check"]]))
        total = hits = 0
        for term, near in options.items():
            score = max((points if term in group else points * .68 if near & group else 0)
                        for group, points in [(core, 9), (hint, 5), (body, 2)])
            total += score
            hits += score > 0
        if query and not hits and not code:
            continue
        ranked.append((-(total + hits * 3), ordinal, row))
    return [r for score, i, r in sorted(ranked)]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("words", nargs="*")
    cli.add_argument("--index", type=Path, default=DEFAULT)
    cli.add_argument("--limit", type=int, default=2)
    cli.add_argument("--id")
    cli.add_argument("--topic")
    cli.add_argument("--source")
    for flag in ("check", "list", "json", "details"):
        cli.add_argument("--" + flag, action="store_true")
    args = cli.parse_args()
    if not 1 <= args.limit <= 20:
        cli.error("Choose 1 to 20 results.")
    if not (args.words or args.source or args.topic or args.id or args.list or args.check):
        cli.error("Supply a query, --id, --topic, --source, --list or --check.")
    file = args.index.resolve()
    try:
        doc, refs = index_file(file, args.check)
        if args.check:
            print("OK", doc["edition"], len(refs), "sources,", len(doc["shots"]), "boards")
            return
        rows = lookup(doc, refs, " ".join(args.words), args.topic, args.source, args.id)
        if args.id and not rows:
            cli.error("No matching shot ID.")
        results = []
        for row in (rows if args.list else rows[:args.limit]):
            if args.list:
                public = {k: row[k] for k in ("id", "source", "topic", "title")}
                results.append(public)
                if not args.json:
                    print(" | ".join(public.values()))
                continue
            ref = refs[row["source"]]
            board = board_path(file, row).relative_to(file.parent).as_posix()
            answer = {k: row[k] for k in ("id", "title", "source", "board", "look", "try", "check", "skill")}
            answer["film"] = ref["title"]
            answer["author"] = ref["author"]
            for key in ("frames", "seconds", "template"):
                if key in row:
                    answer[key] = row[key]
            if args.details:
                answer.update(row, credit=ref)
            results.append(answer)
            if not args.json:
                stamp = ("frames " + " / ".join(map(str, row["frames"]))) if "frames" in row else " / ".join(str(t) + " s" for t in row["seconds"])
                print(f"[{row['id']}] {row['title']} · {ref['title']} · {stamp}")
                print("See   " + row["look"])
                print("Try   " + row["try"])
                print("Check " + row["check"])
                print(board, row["skill"], row.get("template", ""))
                if args.details:
                    print(ref["author"], ref.get("url", ""), row["labels"], row["seconds"])
        if args.json:
            print(json.dumps(results, ensure_ascii=False, separators=(",", ":")))
        elif not results:
            print("No matching study. Try --list.")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
