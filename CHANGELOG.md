# Changelog

## 2.21.2: 2026-12-18

- README slimmed from 534 to 323 lines: per-model printing
  guidance moved verbatim to `docs/printing-notes.md` (README
  keeps a stub and link), and the History section trimmed to
  the 2.0.0 origin paragraph plus a CHANGELOG pointer, since
  its per-version prose duplicated this file. Docs only, no
  model changes.

## 2.21.1: 2026-12-18

- README and catalog hero refreshed: a six-model collage
  (`docs/assets/hero-collage.png`, composited from the catalog
  card renders) replaces the ZenDrive box render as the face
  of the repo and site, including the Open Graph image. The
  ZenDrive render stays as that model's card image. Catalog
  screenshots recaptured at 22 models. Docs and assets only,
  no model changes.

## 2.21.0: 2026-12-18

- Gift tag box added (22nd model, Storage): shallow rectangular
  gift box for a flat tag or keepsake, snap lid with segmented
  plug tabs and detent bumps, thumb notch, finger scoop in the
  front wall, and floor pocket rails. Four size presets share
  one contents pocket and differ in outside footprint and
  height (A slim 102 x 42 x 10 mm, B long 116 x 50 x 14 mm,
  C square-ish 106 x 82 x 12 mm, D large 128 x 66 x 18 mm
  overall), so a set of wrapped gifts does not look identical;
  all eight parts render from the manifest. Debossed text on
  the lid top face and box underside (placeholder name and a
  generic date stamp by default, both lines per face are
  parameters, blank omits), mirrored in the model so it reads
  correctly after the face-down print flips over. Contents
  size, outer size, wall/floor/lid thickness, rails, notch,
  scoop, text depth, and font are Customizer parameters, with
  build-plate, pocket-fit, cavity-depth, and text-fit asserts.
  Render-verified only, not test-printed: print the A slim box
  and lid first and check the snap click and text legibility.
  Export runs now end with forty-one PASS lines.

## 2.20.0: 2026-12-17

- Card tray redesigned in place as a shallow photo and sorting
  tray (same model, new defaults, feature toggles added): 70 x
  95 mm slots fitting raw through double-sleeved standard cards
  (toploaders still excluded), 3.5 mm wall above a 1.2 mm floor,
  4 mm outer border, 3 mm dividers, 224 x 201 x 4.7 mm overall.
  New: reference-corner alignment pads (69 x 94 mm effective
  opening) to square cards up for a phone photo, a thumb scoop
  in the wall above each cell, a ribbed floor (perimeter lip
  plus two lengthwise ribs, finger opening between them, no
  solid floor), and engraved cell numbers 1-6 numbered as they
  read in the photo. A `part_to_render` selector adds a one-cell
  Coupon output (78 x 103 x 4.7 mm) as the fit gate; export runs
  now end with thirty-three PASS lines. Previous chunky defaults
  (69 x 94 mm slot, 5 mm depth, 8 mm outer border, 5 mm inner
  walls, 1.5 mm floor, 2 mm lip, 233 x 209 x 6.5 mm) are
  roughly reachable with the old values and the feature toggles
  off. Render-verified only, not test-printed: print the coupon
  first with the thickest double-sleeved card.

## 2.19.0 — 2026-12-15

- VIVE XR Elite desktop dock tray (21st model, Storage): low
  modular tray storing the headset assembled with its battery
  cradle, plus both controllers in side wings that tab into the
  base edge with a compliant-rib detent (print the wing twice,
  rotate one 180 degrees). Wide U visor saddle with a center
  nose/gasket gap, channel rest under the cradle with vent
  slots, foam/rubber pad recesses, USB-C cable slots with
  strain-relief bridges, rubber-foot recesses, and a fit coupon
  carrying all three contact profiles. Dimensions are nominal
  and unverified — HTC does not publish them — so the coupon
  prints first and the size parameters tune to the real unit.
  Render-verified only, not test-printed.
- Per-repo `AGENTS.md` added (delta over the workspace rules:
  exact gate commands, manifest/checker invariants).

## 2.18.0 — 2026-12-13

Convergence batch: no model changes. The catalog and tooling
brought up to the portfolio standard the other projects reached
in December, plus every clear bug from the 2026-12-13 review.

- Catalog theme control: Light/Dark/Auto picker in the standard
  form (top-bar icon button, labelled menu with checkmark, Auto
  default following the OS live, stored mode applied pre-paint)
  on catalog, About, and the new 404 page. Picker-only — the
  existing gold-accent palette is unchanged, contrast computed
  AA in both themes by a test. Themed scrollbars with stable
  gutter, skip link, focus rings, favicon, theme-color and
  Open Graph/canonical meta, `robots.txt`, `sitemap.xml`,
  cache-busted asset/STL URLs (content hash), image dimensions
  against layout shift, aria-live filter count.
