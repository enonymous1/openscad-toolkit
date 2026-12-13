"""Tests for screenshots/manifest.json, the catalog capture set.

The screenshots went stale once already (v2.12.1 shots showing 15
models in a 20-model catalog) because nothing in the repo noticed.
This guard ties every manifest entry to a real file with the
recorded dimensions, and requires the standard set: catalog
desktop/mobile x dark/light, plus viewer and About desktop pairs.
It cannot prove the shots are current — recapture after visible
catalog changes (see screenshots/README.md) — but a missing,
renamed, or wrong-sized shot fails here instead of in the README.

Run from the repo root: python3 -m unittest discover tests -v
"""

import json
import struct
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SHOTS_DIR = REPO_ROOT / "screenshots"

REQUIRED = {
    "catalog-desktop-dark.png",
    "catalog-desktop-light.png",
    "catalog-mobile-dark.png",
    "catalog-mobile-light.png",
    "viewer-desktop-dark.png",
    "viewer-desktop-light.png",
    "about-desktop-dark.png",
    "about-desktop-light.png",
}


def png_size(path):
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError(f"not a PNG: {path}")
    return struct.unpack(">II", data[16:24])


class ScreenshotsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SHOTS_DIR / "manifest.json").open(encoding="utf-8") as f:
            cls.manifest = json.load(f)
        cls.shots = cls.manifest["shots"]

    def test_standard_set_present(self):
        files = {shot["file"] for shot in self.shots}
        self.assertTrue(
            REQUIRED <= files,
            f"missing standard shots: {sorted(REQUIRED - files)}",
        )

    def test_manifest_entries_match_files(self):
        for shot in self.shots:
            path = SHOTS_DIR / shot["file"]
            self.assertTrue(path.is_file(), f"missing shot: {shot['file']}")
            self.assertEqual(
                png_size(path),
                (shot["width"], shot["height"]),
                shot["file"],
            )
            self.assertIn(shot["theme"], ("dark", "light"))
            self.assertIn(shot["page"], ("index.html", "about.html"))

    def test_no_unlisted_screenshots(self):
        listed = {shot["file"] for shot in self.shots}
        on_disk = {path.name for path in SHOTS_DIR.glob("*.png")}
        self.assertEqual(
            on_disk,
            listed,
            "screenshots on disk and manifest disagree; recapture "
            "and update screenshots/manifest.json together",
        )

    def test_readme_references_every_shot(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for shot in self.shots:
            self.assertIn(
                f"screenshots/{shot['file']}",
                readme,
                f"README does not reference {shot['file']}",
            )


if __name__ == "__main__":
    unittest.main()
