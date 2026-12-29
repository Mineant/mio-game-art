import os
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from concept import describe
from region_check import check


class RegionCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        image = Image.new("RGBA", (64, 64), "navy")
        image.paste("white", (30, 60, 34, 64))
        image.save("ref.png")
        image.save("native.png")
        self.spec = dict(reference=describe("ref.png"), regions=[
            dict(key="panel", rect=[0, 0, 64, 60], expect="panel"),
            dict(key="footer", rect=[0, 60, 64, 4], expect="strip"),
            dict(key="icon", rect=[30, 60, 4, 4], expect="white A", max_mae=5),
        ])

    def review(self):
        return dict(snapshot=check(self.spec, "native.png")["snapshot"],
                    decisions={r["key"]: dict(status="match", note=r["expect"])
                               for r in self.spec["regions"]})

    def test_missing_small_icon_blocks_positive_review(self):
        Image.new("RGBA", (64, 64), "navy").save("native.png")
        report = check(self.spec, "native.png", self.review())
        self.assertFalse(report["passed"])
        self.assertEqual(report["regions"][2]["status"], "over_limit")

    def test_missing_footer_fails(self):
        self.spec["regions"].pop(1)
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            check(self.spec, "native.png")

    def test_semantic_review_is_required(self):
        review = self.review()
        self.assertTrue(check(self.spec, "native.png", review)["passed"])
        review["decisions"].pop("icon")
        self.assertFalse(check(self.spec, "native.png", review)["passed"])
        review["decisions"]["icon"] = dict(status="mismatch", note="wrong key")
        self.assertFalse(check(self.spec, "native.png", review)["passed"])

    def test_stale_review(self):
        review = self.review()
        self.spec["regions"][0]["expect"] = "different title"
        with self.assertRaisesRegex(ValueError, "Stale"):
            check(self.spec, "native.png", review)
        self.spec["regions"][0]["expect"] = "panel"
        Image.new("RGBA", (64, 64), "blue").save("native.png")
        with self.assertRaisesRegex(ValueError, "Stale"):
            check(self.spec, "native.png", review)

    def test_changed_reference_and_size(self):
        Image.new("RGBA", (64, 63)).save("native.png")
        with self.assertRaisesRegex(ValueError, "dimensions"):
            check(self.spec, "native.png")
        Image.new("RGBA", (64, 64)).save("ref.png")
        with self.assertRaisesRegex(ValueError, "Original"):
            check(self.spec, "native.png")

    def test_transparent_icon_fails(self):
        with Image.open("native.png") as image:
            image.paste((255, 255, 255, 0), (30, 60, 34, 64))
            image.save("alpha.png")
        self.assertEqual(check(self.spec, "alpha.png")["regions"][2]["status"], "over_limit")
