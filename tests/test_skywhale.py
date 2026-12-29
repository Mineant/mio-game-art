"""Verify published frames against the reviewed region manifest."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


class Skywhale(unittest.TestCase):
    def test_published_frames(self):
        folder = Path("docs/skywhale")
        for engine in ("unity", "unreal", "godot"):
            with self.subTest(engine=engine):
                result = subprocess.run(
                    [sys.executable, "-B", "ui/scripts/region_check.py",
                     folder / "regions.json", folder / f"{engine}-filled.webp",
                     "--review", folder / f"{engine}-review.json"],
                    cwd=Path(__file__).resolve().parents[1],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertTrue(report["passed"])
                names = {r["key"] for r in report["regions"]}
                for button in ("LB", "RB", "L", "RS", "A", "B"):
                    self.assertIn("Glyph" + button, names)
                    self.assertIn("Label" + button, names)
