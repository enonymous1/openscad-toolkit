# openscad-toolkit

[![CI](https://github.com/enonymous1/openscad-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/enonymous1/openscad-toolkit/actions/workflows/ci.yml)
[![Pages](https://github.com/enonymous1/openscad-toolkit/actions/workflows/pages.yml/badge.svg)](https://github.com/enonymous1/openscad-toolkit/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Description

Parametric OpenSCAD models, calibration prints, and render-and-verify
tooling for the Bambu Lab P1S. Everything is designed in millimeters.
Twenty-two models in five groups:

- **Calibration** — a 20 mm cube, a temperature tower, a
  tolerance test, and a five-pad first-layer test.
- **Storage** — a sliding-lid box for the ASUS ZenDrive U9M, a
  sorting tray for sleeved trading cards, a stackable figure
  storage box, a CD/DVD spindle box (mini preset included), a
  mason jar lid dispenser, a stackable mini CD plate, a
  freestanding paper cup dispenser, a modular desktop dock
  tray for the HTC VIVE XR Elite with both controllers, and a
  shallow gift tag box with snap lid and debossed text in four
  size presets.
- **Everyday carry** — a business card phone stand, a snapping
  money box, two credit card wallets (3-card grip and 10-card
  push), and an envelope bill case.
- **Fidget** — a print-in-place infinity cube and a toy
  track connector.
- **Workshop** — a parts soak tube for solvent cleaning and
  a parametric honeycomb wall panel with hooks.

Plus a Bambu P1S quick reference, a starter print profile (as a
mapping reference, not an importable file), and export scripts
that render every model to STL and verify the result. This is a
collection of models plus tooling — not a library of reusable
OpenSCAD modules, despite the "toolkit" name.

![Six models from the catalog: infinity cube, figure box, gift tag box, card tray, CD box, and money box](docs/assets/hero-collage.png)

Browse the models in the generated catalog site:
[enonymous1.github.io/openscad-toolkit](https://enonymous1.github.io/openscad-toolkit/)
— one card per model with its preview render, checker-verified
sizes, a 3D view, and an STL download, generated from
`models.json` so it cannot drift from the models. Models that
have not been test-printed say so on their card; print the test
piece first. An About page covers the background and workflow.

![Catalog site, dark theme: hero render, filter, and category chips](screenshots/catalog-desktop-dark.png)

![In-page 3D viewer showing the infinity cube, with its not-test-printed note and STL download](screenshots/viewer-desktop-dark.png)

The catalog has a Light/Dark/Auto theme picker (Auto follows your
system). Full capture set, from the locally built site with real
renders — see `screenshots/manifest.json` for capture metadata:

| View | Dark | Light |
| --- | --- | --- |
| Catalog, desktop | [catalog-desktop-dark.png](screenshots/catalog-desktop-dark.png) | [catalog-desktop-light.png](screenshots/catalog-desktop-light.png) |
| Catalog, mobile | [catalog-mobile-dark.png](screenshots/catalog-mobile-dark.png) | [catalog-mobile-light.png](screenshots/catalog-mobile-light.png) |
| 3D viewer, desktop | [viewer-desktop-dark.png](screenshots/viewer-desktop-dark.png) | [viewer-desktop-light.png](screenshots/viewer-desktop-light.png) |
| About, desktop | [about-desktop-dark.png](screenshots/about-desktop-dark.png) | [about-desktop-light.png](screenshots/about-desktop-light.png) |

## Prerequisites

- [OpenSCAD](https://openscad.org/downloads.html) 2021.01 or newer
  (the export scripts, the Customizer comments, and the `assert`
  checks all target this version).
- Liberation Sans Bold, for the ZenDrive lid engraving. OpenSCAD
  substitutes a fallback font if it is missing, which changes the
  engraving width without changing the bounding box. A local render
  will not fail — the engraving will just look different — but CI
  installs the real font and fails if fontconfig cannot see it, so
  the checked geometry always uses the intended letterforms.
- Python 3.9 or newer (standard library only). On Linux/macOS the
  export script also uses it to read `models.json`, so it is required
  there; on Windows the export script reads the manifest natively,
  but Python is still required for the verification step
  (`scripts/check_stl.py`) unless you pass `-SkipCheck` /
  `--skip-check` to render unverified STLs on purpose.
- PowerShell 5.1 or newer (Windows only, for `export_stl.ps1`).
- Git, to clone the repository.

## Installation

There is nothing to build or install — this repository is source
files plus scripts. Clone it, install OpenSCAD, and render:

```sh
git clone https://github.com/enonymous1/openscad-toolkit.git
cd openscad-toolkit
```

Get OpenSCAD from [openscad.org/downloads.html](https://openscad.org/downloads.html)
(the installer for Windows/macOS, or your distribution's package on
Linux; for example `sudo apt-get install openscad` on Ubuntu).

Verify your setup by rendering everything. On Windows (PowerShell,
from the repo root):

```powershell
.\scripts\export_stl.ps1
```

On Linux / macOS:

```sh
./scripts/export_stl.sh
```

A successful run ends with forty-one `PASS` lines, one per STL. Generated
STLs land in `openscad_scripts/stls/` and are not committed.

## Models

![Calibration models: 20 mm cube, temperature tower, tolerance plate with pin strip, and five-pad first-layer test](docs/assets/calibration-quartet.png)

Sizes below are checker-verified bounding boxes (what
`scripts/check_stl.py` enforces), not nominal model sizes — labels
and pins stick out past the nominal dimensions, and the difference
is stated in each row.

| Model | File | Rendered bounding box |
| --- | --- | --- |
| Calibration cube, 20 × 20 × 20 mm | `openscad_scripts/examples/calibration_cube.scad` | 20 × 20 × 20 mm |
| Temperature tower, 190–220 °C sections with embossed labels | `openscad_scripts/examples/temperature_tower.scad` | 30 × 30.8 × 70 mm (30.8 mm deep: the front labels protrude 0.8 mm past the 30 mm block) |
| Tolerance test: hole plate + pin strip, clearances −0.2 to +0.4 mm | `openscad_scripts/examples/tolerance_test.scad` | Plate 120 × 30 × 6.6 mm (labels rise 0.6 mm above the 6 mm plate); strip 120 × 16 × 9 mm overall (3 mm strip + 6 mm pins) |
| First-layer test: five single-layer pads, center + four quadrants | `openscad_scripts/examples/first_layer_test.scad` | 184 × 184 × 0.2 mm at the defaults (24 mm pads, quadrant centers at ±80 mm); plate size, pad size/height, and edge inset are Customizer parameters. Test-printed on a P1S |
| ASUS ZenDrive U9M storage box with sliding lid | `openscad_scripts/zendrive_u9m_box/zendrive_u9m_box.scad` | Box 150.5 × 175.0 × 21.4 mm; lid 150.5 × 171.6 × 4 mm (including the grip) |
| Trading-card photo and sorting tray, 3 × 2 grid, up to double-sleeved (MTG-sized) | `openscad_scripts/card_tray/card_tray.scad` | Tray 224 × 201 × 4.7 mm and one-cell coupon 78 × 103 × 4.7 mm at the defaults; grid, borders, slot size, and the alignment pads, thumb scoop, floor ribs, and cell numbers are Customizer parameters |
| Stackable figure storage box with snap lid, 3 × 2 grid | `openscad_scripts/figure_box/figure_box.scad` | Box 203 × 138.8 × 80 mm (depth includes snap tabs); lid 207.6 × 141 × 24.4 mm; grid, cell size, and fit are Customizer parameters |
| CD/DVD spindle box, 25 discs (mini preset available) | `openscad_scripts/cd_box/cd_box.scad` | Box Ø127.8 × 39.6 mm; lid Ø134.6 × 37.6 mm (diameter includes grip ribs); `disc_size` selector for standard/mini/custom, capacity and fit are Customizer parameters |
| Mason jar lid dispenser, regular mouth | `openscad_scripts/jar_lid_dispenser/jar_lid_dispenser.scad` | Ø87.3 × 100 mm at the defaults (footprint is the base flange); lid size, tower height, and detent are Customizer parameters |
| Stackable mini CD plate, 2 × 2 | `openscad_scripts/mini_cd_plate/mini_cd_plate.scad` | 178 × 178 × 8 mm at the defaults; disc size, grid, and stack pitch are Customizer parameters |
| Business card phone stand | `openscad_scripts/phone_stand_card/phone_stand_card.scad` | 85 × 54 × 1.6 mm at the defaults; leg size and viewing angle are Customizer parameters |
| Snapping money box | `openscad_scripts/money_box/money_box.scad` | 161.2 × 71.2 × 17.6 mm box at the defaults; bill size, height, and snap are Customizer parameters |
| Credit card wallet, 3 cards | `openscad_scripts/card_wallet/card_wallet.scad` | 90.2 × 58.6 × 6.7 mm at the defaults; card count and grip are Customizer parameters |
| Push wallet, 10 cards | `openscad_scripts/push_wallet/push_wallet.scad` | 92.8 × 13 × 58 mm at the defaults; card count, spring, and lip are Customizer parameters |
| Envelope bill case, 50 bills | `openscad_scripts/envelope_case/envelope_case.scad` | 162 × 72 × 19 mm body at the defaults; bill count and cap depth are Customizer parameters |
| Parts soak tube | `openscad_scripts/soak_tube/soak_tube.scad` | Tube Ø77 × 230 mm at the defaults (footprint is the flared base; inner Ø44); lid Ø60.6 × 18 mm; part diameter/length and clearance are Customizer parameters |
| Honeycomb wall panel | `openscad_scripts/honeycomb_panel/honeycomb_panel.scad` | Panel 200 × 200 × 10 mm at the defaults; hook Ø31 × 53 mm; panel size, cell size, and hook reach are Customizer parameters. Generic system, not HSW-compatible |
| Paper cup dispenser, freestanding | `openscad_scripts/cup_dispenser/cup_dispenser.scad` | Tube Ø98.8 × 230 mm at the defaults (footprint is the resting flange); stand Ø120 × 127 mm; cup lip diameter and tube height are Customizer parameters |
| Toy track connector | `openscad_scripts/track_connector/track_connector.scad` | 52 × 30 × 3.1 mm at the defaults (height includes locking ridges); dimensions nominal and unverified, tab width/thickness are Customizer parameters |
| Infinity cube fidget | `openscad_scripts/infinity_cube/infinity_cube.scad` | 40.6 mm cubelets block at the defaults (43.4 mm over hinge barrels); cubelet size and hinge clearance are Customizer parameters |
| VIVE XR Elite desktop dock tray | `openscad_scripts/vive_xr_elite_dock/vive_xr_elite_dock.scad` | Base 212 × 246 × 28.1 mm; wing 100 × 196 × 21 mm (width includes joinery tabs, print two); fit coupon 200 × 128 × 28.1 mm; dimensions nominal and unverified, headset/controller sizes and joinery fit are Customizer parameters |
| Gift tag box with snap lid and debossed text, four size presets | `openscad_scripts/gift_tag_box/gift_tag_box.scad` | A slim box 102 × 42 × 8.8 mm, B long 116 × 50 × 12.8 mm, C square-ish 106 × 82 × 10.8 mm, D large 128 × 66 × 16.8 mm, each lid the same footprint × 4.4 mm (plate plus plug tabs); contents size, outer size, pocket rails, notch, scoop, and both text pairs are Customizer parameters |

Also included: a Bambu P1S quick reference and OpenSCAD best
practices (`printer_information/bambu_p1s.md`), and a starter print
profile as a mapping reference (`profiles/bambu_p1s_profile.sample.json`,
not an importable Bambu Studio file — see `profiles/README.md`).

## Local Development

### Rendering one model

To open a model in the OpenSCAD GUI, open the `.scad` file and press
F6 to render (F5 is preview only and uses approximations — always
render before exporting). The ZenDrive file's `part_to_render`
Customizer selects Box, Lid, Both, or Assembled; the tolerance test's
selects Plate, Pins, or Both. From the command line, select a part
with `-D`, for example:

```sh
openscad --render --export-format binstl -D 'part_to_render="Box"' \
  -o zendrive_u9m_box-box.stl \
  openscad_scripts/zendrive_u9m_box/zendrive_u9m_box.scad
```

The export scripts render the ZenDrive box and lid as separate files
(the `Both` and `Assembled` views are previews only: a single STL
holding two separate solids is confusing to slice), then run
`scripts/check_stl.py`, which checks each STL's bounding box against
the table above and that its mesh is closed (every edge shared by
exactly two triangles — what a slicer needs).

To run the checker on its own, after a render:

```sh
python3 scripts/check_stl.py openscad_scripts/stls
```

### How the pipeline fits together

```mermaid
flowchart LR
    M["models.json\n(render manifest)"] --> B["export_stl.ps1 / .sh"]
    A[".scad models"] --> B
    B --> C["STL files\n(openscad_scripts/stls/, gitignored)"]
    C --> D["check_stl.py\n(bounding box + closed mesh)"]
    M --> D
    D --> E["CI (GitHub Actions)\nrenders + checks every model"]
```

### Adding a model

Adding a model touches seven places:

1. Add the `.scad` file under `openscad_scripts/`.
2. Render its 960 × 720 card image into `docs/assets/` and record
   the capture command in `docs/assets/README.md`.
3. Add an entry to `models.json` (name, category, status, summary,
   source, preview image, plus one output per STL, with a `define`
   part selector where the model has parts). Category and status
   are closed vocabularies; `render-verified` status requires the
   not-test-printed warning, the other statuses forbid it. Both
   export scripts render exactly what the manifest lists — do not
   add render calls to the scripts — and the catalog site
   generates its card from the same entry.
4. Add its expected bounding box to `EXPECTED` in
   `scripts/check_stl.py`. The checker and the manifest test fail
   loudly if the manifest and `EXPECTED` disagree.
5. Add a row to the Models table above, with the checker-verified
   bounding box (render first, then copy the PASS line's numbers),
   and update the model/PASS counts in this README — a test guards
   them against the manifest.
6. Add a bullet to `docs/printing-notes.md`, including the test
   print that would settle any unproven fit.
7. Add a CHANGELOG entry, and recapture the catalog screenshots
   if the card changes what they show (see
   `screenshots/README.md`).

### Running the CI steps locally

```sh
python3 -m json.tool models.json > /dev/null
python3 -m unittest discover tests -v
ruff check --no-cache scripts/ tests/
./scripts/export_stl.sh
python3 scripts/check_stl.py openscad_scripts/stls
python3 -m json.tool profiles/bambu_p1s_profile.sample.json > /dev/null
python3 scripts/build_site.py --out-dir _site
```

If any step fails, fix the model or the script — do not commit the
generated STLs to work around it. CI runs these steps through the
shared check workflow (`.github/workflows/check.yml`, Python 3.9
and 3.12) plus a render job; the check also fails if any `.stl`,
`.pdf`, `.gcode`, or `.3mf` file is tracked. Ruff is pinned in CI
(`ruff==0.17.6`); `pyproject.toml` holds the shared config and the
Python 3.9 floor.

## Printing notes

Start with the calibration prints (cube, temperature tower,
tolerance test, first-layer test), and print each model's
test piece before a full print. Per-model guidance lives in
[docs/printing-notes.md](docs/printing-notes.md).

## Deployment

The only hosted piece is the static catalog site on GitHub Pages
(`.github/workflows/pages.yml` builds it from `models.json` and
deploys on every push to `main`; one-time setup is repo Settings →
Pages → Source: GitHub Actions). The repository itself ships
source, not a service. "Shipping" here means:

1. Push to `main`. CI (`.github/workflows/ci.yml`) renders every
   model on Ubuntu, checks bounding boxes and closed meshes, validates
   the profile JSON, and fails if any generated artifact is tracked.
2. Add a CHANGELOG entry, then tag the release and push the tag
   (`git tag v2.19.0`, then `git push origin v2.19.0`). The release
   workflow (`.github/workflows/release.yml`) checks the tag against
   the newest CHANGELOG heading, re-runs the shared checks and the
   render pipeline, and publishes a GitHub Release with a source
   zip and `SHA256SUMS.txt`. Prove a changed release workflow with
   an `-rc` tag first (`v2.19.0-rc.1`, published as a prerelease),
   check the
   assets, then tag the real release on the same commit. Tags, not
   the README, are the version of record. See `docs/workflows.md`
   for all of the automation.
3. Never commit generated STLs. The Pages workflow renders them at
   deploy time for the catalog's 3D viewer and downloads; models
   that have not been test-printed carry that warning on their
   card and in the viewer. Release assets remain source-only.

## Project layout

```text
openscad-toolkit/
├── models.json             # Render manifest (single source of truth)
├── pyproject.toml          # Ruff config + Python 3.9 floor (tooling only)
├── docs/assets/            # Model preview renders (not photographs)
├── docs/workflows.md       # Automation map (update with any workflow change)
├── screenshots/            # Captures of the catalog site itself + manifest
├── openscad_scripts/       # OpenSCAD source files
│   ├── lib/                # Shared modules/functions (labels, fit, printer, shapes)
│   ├── examples/           # Calibration and test models
│   ├── zendrive_u9m_box/   # ZenDrive U9M storage box
│   ├── card_tray/          # Trading-card photo and sorting tray
│   ├── figure_box/         # Stackable figure storage box
│   ├── cd_box/             # CD/DVD spindle box
│   ├── jar_lid_dispenser/  # Mason jar lid dispenser
│   ├── mini_cd_plate/      # Stackable mini CD plate
│   ├── phone_stand_card/   # Business card phone stand
│   ├── money_box/          # Snapping money box
│   ├── card_wallet/        # Credit card wallet
│   ├── push_wallet/        # Push wallet, 10 cards
│   ├── envelope_case/      # Envelope bill case
│   ├── soak_tube/          # Parts soak tube
│   ├── honeycomb_panel/    # Honeycomb wall panel + hook
│   ├── cup_dispenser/      # Paper cup dispenser + stand
│   ├── track_connector/    # Toy track connector
│   ├── infinity_cube/      # Infinity cube fidget
│   ├── vive_xr_elite_dock/ # VIVE XR Elite desktop dock tray
│   └── gift_tag_box/       # Gift tag box, four size presets
├── printer_information/    # Bambu Lab P1S reference
├── profiles/               # Starter print profile (mapping reference)
├── scripts/                # STL export, STL checks, catalog site builder
├── tests/                  # Unit tests and drift guards (no OpenSCAD needed)
└── .github/workflows/      # Check, CI, release, and Pages (see docs/workflows.md)
```

## History

Version 2.0.0 (2026-10-28) is a fresh single-commit export, renamed
from ss-openSCAD before publishing. The original 2026-07-19 history
is not carried over: it was a single commit under a student email
address, and it bundled Bambu Lab's copyrighted manuals into the
repository. See [CHANGELOG.md](CHANGELOG.md) for what changed in
each version since.

## License

[MIT](LICENSE)