- Viewer: two-pointer pinch zoom and keyboard control (arrows
  rotate, +/- zoom, 0 resets) with an aria-labelled canvas; the
  clear color follows the picker. The old comment claimed pinch
  zoom that did not exist.
- `models.json` gains an explicit `status` per model
  (`render-verified` / `test-printed` / `calibration`); the
  warning field must agree with it, category is a closed
  vocabulary, and duplicate names/image basenames fail the
  build. The About page's status sentence is generated from the
  manifest — the hand-typed one had drifted (it claimed the
  ZenDrive had no warning; it does).
- `build_site.py` cleans its output directory (refusing paths
  that contain the repo) and the downloads note now matches the
  build: a local build without rendered STLs no longer claims
  downloads it does not have.
- `check_stl.py`: bounding-box tolerance scales down on thin
  axes (0.01 mm on the 0.2 mm first-layer pad instead of a flat
  0.1 mm), unexpected STLs in the directory fail, and both
  export scripts plus the checker print `[i/29]` counters and
  elapsed time.
- `export_stl.ps1` parity with the shell script: `-SkipCheck`
  switch, Python required for verification unless skipped
  (unverified STLs are an explicit choice), manifest read with
  `-Encoding UTF8` (Windows PowerShell 5.1 mojibake trap), still
  pure ASCII.
- Screenshots: fresh standard set (desktop/mobile x dark/light
  catalog, desktop viewer and About pairs) with
  `screenshots/manifest.json` and a guard test tying manifest
  entries to files and dimensions. The v2.12.1 shots are gone.
  `calibration-trio.png` became `calibration-quartet.png` with
  all four calibration models.
- Tooling/CI: reusable `check.yml` workflow (Python 3.9 + 3.12
  matrix proving the documented floor — the 3.9 leg pinned to
  `ubuntu-24.04`, since no 3.9 build exists for the Ubuntu 26.04
  image `ubuntu-latest` now resolves to — pinned ruff) called by
  CI, Pages (now validate -> build -> deploy), and Release.
  `pyproject.toml` holds the ruff config and the 3.9 floor;
  dependencies stay zero.
- `SECURITY.md` and `CONTRIBUTING.md` added. README truth
  fixes: font/CI sentence, Adding-a-model touch list (seven
  places), layout tree, tag examples; planned-visual specs
  moved from README comments to `docs/assets/README.md`.
  README model/PASS counts are now guarded by a test.
- Release cadence: tags lagged at v2.1.0 against a 2.17.0
  changelog. This release is meant to be tagged
  `v2.18.0-rc.1` first, assets checked, then `v2.18.0` on the
  same commit, re-proving the release workflow.

## 2.17.0 — 2026-12-13

First-layer test, twentieth catalog card, fourth Calibration
model.

- `openscad_scripts/examples/first_layer_test.scad`: five
  single-layer pads (24 x 24 x 0.2 mm at the defaults, center
  plus four quadrants with centers at +/-80 mm, bounding box
  184 x 184 x 0.2 mm) for checking first-layer and
  bed-leveling consistency across the plate, e.g. after a
  hotend swap. Plate size, pad size/height, and edge inset
  are Customizer parameters with asserts keeping the pads on
  the plate and clear of each other. Slice with the initial
  layer height equal to the pad height, no brim, bed
  leveling on; the header and printing notes carry the
  reading guide (gaps vs. ridges, one corner vs. all five).
- Test-printed successfully before release — no
  render-verified-only warning on this one: 2026-12-13 on a
  Bambu Lab P1S after swapping in a 0.4 mm hardened steel
  complete hotend, textured PEI plate, PLA Basic, 0.20 mm
  Standard profile, bed leveling on, all five pads clean.
  Other plate sizes are parameter-supported but unprinted.

## 2.16.0 — 2026-12-08

Toy track connector, nineteenth catalog card.

- `openscad_scripts/track_connector/track_connector.scad`:
  flat plate (52 x 30 x 2.2 mm) joining two lengths of 1:64
  toy car track, half-round locking ridges near each end,
  center flex groove, rounded tab corners.
- Dimensions are nominal and UNVERIFIED by the maintainer's
  decision: no original connector was measured. The warning
  is on the catalog card, in the model header, and in the
  printing notes; tab width, thickness, and ridge height
  are parameters to tune after a first test print. PETG or
  ABS/ASA, printed flat.

## 2.15.0 — 2026-12-08

Paper cup dispenser, eighteenth catalog card.

