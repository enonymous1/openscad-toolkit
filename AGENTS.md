# AGENTS.md

Parametric OpenSCAD models, calibration prints, and
render-and-verify tooling for the Bambu Lab P1S (256 mm cube,
millimeters everywhere). A collection of models plus tooling,
not a reusable module library. `models.json` is the single
source of truth for what renders.

## Commands

- Install: nothing to install; OpenSCAD 2021.01+, Python 3.9+
  (standard library only), Liberation Sans Bold for the
  ZenDrive lid engraving.
- Render all + verify: `./scripts/export_stl.sh` (Windows:
  `.\scripts\export_stl.ps1`), then
  `python3 scripts/check_stl.py openscad_scripts/stls`.
- Test: `python3 -m unittest discover tests -v`
- Lint: `ruff check --no-cache scripts/ tests/` (CI pins
  `ruff==0.17.6`; config and the Python 3.9 floor live in
  `pyproject.toml`).
- Site: `python3 scripts/build_site.py --out-dir _site`

Done means, in order: manifest JSON valid, unit tests,
ruff, full render with every `PASS` line, profile JSON
valid, site build — reported with real numbers. Never claim
a gate passed without running it.

## Boundaries

Always:
- Adding a model touches the seven places in README
  "Adding a model" (`.scad`, card render + capture command,
  `models.json`, `EXPECTED` in `scripts/check_stl.py`,
  README table/counts, docs/printing-notes.md bullet, CHANGELOG).
  Category and status are closed vocabularies;
  `render-verified` requires the not-test-printed warning.
- State fit honesty per model: render-verified is not
  test-printed, and nominal/unverified dimensions say so in
  the `.scad` header, the manifest warning, and the README.
  Name the test print that would settle an unproven fit.
- Import `openscad_scripts/lib/` with `use`, never
  `include`; assert each part against the build plate.
- Bump `pyproject.toml` version and the CHANGELOG together;
  tags are the version of record.

Ask first:
- Adding a dependency (tooling is standard-library only),
  raising the Python 3.9 floor, changing the manifest schema
  or the closed category/status vocabularies.

Never:
- Commit generated STLs, PDFs, `.gcode`, or `.3mf` files
  (CI fails on tracked artifacts); STLs land in
  `openscad_scripts/stls/` at render/deploy time.
- Weaken bounding-box expectations, manifest guards, or
  count tests to go green; fix the model or the script.
- Add render calls to the export scripts — they render
  exactly what `models.json` lists.

## Further context

- `README.md` — model table with checker-verified sizes,
  deployment/tag flow; keep truthful when behavior changes.
- `docs/printing-notes.md`: per-model printing guidance; add a
  bullet there for every new model.
- `docs/assets/README.md` — read before capturing or
  recapturing a catalog card render.
- `docs/workflows.md` — read before touching
  `.github/workflows/` (validate/build/deploy split).
- `screenshots/README.md` — read before recapturing catalog
  screenshots.
