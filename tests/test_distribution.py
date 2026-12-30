"""Check the shareable files in a source archive or a checkout."""
from pathlib import Path
from urllib.parse import unquote, urlparse
import hashlib
import json
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


def clean_files():
    if (ROOT / ".git").exists():
        rows = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        return [s.decode("utf8") for s in rows.split(b"\0") if s]
    return [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and ".venv" not in p.parts]


class Distribution(unittest.TestCase):
    def test_reviewed_media_only(self):
        allowed = json.loads((ROOT / "tests/workshop-media.json").read_text("utf8"))
        texts = {".md", ".py", ".jsx", ".csv", ".json", ".yaml", ".html", ".js", ".css", ".txt"}
        for name in clean_files():
            if name in {".gitattributes", ".gitignore", ".DS_Store", "Thumbs.db"}:
                continue
            if name in allowed:
                continue
            p = ROOT / name
            self.assertIn(p.suffix.lower(), texts, name)
            body = p.read_text("utf8")
            self.assertNotIn("\0", body, name)
            self.assertIsNone(re.search(r"data:(video|audio)/", body, re.I), name)
        for name, expected in allowed.items():
            p = ROOT / name
            self.assertFalse(p.is_symlink(), name)
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), expected, name)

    def test_relative_document_links(self):
        for md in (ROOT / "README.md", ROOT / "examples/README.md",
                   ROOT / "examples/motion-studies/README.md"):
            for ref in re.findall(r'(?:\]\(|href=")([^"\s)]+)', md.read_text("utf8")):
                url = urlparse(ref)
                if url.scheme or not url.path:
                    continue
                p = (md.parent / unquote(url.path)).resolve()
                self.assertTrue(p.is_relative_to(ROOT) and p.exists(), (md.name, ref))

    def test_study_files_match_the_skill(self):
        for name in ("Impact-Timing.jsx", "poses.json"):
            self.assertEqual((ROOT / "examples/motion-studies" / name).read_bytes(),
                             (ROOT / "skills/minecraft-motion-templates/assets" / name).read_bytes())

    def test_gallery_includes_each_board_once(self):
        page = (ROOT / "examples/README.md").read_text("utf8")
        data = json.loads((ROOT / "skills/minecraft-shot-atlas/assets/atlas.json").read_text("utf8"))
        for row in data["shots"]:
            self.assertEqual(page.count("/assets/" + row["board"] + ")"), 1)
            self.assertIn(row["look"], page)
