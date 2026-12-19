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
6. Add a printing-notes bullet above, including the test print
   that would settle any unproven fit.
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

- Start with the calibration examples: print the cube to check
  dimensions and flow, the temperature tower to pick a temperature
  for a filament, and the tolerance test to pick a clearance before
  printing a fitting part. For the tolerance test, flip the pin strip
  face-down onto the hole plate; the stations line up left to right,
  and clearance is the diametral play
  (hole diameter = pin diameter + clearance). Note the pins sit at
  the strip's centerline while the holes sit at +7.5 mm on the plate,
  so align the strip to the hole row by eye — the test is not
  self-locating.

- The first-layer test is five single-layer pads (center plus
  four quadrants) for checking first-layer and bed-leveling
  consistency across the plate, e.g. after a hotend swap.
  Slice with the initial layer height equal to the pad height
  (0.2 mm at the defaults), no brim or supports, bed leveling
  on, correct plate type selected. Gaps between lines mean
  too high or under-extruding; ridges or translucent scraped
  areas mean too low or over-extruding; one corner different
  from the rest means plate seating or leveling (reseat and
  rerun leveling first); the same defect on all five means
  flow, temperature, adhesion, or Z offset. Test-printed
  successfully 2026-12-13 on a P1S with a 0.4 mm hardened
  steel hotend, textured PEI, and PLA Basic.

- The ZenDrive box dimensions are for the ASUS ZenDrive U9M
  (SDRW-08U9M-U). Verify them against your own drive before
  printing. Its lid fit has been verified only by rendering so far —
  the lid renders seated in its groove in the `Assembled` preview —
  and has not yet been test-printed. **Print the lid first and check
  that it slides in the groove before committing to the full box.**

- The card tray spreads standard cards face-up, one per cell,
  so all six read in one phone photo. The 70 × 95 mm slot fits
  raw, penny-sleeved, single-sleeved, and double-sleeved cards
  (outer sleeve roughly 66-67 × 91-92 mm); toploaders do not
  fit. Alignment pads in each cell's reference corner square the
  card up for the photo, the thumb scoop and the finger opening
  between the floor ribs get it back out, and the 3.5 mm wall
  keeps rim shadow out of the picture: a sorting and
  photographing tray, not storage. Its fit is render-verified
  only so far, and sleeve outer dimensions vary by brand.
  **Print the coupon first (78 × 103 mm) and check your thickest
  double-sleeved card drops in, nudges square, and lifts out
  before committing to the full tray.** Matte medium gray PLA
  photographs best (black merges with black card borders, white
  blows out exposure); the full tray is a large, thin footprint,
  so PETG may want a brim against warping, and it should be
  lifted with two hands. No supports either way.

- The figure box defaults (65 mm cells, 78 mm cell height) suit
  figures up to about 60 mm across and 76 mm tall; measure your
  widest and tallest figure and adjust the cell parameters. The
  lid snaps onto the box rim (tabs into skirt windows; flex the
  skirt outward to release) and its top rail locates the next box,
  so units stack box–lid–box. The snap fit is render-verified only
  so far. **Print a 1 × 1 box and lid first and check the click
  before committing to a full box.** Box upright, lid skirt-and-ribs
  down, no supports; PETG survives more lid cycles than PLA.

- The CD/DVD spindle box holds 25 standard 120 mm discs at the
  defaults; capacity is a Customizer parameter. For mini CDs,
  pick Mini in the `disc_size` selector and set capacity to 30
  (box Ø87.8 × 45.6 mm, lid Ø94.6 × 43.6 mm). The deep lid
  skirt covers the finger slots completely when closed and is
  retained by compliant ribs inside the skirt. The rib fit is
  render-verified only so far. **Print a short base ring and the
  lid first and check the engagement.** Base upright, lid
  plate-down (it flips over to seat), no supports.

- The mason jar lid dispenser defaults suit regular-mouth flat
  lids (about 71 mm); set `lid_diameter` to about 87 for
  wide-mouth, and measure your lids if you can. Push the bottom
  lid forward through the back finger slot; detent ribs hold the
  stack otherwise. The vend action is render-verified only so
  far. **Print a short tower and try a handful of real lids
  first** — flat lids nest, so tune slot clearance and detent
  protrusion to yours. Upright, no supports.

