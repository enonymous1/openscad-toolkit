# Screenshots

Real captures of the generated catalog site, not mockups. The
standard set is eight shots: catalog desktop/mobile x dark/light,
plus viewer and About desktop pairs. `manifest.json` records each
shot's file, dimensions, theme, page, and the version/capture time
of the set; `tests/test_screenshots.py` guards the manifest
against the files on disk and the README references.

- `catalog-desktop-dark.png` / `catalog-desktop-light.png` —
  catalog home at 1440 × 900: hero, filter, category chips, cards.
- `catalog-mobile-dark.png` / `catalog-mobile-light.png` —
  catalog home at 390 × 844.
- `viewer-desktop-dark.png` / `viewer-desktop-light.png` — the
  in-page 3D viewer (infinity cube), with its not-test-printed
  note and STL download.
- `about-desktop-dark.png` / `about-desktop-light.png` — the
  About page.

Model preview renders live in `docs/assets/` instead; this
directory is only for captures of the site itself.

## Recapturing

Recapture after any visible catalog change (and when models are
added — the shots went stale at 15 models once already):

1. Render the STLs: `./scripts/export_stl.sh`
2. Build the site: `python3 scripts/build_site.py --out-dir _site`
3. Serve `_site/` locally and capture the eight views above in
   headless Chromium, setting the theme through the picker's
   stored mode (`openscad-toolkit-theme-mode` in localStorage)
   with the matching OS color scheme, so each shot proves the
   picker path rather than only the media query.
4. Update `manifest.json` (version, capture time, dimensions)
   in the same commit, and check every shot visually: correct
   theme, no blank viewer canvas, no stretched hero.
