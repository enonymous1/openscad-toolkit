"""Tests for models.json, the single render list.

The export scripts render exactly what models.json lists, and
scripts/check_stl.py verifies exactly what its EXPECTED table lists.
These tests are the drift guard between the two: if a model is added
to one and not the other, or a manifest source is renamed without
updating the manifest, this suite fails before any rendering happens.
No OpenSCAD needed, so this runs anywhere CI runs.

Run from the repo root: python3 -m unittest discover tests -v
"""

import json
import struct
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_site  # noqa: E402
import check_stl  # noqa: E402


def load_manifest():
    with (REPO_ROOT / "models.json").open(encoding="utf-8") as f:
        return json.load(f)


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.manifest = load_manifest()
        self.models = self.manifest["models"]
        self.files = [
            output["file"]
            for model in self.models
            for output in model["outputs"]
        ]

    def test_manifest_is_nonempty(self):
        self.assertTrue(self.models, "models.json lists no models")
        self.assertTrue(self.files, "models.json lists no outputs")

    def test_output_files_are_unique(self):
        self.assertEqual(
            len(self.files),
            len(set(self.files)),
            f"duplicate output files in models.json: {self.files}",
        )

    def test_sources_exist(self):
        for model in self.models:
            source = REPO_ROOT / model["source"]
            self.assertTrue(
                source.is_file(), f"manifest source missing: {model['source']}"
            )

    def test_defines_are_part_selectors(self):
        for model in self.models:
            for output in model["outputs"]:
                define = output.get("define", "")
                self.assertTrue(
                    define == "" or define.startswith('part_to_render="'),
                    f"unexpected define in models.json: {define!r}",
                )

    def test_categories_and_statuses_are_closed_vocabularies(self):
        # A category typo must fail here, not silently create a new
        # chip on the catalog; same for status.
        for model in self.models:
            self.assertIn(model["category"], build_site.CATEGORIES,
                          model["name"])
            self.assertIn(model["status"], build_site.STATUSES,
                          model["name"])

    def test_status_and_warning_agree(self):
        # The warning field used to double as the not-test-printed
        # flag, which let prose drift. Status is explicit now:
        # render-verified requires the warning, the other statuses
        # forbid it.
        for model in self.models:
            if model["status"] == "render-verified":
                self.assertTrue(model.get("warning"), model["name"])
            else:
                self.assertNotIn("warning", model, model["name"])

    def test_names_and_image_basenames_are_unique(self):
        # Card images copy into the site keyed by basename; a
        # collision would silently overwrite another model's image.
        names = [model["name"] for model in self.models]
        self.assertEqual(len(names), len(set(names)))
        basenames = [Path(model["image"]).name for model in self.models]
        self.assertEqual(len(basenames), len(set(basenames)))

    def test_card_images_are_house_size(self):
        # 960x720 is the catalog card render size; the site emits
        # width/height attributes that assume it.
        for model in self.models:
            data = (REPO_ROOT / model["image"]).read_bytes()[:24]
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n",
                             model["image"])
            width, height = struct.unpack(">II", data[16:24])
            # The ZenDrive card reuses the 1200x900 hero render;
            # every other card image is 960x720. Both are 4:3, which
            # is what the emitted width/height attributes assume.
            self.assertIn((width, height), ((960, 720), (1200, 900)),
                          model["image"])

    def test_readme_counts_match_manifest(self):
        # README counts are hand-typed; guard the two numbers that
        # move when a model is added.
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        def word(n):
            ones = ["", "one", "two", "three", "four", "five", "six",
                    "seven", "eight", "nine", "ten", "eleven", "twelve",
                    "thirteen", "fourteen", "fifteen", "sixteen",
                    "seventeen", "eighteen", "nineteen"]
            tens = ["", "", "twenty", "thirty", "forty", "fifty"]
            if n < 20:
                return ones[n]
            return tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "")

        self.assertIn(f"{word(len(self.models)).capitalize()} models",
                      readme)
        self.assertIn(f"{word(len(self.files))} `PASS` lines", readme)
        table_rows = [
            line for line in readme.splitlines()
            if line.startswith("| ") and ".scad`" in line
        ]
        self.assertEqual(len(table_rows), len(self.models))

    def test_manifest_matches_checker_expected(self):
        self.assertEqual(
            set(self.files),
            set(check_stl.EXPECTED),
            "models.json outputs and check_stl.EXPECTED disagree; "
            "add the model to both or to neither",
        )


if __name__ == "__main__":
    unittest.main()
