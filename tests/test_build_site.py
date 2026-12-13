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

import hashlib
import json
import re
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
            # Cache-busted URL: hash must match the source file, so a
            # replaced render at the same filename cannot serve stale.
            digest = hashlib.sha256(
                (REPO_ROOT / model["image"]).read_bytes()
            ).hexdigest()[:8]
            self.assertIn(f"assets/{copied.name}?v={digest}", self.page)
            self.assertIn(model["image_alt"], self.page)
        self.assertIn('width="960" height="720"', self.page)
        self.assertIn('width="1200" height="900"', self.page)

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
                    pattern = (
                        r'href="stls/' + re.escape(output["file"])
                        + r'\?v=[0-9a-f]{8}"'
                    )
                    self.assertRegex(self.page, pattern)
                    self.assertIn(
                        f'data-stl="stls/{output["file"]}?v=', self.page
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

    def test_theme_picker_markup(self):
        # Standard form: icon button (no visible text), labelled
        # menu, Auto checked by default, stored mode applied
        # pre-paint. Present on catalog, About, and 404 alike.
        for name in ("index.html", "about.html", "404.html"):
            page = (self.out_dir / name).read_text(encoding="utf-8")
            self.assertIn("data-theme-picker-button", page, name)
            self.assertIn('aria-haspopup="menu"', page, name)
            self.assertIn('data-theme-option="light"', page, name)
            self.assertIn('data-theme-option="dark"', page, name)
            self.assertIn(
                'aria-checked="true" data-theme-option="auto"',
                page, name)
            self.assertIn("openscad-toolkit-theme-mode", page, name)
            self.assertIn('data-theme-mode="auto"', page, name)
            # Pre-paint script must run before the stylesheet.
            self.assertLess(
                page.index("openscad-toolkit-theme-mode"),
                page.index("<style>"), name)

    def test_site_chrome(self):
        for marker in (
            'class="skip-link" href="#main"',
            '<main id="main">',
            'rel="icon" href="favicon.svg?v=',
            'property="og:title"',
            'rel="canonical"',
            'name="theme-color"',
            'role="status" aria-live="polite"',
            "scrollbar-gutter: stable",
            ":focus-visible",
            'tabindex="0" role="img"',
            "pinch",
        ):
            self.assertIn(marker, self.page, marker)
        for name in ("404.html", "robots.txt", "sitemap.xml",
                     "favicon.svg"):
            self.assertTrue((self.out_dir / name).is_file(), name)
        robots = (self.out_dir / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("sitemap.xml", robots)
        sitemap = (self.out_dir / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("about.html", sitemap)

    def test_about_status_sentence_is_generated(self):
        about = (self.out_dir / "about.html").read_text(encoding="utf-8")
        self.assertNotIn("original ZenDrive box body", about)
        self.assertIn("First-layer test", about)
        untested = sum(
            1 for model in self.models
            if model["status"] == "render-verified")
        self.assertIn(f"{untested} of the {len(self.models)}", about)

    def test_downloads_note_matches_build(self):
        # The notes sentence must not claim downloads that a local
        # build without rendered STLs does not have.
        copied = {path.name for path in self.out_dir.rglob("*.stl")}
        total = sum(len(model["outputs"]) for model in self.models)
        if len(copied) == total:
            self.assertIn("Each output above has a 3D view", self.page)
        elif copied:
            self.assertIn("have a 3D view", self.page)
        else:
            self.assertIn("no STL downloads", self.page)

    def test_build_cleans_output_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "_site"
            build_site.build(out_dir)
            stale = out_dir / "assets" / "stale-removed-model.png"
            stale.write_bytes(b"stale")
            build_site.build(out_dir)
            self.assertFalse(stale.exists())
            with self.assertRaises(ValueError):
                build_site.build(REPO_ROOT)

    def test_theme_contrast_aa(self):
        # Computed WCAG AA for the text-bearing token pairs in both
        # themes, parsed from the shipped CSS so a token edit that
        # drops below 4.5:1 fails here.
        def tokens(selector):
            block = re.search(
                re.escape(selector) + r" \{([^}]*)\}", build_site.CSS)
            return dict(re.findall(r"(--[a-z-]+): (#[0-9a-f]{6});",
                                   block.group(1)))

        def luminance(hex_color):
            channels = [int(hex_color[i:i + 2], 16) / 255
                        for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928
                      else ((c + 0.055) / 1.055) ** 2.4
                      for c in channels]
            return (0.2126 * linear[0] + 0.7152 * linear[1]
                    + 0.0722 * linear[2])

        def ratio(fg, bg):
            lo, hi = sorted((luminance(fg), luminance(bg)))
            return (hi + 0.05) / (lo + 0.05)

        pairs = [
            ("--text", "--bg"), ("--text", "--surface"),
            ("--muted", "--bg"), ("--muted", "--surface"),
            ("--accent", "--bg"), ("--accent", "--surface"),
            ("--accent", "--code-bg"),
            ("--warn-text", "--warn-bg"), ("--bg", "--accent"),
        ]
        for selector in (':root, :root[data-theme="light"]',
                         ':root[data-theme="dark"]'):
            theme = tokens(selector)
            for fg, bg in pairs:
                self.assertGreaterEqual(
                    ratio(theme[fg], theme[bg]), 4.5,
                    f"{selector} {fg} on {bg}")


if __name__ == "__main__":
    unittest.main()