- The stackable mini CD plate holds four 80 mm discs per plate;
  corner-post nibs align the stack at a 6 mm pitch. Hub snap
  feel is render-verified only so far. **Print one plate and
  snap real mini CDs on and off before printing a stack.** Flat
  on the bed, no supports; PETG hubs survive more disc swaps.

- The business card phone stand, snapping money box, and
  credit card wallet are render-verified only so far. **Print
  one of each and check slot fit, snap force, and card grip
  with the real phone, bills, and cards first.** All print
  flat with no supports; PETG where flex matters.

- The 10-card push wallet prints standing upright with no
  supports; spring grip and lip click are render-verified
  only so far. **Print one in PETG and check with real cards,
  full and partial stack, before carrying it.**

- The envelope bill case holds about 50 bills at the default
  depth; cap retention is render-verified only so far.
  **Print body and cap once and check the cap grip before
  trusting it with cash.**

- The soak tube must be watertight in solvent: PETG, not PLA,
  5–6 wall loops, concentric bottom. Watertightness is
  render-verified only so far. **Print a short tube
  (`part_length` 40) and water-test it overnight before
  trusting it with solvent.** Check solvent compatibility
  with the part's finish, not just the tube.

- The honeycomb panel is a generic system, not compatible
  with Honeycomb Storage Wall inserts. Hook plug fit is
  render-verified only so far. **Print a small panel and one
  hook and check the fit before committing to a wall.**
  Level the first panel; border edges align the rest.

- The cup dispenser vends by the paper lip flexing past a
  detent ring; rigid plastic cups will not work. Vend action
  is render-verified only so far. **Print the tube short and
  vend real cups before committing to full height.**

- The track connector's dimensions are nominal and
  unverified. **Print one in PETG, check the tab fit, and
  tune tab width/thickness/ridge height before printing a
  batch.** Print flat so pull-apart stress stays off the
  layer lines.

- The infinity cube prints in place with captive hinge pins;
  hinge freedom is render-verified only so far. **Print one
  cube and work the hinges free gently before printing
  gifts.** Brim recommended.

- The VIVE XR Elite dock tray's dimensions are nominal and
  unverified — HTC does not publish the headset's or
  controllers' outer dimensions. **Print the coupon first and
  check the visor saddle, cradle channel, and controller cup
  against your headset, then tune the size parameters before
  printing the base and two wings.** PETG for the base
  (constant load, charging warmth), flat on the bed, no
  supports; a brim helps the large thin base.

- The gift tag box holds a flat tag or keepsake in a floor
  pocket; the four presets share the pocket and differ outside,
  so a set of wrapped gifts does not look identical. The lid
  prints plate-down and flips over its long edge to seat, thumb
  notch landing at the front; debossed lid and underside text
  is mirrored in the model so it reads correctly after the
  flip. Snap force and text legibility are render-verified
  only so far. **Print the A slim box and lid first and check
  the click, notch feel, and debossed text before printing a
  set.** Box floor-down, lid plate-down, no supports; PETG
  detents flex more forgivingly than PLA.