- `openscad_scripts/cup_dispenser/cup_dispenser.scad`:
  freestanding top-loading dispenser. Tube (Ø98.8 × 230 mm
  over the resting flange) with loading funnel and a
  chamfered detent ring the paper lip flexes past on a
  downward pull; stand (Ø120 × 127 mm) with base ring,
  three columns, and a collar, leaving one cup height plus
  grab room underneath. Defaults suit 9 oz cups (76 mm lip);
  lip diameter, cup height, tube height, and detent opening
  are parameters with loud asserts.
- Render-verified only: print the tube short and vend real
  cups; tune detent_opening if cups fall through or tear.

## 2.14.0 — 2026-12-08

Honeycomb wall panel, seventeenth catalog card.

- `openscad_scripts/honeycomb_panel/honeycomb_panel.scad`:
  parametric honeycomb storage panel, 200 x 200 x 10 mm at
  the defaults, any size up to the build plate so edge
  panels can finish a wall-to-wall run without cutting.
  Pointy-top hex cells (25 mm flat-to-flat default) tile
  exactly with uniform walls; partial edge cells clip into
  the solid border, which carries countersunk mounting
  holes at corners and edge midpoints.
- Friction-fit hook: hex plug sized to the cell with
  clearance, front stop plate, hook arm. Panel and Hook
  outputs, Assembled preview.
- Generic system, deliberately not Honeycomb Storage Wall
  compatible: cell size is a parameter, not a measured copy
  of that ecosystem, and the docs say so.
- Render-verified only: print a small panel and one hook
  and check the plug fit before committing to a wall.

## 2.13.0 — 2026-12-08

Parts soak tube, sixteenth catalog card, first Workshop model.

- `openscad_scripts/soak_tube/soak_tube.scad`: tall watertight
  tube with snap lid for soaking a long part in solvent.
  Defaults suit a part about 42 mm across and 215 mm long
  (tube Ø77 × 230 mm over the flared base, lid Ø60.6 × 18 mm);
  part diameter/length are parameters with clearance added
  explicitly, not baked in. Fill-line groove marks the level
  that just covers the part; lid skirt grips with compliant
  ribs; build-plate and build-height asserts.
- Generalized from a suppressor-soaking draft: added the lid
  (fumes/evaporation/spills), fill line, chamfered rim, and
  honest parameters. PETG and wall-loop guidance for
  watertightness and solvent resistance is in the model
  header and printing notes.
- Render-verified only: print a short tube and water-test
  overnight before trusting it with solvent.

## 2.12.1 — 2026-12-07

README refresh and screenshots directory. No model changes.

- README: CI/Pages/license badges, model list regrouped by
  category with counts, catalog and viewer screenshots
  embedded under the site link.
- New `screenshots/` directory with real captures of the
  generated site (catalog, 3D viewer, About; dark theme,
  headless Chromium) and a README explaining the split from
  `docs/assets/` model renders and how to re-capture.

## 2.12.0 — 2026-12-07

Front-end polish, About page, 3D viewer, STL downloads.

- Catalog: category chips (Calibration / Storage / Everyday
  carry / Fidget, from a new `category` field in `models.json`)
  alongside the text filter, sticky filter toolbar, card hover
  lift, press `/` to focus the filter, back-to-top button.
  All motion respects `prefers-reduced-motion`; theming stays
  system-aware light/dark.
- New generated About page: what OpenSCAD is, the
  render-and-verify workflow, what "render-verified" means,
  and how models get in, with counts generated from the
  manifest so they cannot drift.
- In-page 3D viewer for every output: self-contained WebGL
  STL viewer (drag to rotate, scroll to zoom, no CDN), plus
  STL downloads. This lifts the earlier no-STL-publishing
  gate by the maintainer's decision; models that have not
  been test-printed carry that warning on the card and in
  the viewer, naming the test piece to print first.
- Pages workflow now installs OpenSCAD and renders the STLs
  (checker-verified) before building the site. A local site
  build without rendered STLs simply omits the buttons.
- Tests: 21 (categories/chips, About page, downloads matching
  rendered STLs). Verified in headless Chromium, both themes,
  including opening the viewer and the category filter.

## 2.11.0 — 2026-12-07

New model: infinity cube fidget.

- `openscad_scripts/infinity_cube/infinity_cube.scad`: eight
  20 mm cubelets connected in a cycle by eight print-in-place
  barrel hinges with captive pins. Hinge segments alternate
  ownership with clearance cuts so no segment fuses to both
  cubelets; the mesh renders as exactly 17 volumes (eight
  cubelets, eight pins, void), which is the check that caught
  three successive fusing designs during development.
- The helical-egg mechanism from the same source doc was
  deliberately not included: a dozen iterations fused,
  escaped, or never moved endlessly, with no successful print.
