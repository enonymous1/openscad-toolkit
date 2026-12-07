"""Tests for scripts/build_site.py, the Pages catalog generator.

The site is generated from models.json plus check_stl.EXPECTED, so
these tests are the drift guard for the front-end: every model in
the manifest must appear with its checker-verified dimensions, its
image must be copied, the unverified-lid warning must be present,
and STL downloads/viewer buttons appear exactly for the STLs
rendered at build time, with untested warnings carried along.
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

    def test_stl_downloads_match_rendered_stls(self):
        # Downloads and viewer buttons exist exactly for STLs that
        # were rendered at build time and copied into the site.
        copied = {path.name for path in self.out_dir.rglob("*.stl")}
        for model in self.models:
            for output in model["outputs"]:
                if output["file"] in copied:
                    self.assertIn(f'href="stls/{output["file"]}"', self.page)
                    self.assertIn(
                        f'data-stl="stls/{output["file"]}"', self.page
                    )
                else:
                    self.assertNotIn(f'stls/{output["file"]}', self.page)
        self.assertIn('id="viewer"', self.page)
        self.assertIn("Not test-printed yet", self.page)

    def test_categories_and_chips(self):
        for model in self.models:
            self.assertIn(f'data-category="{model["category"]}"', self.page)
        for category in {model["category"] for model in self.models}:
            self.assertIn(f'class="chip" data-category="{category}"', self.page)
        self.assertIn('class="chip" data-category="All"', self.page)

    def test_about_page(self):
        about = self.out_dir / "about.html"
        self.assertTrue(about.is_file())
        text = about.read_text(encoding="utf-8")
        self.assertIn("What OpenSCAD is", text)
        self.assertIn("Render and verify", text)
        self.assertIn('href="index.html"', text)
        self.assertIn('href="about.html"', self.page)

    def test_system_aware_theming(self):
        self.assertIn('<meta name="color-scheme" content="light dark">', self.page)
        self.assertIn("prefers-color-scheme: dark", self.page)


if __name__ == "__main__":
    unittest.main()
