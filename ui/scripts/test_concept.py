import os
import tempfile
import unittest
from pathlib import Path

from concept import boxes, record, review, unity
from PIL import Image


class Concept(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.image = Image.new("RGBA", (200, 100))
        self.tile = Image.new("RGBA", (20, 20))
        self.tile.putdata([(i % 256, (i * 53) % 256, i // 2, 255) for i in range(400)])
        self.tile.save("tile.png")
        self.image.paste(self.tile, (15, 20))
        self.image.save("ref.png")

    def make(self, **kwargs):
        return record("ref.png", [dict(key="test", **kwargs)], "overlay.png")

    def test_direct(self):
        d = self.make(rect=[15, 20, 20, 20], crop="copy.png")
        with Image.open("copy.png") as copy:
            self.assertEqual(copy.tobytes(), self.tile.tobytes())
        self.assertEqual(boxes(d, [400, 400], "contain")[0]["box"], [30, 140, 40, 40])
        self.assertEqual(boxes(d, [400, 400], "stretch")[0]["box"], [30, 80, 40, 80])
        self.tile.save("ref.png")
        with self.assertRaises(ValueError):
            boxes(d, [400, 400], "contain")

    def test_padding(self):
        d = self.make(
            rect=[20, 20, 32, 32], sprite="tile.png", assetRect=[2, 2, 16, 16]
        )
        self.assertEqual(boxes(d, [200, 100], "contain")[0]["box"], [16, 16, 40, 40])
        self.image.save("tile.png")
        with self.assertRaises(ValueError):
            boxes(d, [200, 100], "contain")

    def test_search(self):
        d = self.make(sprite="tile.png")
        with self.assertRaises(ValueError):
            boxes(d, [200, 100], "contain")
        self.assertEqual(review(d, ["test"])["layers"][0]["rect"], [15, 20, 20, 20])

    def test_repeat(self):
        self.image.paste(self.tile, (105, 20))
        self.image.save("ref.png")
        d = self.make(sprite="tile.png")
        self.assertEqual(d["layers"][0]["match"]["reason"], "ambiguous")
        with self.assertRaises(ValueError):
            review(d, ["test"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.make(rect=[-1, 0, 20, 10])
        with self.assertRaises(FileExistsError):
            self.make(rect=[0, 0, 10, 10], crop="tile.png")

    def test_binding(self):
        d = self.make(rect=[20, 20, 32, 32])
        s = {
            "root": 1,
            "width": 200,
            "height": 100,
            "snapshot": "test",
            "rows": [{"id": 1, "parent": 0, "name": "root", "active": True}],
        }
        self.assertEqual(unity(d, s, 1, "contain")["op"], "plan")
        s["rows"].append(
            {
                "id": 2,
                "parent": 1,
                "name": "test",
                "active": True,
                "sprite": "",
                "box": [20, 21, 32, 32],
            }
        )
        with self.assertRaises(ValueError):
            unity(d, s, 1, "contain")
        self.assertEqual(unity(d, s, 1, "contain", True)["maxErrorPx"], 1)


if __name__ == "__main__":
    unittest.main()
