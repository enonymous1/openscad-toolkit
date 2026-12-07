# Screenshots

Real captures of the generated catalog site (dark theme,
1280 × 900, headless Chromium), not mockups:

- `catalog.png` — catalog home: hero, filter, category chips.
- `viewer.png` — the in-page 3D viewer (infinity cube), with
  the not-test-printed note and STL download.
- `about.png` — the About page.

Model preview renders live in `docs/assets/` instead; this
directory is only for captures of the site itself. Re-capture
after front-end changes: render the STLs
(`./scripts/export_stl.sh`), build the site
(`python3 scripts/build_site.py --out-dir _site`), serve
`_site/`, and screenshot the three views above.