- Hinge freedom is render-verified only: print one cube and
  work the hinges free gently first. Wired into `models.json`
  (fifteenth catalog card), the checker's `EXPECTED`, preview
  render, and README. Export runs now end with twenty-one
  PASS lines.

## 2.10.0 — 2026-12-07

New model: envelope bill case.

- `openscad_scripts/envelope_case/envelope_case.scad`:
  top-loading rigid envelope pocket for about 50 US bills
  (162 × 72 × 19 mm body) with a snap cap; capacity is
  parameterized in bills.
- Redesigned from a generated draft: cap retention is
  segmented compliant ribs inside the cap walls instead of
  two barely-protruding sphere nubs, and the envelope V
  groove is a 0.6 mm emboss instead of a cut most of the way
  through the front wall.
- Cap retention is render-verified only: print body and cap
  once and check the grip first. Wired into `models.json`
  (fourteenth catalog card), the checker's `EXPECTED`,
  preview render, and README. Export runs now end with
  twenty PASS lines.

## 2.9.0 — 2026-12-07

New model: push wallet, 10 cards.

- `openscad_scripts/push_wallet/push_wallet.scad`: upright
  92.8 × 13 × 58 mm wallet; teardrop finger slot pushes the
  stack up, 45-degree retention lips click over the mouth,
  hidden leaf springs grip the card edges.
- Redesigned from a generated draft whose iterations produced
  see-through side holes, slicer non-manifold errors, and a
  slot cards did not fit: springs are solid arms unioned into
  wall pockets with a guaranteed 1.2 mm outer skin, slot width
  carries real tolerance with grip from spring protrusion,
  and the mesh renders as a single manifold volume.
- Spring grip and lip click are render-verified only: print
  one in PETG and check with real cards first. Wired into
  `models.json` (thirteenth catalog card), the checker's
  `EXPECTED`, preview render, and README. Export runs now end
  with eighteen PASS lines.

## 2.8.0 — 2026-12-07

Three new models, from shared design docs.

- `openscad_scripts/phone_stand_card/phone_stand_card.scad`:
  85 × 54 × 1.6 mm print-in-place flat pack; the leg snaps out
  of the frame on breakaway tabs and slots into the frame edge
  as an easel stand with a cradle notch.
- `openscad_scripts/money_box/money_box.scad`: bill-sized cash
  box (161.2 × 71.2 × 17.6 mm) with snap-on lid; snap ridges
  segmented three per long side instead of one continuous
  ridge, so the lid flexes locally to snap and release.
- `openscad_scripts/card_wallet/card_wallet.scad`: three-card
  rigid wallet (90.2 × 58.6 × 6.7 mm); grip ribs clamp card
  edges by wall flex with tapered entry, rounded front window
  and thumb cutout (the refinement the source doc ended on).
- All three are render-verified only: test-print one of each
  before relying on slot fit, snap force, or card grip. Wired
  into `models.json` (tenth, eleventh, and twelfth catalog
  cards), the checker's `EXPECTED`, preview renders, and
  README. Export runs now end with seventeen PASS lines.

## 2.7.0 — 2026-12-07

New model: stackable mini CD plate.

- `openscad_scripts/mini_cd_plate/mini_cd_plate.scad`: flat
  178 × 178 × 8 mm plate holding four 80 mm mini CDs in a 2 × 2
  grid on flex hubs; corner posts with alignment nibs stack
  plates at a 6 mm pitch.
- Fixes over the generated draft (whose earlier versions
  produced slicer floating-region warnings from recess cuts
  deleting hub bases and center=true flex cuts slicing hub
  bottoms): hub lip band positioned just above the disc top
  face so discs are retained without rattle (the draft left
  over 1 mm of vertical play), flex cuts start above the hub
  base, hubs added after recess cuts and embedded in the
  recess floor, corner posts inset from the edges with solid
  wall around the stacking holes, finger scoops inside the
  plate outline, rounded plate corners.
- Hub snap feel is render-verified only: print one plate and
  snap real discs on and off first. Wired into `models.json`
  (ninth catalog card), the checker's `EXPECTED`, preview
  render, and README. Export runs now end with thirteen PASS
  lines.

## 2.6.0 — 2026-12-07

Mini CD preset for the spindle box, instead of a duplicate model.

- `cd_box.scad` gains a `disc_size` selector: Standard (120 mm),
  Mini (80 mm), or Custom (`disc_diameter`). Unknown values fail
  loudly. For a 30-disc mini box, pick Mini and set capacity 30:
  box Ø87.8 × 45.6 mm, lid Ø94.6 × 43.6 mm, render-verified.
- Default geometry is unchanged, so checker expectations and
  the twelve PASS lines stay as they were. README and catalog
  summary document the preset.

## 2.5.0 — 2026-12-07

New model: mason jar lid dispenser.

