import os
import tempfile
import unittest
from pathlib import Path

from concept import boxes, record
from decompose import expand
from PIL import Image


class Decomposition(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        Image.new("RGB", (200, 100)).save("ref.png")
        self.grid = {
            "key": "Slot",
            "role": "template",
            "rect": [5, 4, 10, 10],
            "grid": [2, 3, 12, 11],
        }
        self.tree = {
            "size": [200, 100],
            "nodes": [
                {
                    "key": "Panel",
                    "role": "group",
                    "rect": [30, 20, 90, 70],
                    "children": [self.grid],
                }
            ],
        }

    def test_pipeline(self):
        result = expand("ref.png", self.tree)
        panel = result["batches"][1]
        self.assertEqual(panel["parent"], ["Panel"])
        self.assertEqual(panel["roles"]["Slot_1_2"], "template")
        doc = record("ref.png", panel["regions"], "overlay.png")
        self.assertEqual(len(doc["layers"]), 6)
        self.assertEqual(
            boxes(doc, [400, 200], "contain")[-1]["box"], [118, 70, 20, 20]
        )

    def test_reject(self):
        for grid in ([1, 2, 0, 0], [1, 2, 200, 0], [0, 1, 0, 0]):
            self.grid["grid"] = grid
            with self.assertRaises(ValueError):
                expand("ref.png", self.tree)


if __name__ == "__main__":
    unittest.main()
