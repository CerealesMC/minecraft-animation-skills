"""Search and record short shot notes in a local SQLite database."""

import argparse
import json
import re
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

MAGIC = 0x4D43534E


def normalize(s):
    clean = unicodedata.normalize("NFKD", s.casefold())
    return " ".join(
        re.findall(
            r"[^\W_]+", "".join(c for c in clean if not unicodedata.combining(c))
        )
    )


def words(s):
    return {
        w
        for w in normalize(s).split()
        if len(w) > 1
        and w
        not in {
            "the",
            "an",
            "on",
            "or",
            "and",
            "is",
            "are",
            "in",
            "of",
            "by",
            "to",
            "for",
            "from",
            "at",
            "we",
            "as",
            "it",
            "with",
        }
    }


def key(s):
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


def compact(s, maximum):
    s = " ".join(s.split())
    if not s or len(s) > maximum or any(ord(c) < 32 for c in s):
        raise ValueError(f"Enter between 1 and {maximum} characters.")
    return s


def open_database(path, write):
    if path.suffix.lower() not in (".sqlite3", ".sqlite", ".db"):
        raise ValueError("Use a local .sqlite3, .sqlite or .db file.")
    if Path(__file__).resolve().parents[1] in path.parents:
        raise ValueError("Keep the database outside the skill directory.")
    new_file = not path.exists()
    if new_file and not write:
        return None
    if new_file:
        path.touch(exist_ok=False)
    db = sqlite3.connect(
        path.as_uri() + ("?mode=rw" if write else "?mode=ro"), uri=True
    )
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        if new_file:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("PRAGMA application_id=" + str(MAGIC))
                db.execute("""CREATE TABLE notes (
                    id INTEGER PRIMARY KEY, date TEXT NOT NULL, project TEXT NOT NULL,
                    topic TEXT NOT NULL, kind TEXT NOT NULL, marker TEXT NOT NULL,
                    text TEXT NOT NULL, replaces INTEGER UNIQUE REFERENCES notes(id))""")
        if db.execute("PRAGMA application_id").fetchone()[0] != MAGIC:
            raise ValueError("The existing file is not a compatible shot notebook.")
        db.row_factory = sqlite3.Row
        return db
    except Exception:
        db.close()
        raise


def add(db, a):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if a.replaces is not None:
            old = db.execute(
                "SELECT project,topic FROM notes WHERE id=?", (a.replaces,)
            ).fetchone()
            if not old or (old["project"], old["topic"]) != (a.project, a.topic):
                raise ValueError("Check the note ID, project and topic.")
            if db.execute(
                "SELECT 1 FROM notes WHERE replaces=?", (a.replaces,)
            ).fetchone():
                raise ValueError(
                    "That note has been replaced. Look up the current note."
                )
        existing = db.execute(
            """SELECT id FROM notes n
             WHERE project=? AND topic=? AND kind=? AND marker=? AND text=?
             AND NOT EXISTS (SELECT 1 FROM notes r WHERE r.replaces=n.id)""",
            (a.project, a.topic, a.type, a.marker, a.text),
        ).fetchone()
        if existing:
            if a.replaces is not None:
                raise ValueError("That correction is already active.")
            return {"id": existing["id"], "status": "already active"}
        t = datetime.now(timezone.utc).isoformat(timespec="seconds")
        new = db.execute(
            "INSERT INTO notes(date,project,topic,kind,marker,text,replaces) VALUES (?,?,?,?,?,?,?)",
            (t, a.project, a.topic, a.type, a.marker, a.text, a.replaces),
        )
        return {"id": new.lastrowid, "status": "added"}


def find(db, a):
    terms = words(a.query)
    results = []
    rows = db.execute(
        """SELECT n.*, r.id AS replaced_by FROM notes n
                         LEFT JOIN notes r ON r.replaces=n.id
                         WHERE n.project IN (?, 'global')""",
        (a.project,),
    )
    for row in rows:
        if row["replaced_by"] and not a.history:
            continue
        if a.topic and a.topic != row["topic"]:
            continue
        text = " ".join(row[k] for k in ("topic", "marker", "text"))
        matches = terms & words(text)
        exact = bool(normalize(a.query) and normalize(a.query) in normalize(text))
        if a.query and not matches and not exact:
            continue
        score = (
            not bool(row["replaced_by"]),
            row["project"] == a.project,
            exact,
            len(matches),
            row["id"],
        )
        results.append((score, dict(row)))
    return [row for _, row in sorted(results, reverse=True)[: a.limit]]


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--project", required=True)
    parser.add_argument("--json", action="store_true")
    sub = parser.add_subparsers(dest="action", required=True)
    q = sub.add_parser("find")
    q.add_argument("query", nargs="?", default="")
    q.add_argument("--topic")
    q.add_argument("--history", action="store_true")
    q.add_argument("--limit", type=int, default=2)
    n = sub.add_parser("add")
    n.add_argument("--topic", required=True)
    n.add_argument(
        "--type", choices=("feedback", "trial", "observation"), required=True
    )
    n.add_argument("--marker", default="")
    n.add_argument("--replaces", type=int)
    n.add_argument("text")
    a = parser.parse_args()
    a.project = key(compact(a.project, 80))
    if a.topic is not None:
        a.topic = key(compact(a.topic, 60))
    write = a.action == "add"
    if write:
        a.text = compact(a.text, 600)
        a.marker = compact(a.marker, 90) if a.marker else ""
    elif not 1 <= a.limit <= 100:
        parser.error("Choose a limit between 1 and 100.")
    db = open_database(a.db.resolve(), write)
    records = []
    if db is not None:
        with closing(db):
            records = add(db, a) if write else find(db, a)
    if a.json:
        print(json.dumps(records, ensure_ascii=False))
    elif write:
        print("Note", records["id"], records["status"])
    elif not records:
        print("No matching notes.")
    else:
        for r in records:
            status = f" | replaced by {r['replaced_by']}" if r["replaced_by"] else ""
            print(
                f"#{r['id']} | {r['date'][:10]} | {r['project']} | {r['topic']} | {r['kind']} {r['marker']}{status}"
            )
            print(r["text"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as err:
        raise SystemExit(f"Notebook | {err}") from None
