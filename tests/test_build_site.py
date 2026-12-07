"""Tests for scripts/build_site.py, the Pages catalog generator.

The site is generated from models.json plus check_stl.EXPECTED, so
these tests are the drift guard for the front-end: every model in
the manifest must appear with its checker-verified dimensions, its
image must be copied, the unverified-lid warning must be present,
and no STL download may sneak in before the lid is test-printed.
No OpenSCAD needed.

Run from the repo root: python3 -m unittest discover tests -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_site  # noqa: E402
import check_stl  # noqa: E402


class BuildSiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls.tmp.name) / "_site"
        cls.index = build_site.build(cls.out_dir)
        cls.page = cls.index.read_text(encoding="utf-8")
        with (REPO_ROOT / "models.json").open(encoding="utf-8") as f:
            cls.models = json.load(f)["models"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_model_appears_with_its_outputs(self):
        for model in self.models:
            self.assertIn(model["name"], self.page)
            self.assertIn(model["source"], self.page)
            for output in model["outputs"]:
                self.assertIn(output["file"], self.page)
                self.assertIn(build_site.dimensions(output["file"]), self.page)

    def test_dimensions_come_from_checker_table(self):
        # The tower is 30.8 mm deep because its labels protrude
        # 0.8 mm past the 30 mm block (bbox y -15.8..15.0); the site
        # must show the checked size, not the nominal one. (The
        # README table said 31.6 until 2.1.0 generated this number
        # from the checker and exposed the arithmetic error.)
        self.assertEqual(
            build_site.dimensions("temperature_tower.stl"), "30 × 30.8 × 70 mm"
        )
        self.assertEqual(
            set(check_stl.EXPECTED),
            {
                output["file"]
                for model in self.models
                for output in model["outputs"]
            },
        )

    def test_images_are_copied(self):
        for model in self.models:
            copied = self.out_dir / "assets" / Path(model["image"]).name
            self.assertTrue(copied.is_file(), f"image not copied: {copied}")
            self.assertIn(f"assets/{copied.name}", self.page)
            self.assertIn(model["image_alt"], self.page)

    def test_unverified_lid_warning_is_present(self):
        self.assertIn("Not test-printed yet", self.page)
        self.assertIn("Print the lid first", self.page)

    def test_no_stl_downloads(self):
        # STL filenames appear in the tables, but nothing may link
        # to one: STLs are not published until the lid test print.
        self.assertNotIn('href="assets/', self.page)
        self.assertNotIn('.stl"', self.page)
        self.assertEqual(list(self.out_dir.rglob("*.stl")), [])

    def test_system_aware_theming(self):
        self.assertIn('<meta name="color-scheme" content="light dark">', self.page)
        self.assertIn("prefers-color-scheme: dark", self.page)


if __name__ == "__main__":
    unittest.main()
