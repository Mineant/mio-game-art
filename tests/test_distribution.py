"""Keep the public skill self-contained, including its adapter and documentation."""
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Distribution(unittest.TestCase):
    def test_entry(self):
        self.assertIn("name: mio-game-art\n", (ROOT / "SKILL.md").read_text("utf8"))
        self.assertIn('display_name: "Mio Game Art"', (ROOT / "agents/openai.yaml").read_text("utf8"))

    def test_adapter_files(self):
        for manifest in ROOT.glob("ui/adapters/*/adapter.json"):
            data = json.loads(manifest.read_bytes())
            for name in [data["entry"], data["core"], *data["evidence"]]:
                self.assertTrue((manifest.parent / name).is_file(), name)

    def test_local_links(self):
        for source in ROOT.rglob("*.md"):
            if any(p.startswith(".") for p in source.relative_to(ROOT).parts):
                continue
            for href in re.findall(r"\]\(([^)\s]+)\)", source.read_text("utf8")):
                url = urlsplit(href)
                if url.scheme in ("https", "http"):
                    continue
                with self.subTest(source=source.name, href=href):
                    dest = (source.parent / unquote(url.path)).resolve() if url.path else source
                    self.assertTrue(dest.is_relative_to(ROOT) and dest.exists())
                    if url.fragment and dest.suffix == ".md":
                        titles = re.findall(r"^#+ (.+)$", dest.read_text("utf8"), re.M)
                        slugs = {re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles}
                        self.assertIn(unquote(url.fragment), slugs)