- `openscad_scripts/jar_lid_dispenser/jar_lid_dispenser.scad`:
  gravity-fed tower for flat canning lids, regular mouth
  (71 mm) at the defaults, wide mouth by parameter,
  Ø87.3 × 100 mm including the base flange.
- Redesigned from a generated draft that rendered as five
  separate volumes: its dispensing slot cut the full
  cross-section, severing tower from base, and its detent
  spheres sat at diagonal coordinates floating outside the
  wall. Here the slot cuts only the front segment (back annulus
  keeps tower and base connected), detent ribs stand on the
  floor at the slot's front corners tied into the slot roof,
  and a back finger slot pushes the bottom lid forward,
  replacing a floor hole that could only lift the stack.
- Slot height asserted under two lid thicknesses so two cannot
  vend at once. Vend action is render-verified only: print a
  short tower and try real lids first, since flat lids nest.
  Wired into `models.json` (eighth catalog card), the checker's
  `EXPECTED`, preview render, and README. Export runs now end
  with twelve PASS lines.

## 2.4.0 — 2026-12-07

New model: CD/DVD spindle box with deep slip-on lid.

- `openscad_scripts/cd_box/cd_box.scad`: storage canister for
  standard 120 mm discs, capacity 25 at the defaults, box
  Ø127.8 × 39.6 mm, lid Ø134.6 × 37.6 mm (diameter includes the
  grip ribs). `part_to_render` selects Box, Lid, or Assembled
  (preview only); unknown values fail loudly. One file replaces
  the generated draft's two parameter-duplicating files, and its
  threaded first version (whose thread module rendered nothing
  visible) was discarded.