- Bambu Lab's manuals are not included in this repo. The P1S
  reference here summarizes the manufacturer's published
  specifications; consult the official documentation for the full
  guides.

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
repository. 2.0.1 (2026-11-01) added checker docstrings, clean parse
failures, and committed checker tests. 2.0.2 (2026-11-01) fixed
stale-STL handling in both export scripts (generated outputs are
cleared up front and each target is deleted before its render; a missing python3 is now an error unless
`--skip-check` is passed on Linux/macOS) and rewrote this README with
Description, Prerequisites, Installation, Local Development, and
Deployment sections and checker-verified sizes. 2.0.3 (2026-11-01)
named the ZenDrive divider/groove constants, fixed the cable-side wall
to a full 3 mm (box and lid each 0.5 mm wider), lowered the divider to
clear the sliding lid, and made unknown `part_to_render` values fail
instead of silently rendering Both. 2.0.4 (2026-11-01) introduced
`models.json` as the single render list read by both export scripts
and cross-checked by the checker, with manifest tests and CI steps;
the shell export now requires python3 to read the manifest. 2.0.5
(2026-11-01) added the first real visual assets: a rendered hero image
of the assembled ZenDrive box and a calibration trio image, both in
`docs/assets/` with capture commands documented there; the pipeline
diagram (Mermaid) was already in this README since 2.0.2. 2.0.6
(2026-11-01) moved the repeated OpenSCAD patterns into
`openscad_scripts/lib/` (label embossing/engraving, fit arithmetic,
P1S constants), imported with `use` so nothing leaks into the
Customizer, with rendered geometry verified identical to 2.0.5.
2.0.7 (2026-12-07) was a maintenance package with no model changes:
checkout v7, CI permissions and concurrency, a CI check that the lid
engraving font is really installed, grouped-monthly Dependabot, a
tag-triggered release workflow (source zip and checksums, no STLs),
and `docs/workflows.md` with an Actions-used table. 2.1.0
(2026-12-07) added the front-end: a GitHub Pages model catalog
generated by `scripts/build_site.py` from `models.json` and the
checker's dimension table, with per-model preview renders and no
STL downloads until the lid is test-printed. 2.2.0 (2026-12-07)
added the sleeved trading-card sorting tray (3 × 2 grid, push-out
holes, build-plate assert) and `lib/shapes.scad`. 2.3.0
(2026-12-07) added the stackable figure storage box: snap lid as
the stacking bridge, ribbed lid plate, locating rail, redesigned
from a broken generated draft whose circular detent bead rendered
outside the box. 2.4.0 (2026-12-07) added the CD/DVD spindle box:
deep lid covering the finger slots, hub pad, compliant-rib lid
retention. 2.5.0 (2026-12-07) added the mason jar lid dispenser:
front-only vend slot, detent ribs, back finger push, redesigned
from a draft whose slot severed the tower from its base. 2.6.0
(2026-12-07) added the mini disc preset to the CD box instead of
a duplicate mini model. 2.7.0 (2026-12-07) added the stackable
mini CD plate: flex hubs with engaging lip band, inset corner
posts, finger scoops. 2.8.0 (2026-12-07) added the business
card phone stand, snapping money box, and credit card wallet.
2.9.0 (2026-12-07) added the 10-card push wallet: finger slot,
retention lips, hidden leaf springs. 2.10.0 (2026-12-07)
added the envelope bill case: snap cap with compliant ribs,
shallow V groove. 2.11.0 (2026-12-07) added the infinity
cube fidget: print-in-place barrel hinges with captive pins.
2.12.0 (2026-12-07) polished the front-end: category chips,
sticky filter, About page, in-page 3D viewer and STL downloads
with not-test-printed warnings carried along. 2.12.1
(2026-12-07) refreshed this README (badges, grouped model
list) and added `screenshots/` with real captures of the
catalog, viewer, and About page. 2.13.0 (2026-12-08) added
the parts soak tube: snap lid, fill-line groove, flared base. 2.14.0 (2026-12-08) added the generic honeycomb wall panel with friction-fit hook. 2.15.0 (2026-12-08) added the freestanding paper cup dispenser. 2.16.0 (2026-12-08) added the toy track connector with nominal, unverified dimensions. 2.17.0 (2026-12-13) added the five-pad first-layer test, test-printed on the P1S after a hardened steel hotend swap. 2.18.0 (2026-12-13) was a convergence batch with no model changes: Light/Dark/Auto theme picker with themed scrollbars and site chrome (skip link, favicon, social meta, 404/robots/sitemap, cache-busted assets), viewer pinch zoom and keyboard control, fresh four-shot screenshots with manifest, explicit model status in the manifest, stronger checker/manifest guards, Python 3.9 + 3.12 CI matrix with pinned ruff, a shared validate workflow for CI/Pages/release, and SECURITY/CONTRIBUTING. 2.19.0 (2026-12-15) added the
VIVE XR Elite desktop dock tray: modular base plus controller
wings, nominal unverified dimensions, fit coupon first. See
`CHANGELOG.md`
for what changed in each version.

## License

[MIT](LICENSE)
