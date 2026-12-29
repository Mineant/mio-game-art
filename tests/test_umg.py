"""Exercise the offline UMG layout contract without requiring an Unreal install."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CLI = Path(__file__).resolve().parents[1] / "ui/adapters/unreal-umg/adapter.py"
SPEC = importlib.util.spec_from_file_location("umg", CLI)
umg = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(umg)


def node(path, x, y, kind="image"):
    return dict(id=path, parent=path.rsplit("/", 1)[0], box=[x, y, 25, 40], kind=kind)


def layout():
    return dict(
        size=[800, 600],
        nodes=[
            node("/Bag", 100, 200, "group"),
            node("/Bag/Icon", 103.5, 207),
            node("/Gear", 400, 100, "group"),
            node("/Gear/Icon", 401, 102),
        ],
    )


class UnrealLayout(unittest.TestCase):
    def test_local_coordinates_and_unique_widget_names(self):
        rows = umg.validate(layout())
        self.assertEqual(rows[1]["local"], [3.5, 7, 25, 40])
        self.assertEqual(rows[3]["local"], [1, 2, 25, 40])
        self.assertNotEqual(rows[1]["name"], rows[3]["name"])

    def test_invalid_hierarchy_or_geometry(self):
        for invalid in [
            node("/bag_Icon", 1, 2),
            node("/Bag/Icon/Label", 1, 1),
            node("/Other/Icon", 2, 2),
            node("/X", float("inf"), 2),
            node("/X", 1, 2, "grid"),
        ]:
            with self.subTest(node=invalid), self.assertRaises(ValueError):
                plan = layout()
                plan["nodes"].append(invalid)
                umg.validate(plan)

    def test_install_and_stale_plan(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            project = folder / "Game.uproject"
            project.write_text('{"EngineAssociation":"5.9"}')

            def run(op):
                return subprocess.run(
                    [sys.executable, str(CLI), op, str(project)],
                    text=True,
                    capture_output=True,
                )

            self.assertEqual(run("install").returncode, 0)
            self.assertTrue((folder / "Plugins/MioUMG/MioUMG.uplugin").exists())
            self.assertNotEqual(run("install").returncode, 0)
            source = folder / "SourceArt/plan.json"
            source.parent.mkdir()
            source.write_text(json.dumps(layout()))
            self.assertEqual(run("plan").returncode, 0)
            source.write_text(json.dumps(layout(), indent=2))
            self.assertIn("Stale plan", run("apply").stderr)
            self.assertFalse((folder / "Content").exists())