- Fixes over the draft: the deep lid skirt covers the finger
  slots completely when closed (the draft left a ~12.5 mm open
  band around the discs); slots have rounded bottoms starting
  4 mm above the floor so nearly the whole stack is grippable
  (the draft's 10 mm offset stranded the bottom ~8 discs); the
  bottom disc rests on a raised hub pad instead of flat on the
  floor; lid retention is compliant ribs inside the skirt with
  honest radial clearance, replacing full-circumference friction
  at a mislabeled tolerance (0.4 mm diametral = 0.2 mm radial).
  Ribs avoid the finger slots so they always land on solid wall.
- Lid fit is render-verified only: print a short base ring and
  the lid as the test print first. Wired into `models.json`
  (seventh catalog card), the checker's `EXPECTED`, preview
  render, and README. Export runs now end with eleven PASS lines.

## 2.3.0 — 2026-12-07

New model: stackable figure storage box with snap lid.

- `openscad_scripts/figure_box/figure_box.scad`: grid box for
  small vinyl figures (Blizzard Mystery Mini sized), default
  3 × 2 grid of 65 × 65 × 78 mm cells, box 203 × 138.8 × 80 mm
  (depth includes the snap tabs), lid 207.6 × 141 × 24.4 mm.
  `part_to_render` selects Box, Lid, or Assembled (preview only);
  unknown values fail loudly.
- Stacking design, redesigned from a generated draft that did not
  work (its `rotate_extrude` detent bead was a circular torus that
  rendered ~38 mm outside the box faces, its lip inset was never
  translated, and its 4 × 3 default exceeded the build plate):
  the lid skirt slips over the box rim and tabs on the box's long
  sides click into peaked windows in the skirt (chamfered lead-in,
  flat retention top; flex the skirt to release); ribs under the
  lid plate rest on the rim/divider tops, preserving figure
  headroom and letting the lid print skirt-and-ribs down with the
  plate bridging only between ribs; a locating rail on the lid
  top receives the next box, so the lid is the required bridge
  between stacked units and the box bottom stays flat.
- Assembled box/lid intersection verified at zero overlap volume
  (an early window peak clipped the tab corners; the window's
  straight section now clears the tab height), and the checker
  caught the first lid as a non-closed mesh (ribs/skirt/rail only
  face-touching the plate) — they now overlap into the plate. Build-plate
  asserts cover both parts, so an oversized grid fails instead of
  slicing off-plate.
- Snap fit is render-verified only: print a 1 × 1 box and lid as
  the test print first. Wired into `models.json` (sixth catalog
  card), the checker's `EXPECTED`, preview render, and README.
  Export runs now end with nine PASS lines.

## 2.2.0 — 2026-12-07

New model: sleeved trading-card sorting tray.

- `openscad_scripts/card_tray/card_tray.scad`: shallow grid tray
  for single-sleeved standard cards (MTG-sized, about 66 × 91 mm
  in a sleeve). Each cell is a 69 × 94 × 5 mm slot (roughly
  8–12 cards) whose floor is a 2 mm lip around a wide push-out
  hole, so a finger underneath pushes the whole stack out.
  Separate `outer_border` (8 mm) and `inner_border` (5 mm)
  parameters control the chunkiness; grid, lip, slot size, and
  corner radius are all Customizer parameters with ranges.
  Defaults (3 × 2) render at 233 × 209 × 6.5 mm, closed mesh,
  fitting the P1S plate. Asserts fail loudly on a grid that
  exceeds the build plate (via `lib/printer.scad`), a lip that
  leaves no push-out hole, or non-positive borders. Scope is
  documented in the file header: single sleeves only (toploaders
  do not fit), sorting not storage, fit render-verified only —
  print a 1 × 1 grid (85 × 110 mm) as the test print first.
- New `openscad_scripts/lib/shapes.scad` with `rounded_box()`
  (flat top/bottom, rounded vertical corners), imported with
  `use`; `lib/README.md` updated.
- Wired into the pipeline the standard way: `models.json` entry
  (the Pages catalog gains its fifth card automatically),
  `card_tray.stl` in the checker's `EXPECTED`, preview render
  `docs/assets/model-card-tray.png`, README table row and printing
  notes. Export runs now end with seven PASS lines.

## 2.1.0 — 2026-12-07

No geometry changes. New front-end: a GitHub Pages model catalog.

- `scripts/build_site.py` (standard library only) generates the
  static site into `_site/`: one card per model with its preview
  render, summary, STL outputs with part selectors, and
  checker-verified bounding-box dimensions, plus a text filter and
  render-it-yourself instructions. System-aware light/dark theming
  via `prefers-color-scheme`. The page is generated from
  `models.json` (which now also carries each model's `name`,
  `summary`, optional `warning`, `image`, and `image_alt`) and
  `scripts/check_stl.py`'s `EXPECTED` table, so it cannot drift
  from the models; adding a model to the manifest and the checker
  adds it to the site.
- No STL downloads on the site, on purpose: STLs stay unpublished
  until the ZenDrive lid fit is test-printed. The site links to
  the `.scad` sources instead, and the ZenDrive card carries the
  not-test-printed warning. A test enforces both.
- New `.github/workflows/pages.yml`: split build/deploy jobs
  (configure-pages v6, upload-pages-artifact v5, deploy-pages v5)
  on pushes to `main`. One-time setup: repo Settings → Pages →
  Source: GitHub Actions. CI also builds the site on every push/PR
  so a broken generator fails before it can deploy.
- New per-model preview renders in `docs/assets/`
  (`model-calibration-cube.png`, `model-temperature-tower.png`,
  `model-tolerance-test.png`, 960 × 720, same preview cameras as
  the calibration trio; the ZenDrive card reuses the hero image),
  with capture commands documented in `docs/assets/README.md`.
- New `tests/test_build_site.py` (6 tests): every model and output
  appears with its checked dimensions, images are copied, the lid
  warning is present, no STL is linked or copied, and the theming
  hooks exist. Suite is now 19 tests.
- Generating the dimensions caught a README error: the temperature
  tower's bounding box is 30 × **30.8** × 70 mm (labels protrude
  0.8 mm past the 30 mm block; checker bbox y −15.8..15.0), not
  the 31.6 mm the README table had claimed since 2.0.2. Table
  corrected; geometry and checker were always right.

## 2.0.7 — 2026-12-07

No model, geometry, or script changes. Repository maintenance
package, bringing this repo up to the same automation shape as the
other portfolio repos:

- CI (`.github/workflows/ci.yml`): `actions/checkout` v4 → v7,
  read-only `contents: read` permissions, and per-ref concurrency
  with cancel-in-progress. CI now also installs `fonts-liberation`
  and fails if Liberation Sans is not visible, so the ZenDrive lid
  engraving can no longer silently render in a fallback font
  (review finding F10, font half; the OpenSCAD version itself is
  still whatever the runner's Ubuntu ships, printed in the log).
- New `.github/dependabot.yml`: grouped, monthly GitHub Actions
  updates — the only ecosystem that applies, since the project has
  zero dependencies.
- New `.github/workflows/release.yml`: pushing a `v*.*.*` tag
  verifies the tag against the newest CHANGELOG heading, re-runs
  the unit tests and the full render-and-verify pipeline, then
  publishes a GitHub Release with a source zip and
  `SHA256SUMS.txt`. Tags with a `-` suffix are prereleases, so an
  `-rc` tag proves the workflow before the real release. Rendered
  STLs are still deliberately not attached until the lid fit is
  test-printed. This repo previously had no tags or releases at
  all, despite the README calling tags the version of record.
- New `docs/workflows.md`: what automation runs, when, and why,
  including an Actions-used table (action, pinned version, vendor
  and link, typical usage, local role).
- `.gitignore` now covers `*.pdf`, matching the generated-artifact
  check CI already enforced.

## 2.0.6 — 2026-11-01

Staff-review step 6 (shared OpenSCAD library). New
`openscad_scripts/lib/`, imported with `use` so no library variable
leaks into a model's Customizer:

- `labels.scad`: `label_overlap()` (0.2 mm), `emboss_label()` (used
  by the temperature tower and both tolerance-test parts),
  `engrave_label()` (used by the ZenDrive lid).
- `fit.scad`: `hole_dia()` / `hole_radius()` — diametral play
  (hole = pin + clearance), used by the tolerance test.
- `printer.scad`: `build_volume()` / `nozzle_dia()` for the Bambu
  Lab P1S, used by the ZenDrive build-volume assert. These are
  functions, not variables, because `use` does not import variables
  at all.
- `openscad_scripts/lib/README.md` documents the import rule and
  the label semantics, including the two derived numbers callers
  should not have to re-derive (tolerance labels stand 0.6 mm above
  the plate: original 0.8 mm extrusion from 0.2 mm below the top
  face; lid engraving is exactly `text_depth` deep, see below).
- Also removed with this cleanup: the `color()` wrapper on the lid
  engraving cut (a cut has no surface to color) and the now-unused
  `color_text` variable.

Geometry: verified identical to 2.0.5 — all six renders PASS with
unchanged bounding boxes and unchanged triangle counts (cube 12,
tower 4000, plate 3088, pins 3088, box 84, lid 1228). One disclosed
exception, inside print tolerance: the lid engraving is now exactly
1.0 mm deep, where the original inline code started 0.05 mm high and
cut 0.95 mm; outer dimensions and triangle count are unaffected.
The step 5 hero/trio images were not re-captured: outer geometry is
unchanged and a 0.05 mm engraving change is invisible at image
resolution.

## 2.0.5 — 2026-11-01

No geometry or script changes. Staff-review step 5 (visual assets
V1, V5, V2):

- `docs/assets/hero-assembled.png` (1200 × 900, 29 KB): the ZenDrive
  box in Assembled view, lid seated in the groove, engraving, grip,
  and finger notch visible. Wired into the README directly after the
  Description.
- `docs/assets/calibration-trio.png` (1800 × 600, 86 KB): calibration
  cube, temperature tower (all seven labels 190–220 legible), and
  tolerance test in Both preview, composited from three preview
  renders at the same camera angle. Wired into the README at the top
  of the Models section.
- `docs/assets/README.md` documents how both images were captured
  (OpenSCAD 2021.01 preview mode under `xvfb-run`, camera settings,
  Pillow compositing) so they can be re-captured after a model
  change. Preview mode is used deliberately: a full `--render`
  export recolors everything to OpenSCAD's default gold, while
  preview keeps the file's dark-box / light-lid colors.
- V5 (the Mermaid pipeline diagram) was already in the README since
  the 2.0.2 rewrite, so this step confirms it rather than adding it.
  V3 (tolerance close-up), V4 (lid cross-section), and V6 (terminal
  demo GIF) remain planned, not captured — and no printed-part
  photograph belongs in `docs/assets/` until a real print exists.

## 2.0.4 — 2026-11-01

No geometry changes. Staff-review step 4 (single render manifest):

- Added `models.json` at the repo root: one entry per model, one
  output per STL, with an optional `define` part selector. Both
  export scripts now render exactly what the manifest lists, and
  stale-output clearing in both scripts also comes from the manifest
  — there is no longer a hardcoded render list in either script.
- `scripts/check_stl.py` cross-checks the manifest against its
  `EXPECTED` table and fails on a mismatch, a duplicate manifest
  output, or an unreadable manifest, so a model added to one list
  and not the other is caught instead of silently unchecked.
- Added `tests/test_manifest.py`: manifest non-empty, output files
  unique, sources exist, defines are part selectors, and manifest
  files exactly equal `check_stl.EXPECTED`. CI now validates
  `models.json` and runs the full unit-test suite before rendering.
- Trade-off, stated plainly: the shell export now requires python3
  to read the manifest (the shell has no JSON parser). Python was
  already required for any verified run; `--skip-check` now skips
  verification only, not manifest parsing. The PowerShell export
  reads the manifest natively with `ConvertFrom-Json`, so on Windows
  Python is still only needed for verification.

## 2.0.3 — 2026-11-01

Geometry change — STLs rendered from earlier versions are superseded.
Staff-review step 3 (ZenDrive constants and asserts):

- Named the previously inline ZenDrive constants: `divider_t` (1.5),
  `join_overlap` (0.2), `cut_overshoot` (0.1), `lid_recess` (1.0),
  `divider_clearance` (0.2), and `divider_overlap` (0.5), with
  comments stating why each exists. The groove cut
  (`floor_thickness + lid_recess + cut_overshoot`) and the lid handle
  overlap are numerically unchanged.
- Fixed the cable-side wall (review finding F5): `inner_w` is now
  derived from the actual cavity layout
  (`drive_w + 2·clearance + divider_t + cable_slot_w`) instead of
  `clearance * 3`, which had made it 0.5 mm short. Box outer width
  174.5 → 175.0 mm, lid width 171.1 → 171.6 mm, and the cable-side
  wall is now a full 3.0 mm like the other walls. Checker expectations
  and the README table were updated to match.
- Fixed the divider/lid interference (review finding F6): the divider
  now stops `divider_clearance` (0.2 mm) below the lid-groove floor
  (divider top 18.9 → 17.7 mm, groove floor 17.9 mm) instead of poking
  1 mm into the groove channel, because the groove floor is the
  sliding datum. No other ZenDrive dimension changed.
- New asserts: divider thickness sane, cable cavity ends at or before
  the inner wall, divider top stays below the groove floor, and
  divider height positive.
- Unknown `part_to_render` values now fail with an assert in both
  `zendrive_u9m_box.scad` and `tolerance_test.scad`, instead of
  silently falling through to the Both preview and rendering the
  wrong part. Valid values are unchanged.

## 2.0.2 — 2026-11-01

No model or geometry changes. Staff-review step 2:

- Export scripts no longer leave a stale STL after a failed render:
  previously generated outputs are cleared up front, and each target
  file is deleted again before its render, in both
  `scripts/export_stl.sh` and `scripts/export_stl.ps1`, and both
  script headers now state that behavior honestly.
- `scripts/export_stl.sh`: validates a user-supplied `$OPENSCAD`
  path (errors out if it is set but not executable, instead of
  failing confusingly inside the first render), accepts an optional
  `--skip-check` flag, and now errors out when python3 is missing
  instead of warning and exiting 0 with unverified STLs.
- Rewrote `README.md` with Description, Prerequisites, Installation,
  Local Development, and Deployment sections, checker-verified
  bounding boxes in the models table (temperature tower 31.6 mm deep,
  tolerance plate 6.6 mm tall, pin strip 9 mm overall), and HTML
  comments marking where each planned visual asset goes (no broken
  image links until the assets exist).

## 2.0.1 — 2026-11-01

No model or geometry changes. Staff-review step 1 only:

- `scripts/check_stl.py`: added docstrings for `read_triangles`,
  `check_file`, and `main`, stating each function's contract. A
  malformed ASCII STL now reports `FAIL ...: unparseable` instead of
  dying with a `ValueError` traceback.
- Added `tests/test_check_stl.py` (standard library `unittest` only,
  no OpenSCAD needed): valid binary and ASCII files pass; open mesh,
  wrong bounding box, malformed ASCII, garbage, missing, and empty
  files all fail with the expected message. Run with
  `python3 -m unittest discover tests -v` from the repo root.

## 2.0.0 — 2026-10-28

Standalone modernization of the 2026-07-19 original. The original
history is not carried over (see the README for why); this is a fresh
single-commit export under the public identity.

- Fixed `tolerance_test.scad`: pins and holes are no longer
  double-translated off the plate, and clearance is now diametral play
  (hole diameter = pin diameter + clearance), so larger clearance is
  looser. The test is now a hole plate plus a separate pin strip that
  flips face-down onto it, with the clearance embossed on each part.
- Fixed `temperature_tower.scad`: labels are rotated onto the front
  face and protrude 0.8 mm, instead of extruding upward inside the
  blocks. Removed the dead `children()` call.
- Fixed `zendrive_u9m_box.scad`: the lid text is now a visible
  engraving in the top face (the full-footprint pad that covered it is
  gone), the divider sits in the wall between the drive and cable
  cavities, an `Assembled` preview shows the lid seated in its groove,
  and asserts check the fit and the 256 mm build volume. Drive and
  cable dimensions are unchanged.
- Export scripts now fail on a failed render, render the ZenDrive box
  and lid as separate STLs, export binary STL, and run
  `scripts/check_stl.py`, which verifies each STL's bounding box and
  that its mesh is closed. Added a Linux/macOS export script and a CI
  workflow that renders and checks every model.
- Removed the redistributed Bambu Lab PDFs and their garbled text
  extracts, and the duplicated printer reference (one canonical copy
  remains). Added a real MIT LICENSE, `.gitattributes` (LF endings),
  and a cleaned-up `.gitignore` that excludes generated STLs.

## 1.0.0 — 2026-07-19

Original version: OpenSCAD calibration examples, the ZenDrive U9M box,
Bambu P1S documentation and profiles, and a PowerShell export script.
