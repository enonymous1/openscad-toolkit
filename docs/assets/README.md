# Visual assets

Renders in this folder, not photographs. No printed-part photograph
belongs here until a real print exists — the lid fit is still
render-verified only, so a staged print photo would misrepresent it.

## How each asset was captured

All renders use OpenSCAD 2021.01 in preview mode (not `--render`):
preview mode keeps the `color()` values from
`zendrive_u9m_box.scad` (dark box, light lid), while a full `--render`
export recolors everything to OpenSCAD's default gold. Preview meshes
are approximate, but these models are flat-faced boxes, so the preview
is faithful for a picture; the STL verification in
`scripts/check_stl.py` is a separate, exact check. PNG export needs a
display, so the commands below run under `xvfb-run -a` on headless
machines.

### hero-collage.png (1500 × 846)

README and catalog hero: six models composited from their
960 × 720 catalog card renders (infinity cube, figure box,
gift tag box, card tray, CD box, money box), each resized to
480 × 360 with a label under it on a dark background. Panels
are not to a common scale. Rebuild it whenever one of the six
card renders changes:

```sh
python3 - <<'PY'
from PIL import Image, ImageDraw, ImageFont
names = [("Infinity cube", "model-infinity-cube.png"),
         ("Figure box", "model-figure-box.png"),
         ("Gift tag box", "model-gift-tag-box.png"),
         ("Card tray", "model-card-tray.png"),
         ("CD box", "model-cd-box.png"),
         ("Money box", "model-money-box.png")]
cell_w, img_h, label_h, gap, pad = 480, 360, 40, 14, 16
W = pad * 2 + cell_w * 3 + gap * 2
H = pad * 2 + (img_h + label_h) * 2 + gap
img = Image.new("RGB", (W, H), (24, 24, 28))
d = ImageDraw.Draw(img)
font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 25)
for i, (label, fn) in enumerate(names):
    x = pad + (i % 3) * (cell_w + gap)
    y = pad + (i // 3) * (img_h + label_h + gap)
    im = Image.open("docs/assets/" + fn).convert("RGB")
    img.paste(im.resize((cell_w, img_h), Image.LANCZOS), (x, y))
    d.text((x + 4, y + img_h + 6), label, fill="white", font=font)
img.save("docs/assets/hero-collage.png", optimize=True)
PY
```

### hero-assembled.png (1200 × 900)

```sh
xvfb-run -a openscad --export-format png --imgsize=1200,900 \
  --camera=75,87,11,60,0,35,400 -D 'part_to_render="Assembled"' \
  -o docs/assets/hero-assembled.png \
  openscad_scripts/zendrive_u9m_box/zendrive_u9m_box.scad
```

Camera: centered on the assembled box (75, 87, 11), 60° X-rotation,
35° Z-rotation, distance 400. Shows the lid seated in the groove,
the ZenDrive engraving, the grip, and the finger notch.

### calibration-quartet.png (2400 × 600)

The four calibration models side by side, composited from their
960 × 720 catalog card renders (`model-calibration-cube.png`,
`model-temperature-tower.png`, `model-tolerance-test.png`,
`model-first-layer-test.png`): each card render is resized to
600 × 450 and letterboxed into a 600 × 600 panel on its own
background color, so no panel is cropped. The panels are not to a
common scale — a single shared distance would shrink the 20 mm
cube to a speck or crop the 184 mm first-layer test — and the
README does not claim they are. Rebuild it whenever a calibration
card render changes:

```sh
python3 - <<'PY'
from PIL import Image
names = ["model-calibration-cube", "model-temperature-tower",
         "model-tolerance-test", "model-first-layer-test"]
quartet = Image.new("RGB", (2400, 600), (255, 255, 230))
for i, name in enumerate(names):
    im = Image.open(f"docs/assets/{name}.png").convert("RGB")
    panel = Image.new("RGB", (600, 600), im.getpixel((0, 0)))
    panel.paste(im.resize((600, 450), Image.LANCZOS), (0, 75))
    quartet.paste(panel, (i * 600, 0))
quartet.save("docs/assets/calibration-quartet.png", optimize=True)
PY
```

Left to right: 20 mm calibration cube, temperature tower with all
seven embossed labels (190-220) legible, the tolerance test in
its Both preview (hole plate in front, pin strip behind), and the
five first-layer pads (center plus four quadrants).

### model-*.png (960 × 720 each)

Per-model preview renders for the catalog site cards
(`scripts/build_site.py` reads the paths from `models.json`). Same
preview mode and 60°/35° camera as the calibration quartet, one
model per image at per-model distances; the ZenDrive card
reuses `hero-assembled.png` instead of a fourth capture.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,0,60,0,35,90 \
  -o docs/assets/model-calibration-cube.png \
  openscad_scripts/examples/calibration_cube.scad
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,35,60,0,35,280 \
  -o docs/assets/model-temperature-tower.png \
  openscad_scripts/examples/temperature_tower.scad
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,11,2,60,0,35,420 -D 'part_to_render="Both"' \
  -o docs/assets/model-tolerance-test.png \
  openscad_scripts/examples/tolerance_test.scad
```

### model-card-tray.png (960 × 720)

Catalog card render for the trading-card photo tray, Tray part,
same preview mode and 60°/35° camera; distance 500 to frame the
224 × 201 mm tray. The ribbed floors and central finger openings
read as the pale cell interiors (background showing through the
openings), with the thumb scoop dips visible in the wall tops
and the engraved cell numbers on the walls below each cell.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,2,60,0,35,500 -D 'part_to_render="Tray"' \
  -o docs/assets/model-card-tray.png \
  openscad_scripts/card_tray/card_tray.scad
```

### model-figure-box.png (960 × 720)

Catalog card render for the stackable figure storage box, Assembled
view (lid seated, snap tabs visible in the skirt windows, locating
rail recess on top), same preview mode and 60°/35° camera; distance
560 to frame the 208 × 141 × 92 mm assembly.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,46,60,0,35,560 -D 'part_to_render="Assembled"' \
  -o docs/assets/model-figure-box.png \
  openscad_scripts/figure_box/figure_box.scad
```

### model-cd-box.png (960 × 720)

Catalog card render for the CD/DVD spindle box, Box part (spindle,
hub pad, and finger slots visible; the assembled canister is a
plain cylinder with the slots covered), same preview mode and
60°/35° camera; distance 380.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,20,60,0,35,380 -D 'part_to_render="Box"' \
  -o docs/assets/model-cd-box.png \
  openscad_scripts/cd_box/cd_box.scad
```

### model-jar-lid-dispenser.png (960 × 720)

Catalog card render for the mason jar lid dispenser, front view
(dispensing slot, detent rib, and visibility slot visible), same
preview mode; camera azimuth 215° so the front (+Y) faces the
viewer, distance 330.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,50,60,0,215,330 \
  -o docs/assets/model-jar-lid-dispenser.png \
  openscad_scripts/jar_lid_dispenser/jar_lid_dispenser.scad
```

### model-mini-cd-plate.png (960 × 720)

Catalog card render for the stackable mini CD plate (recesses,
flex hubs, finger scoops, corner posts), same preview mode and
60°/35° camera; distance 420.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,4,60,0,35,420 \
  -o docs/assets/model-mini-cd-plate.png \
  openscad_scripts/mini_cd_plate/mini_cd_plate.scad
```

### model-phone-stand-card.png (960 × 720)

Catalog card render for the business card phone stand;
55°/35° camera, distance 190.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=42,27,1,55,0,35,190 \
  -o docs/assets/model-phone-stand-card.png \
  openscad_scripts/phone_stand_card/phone_stand_card.scad
```

### model-money-box.png (960 × 720)

Catalog card render for the snapping money box (Assembled,
lid exploded above the box); 60°/35° camera, distance 340.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=80,35,20,60,0,35,340 \
  -o docs/assets/model-money-box.png \
  openscad_scripts/money_box/money_box.scad
```

### model-card-wallet.png (960 × 720)

Catalog card render for the credit card wallet;
55°/35° camera, distance 210.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=45,29,3,55,0,35,210 \
  -o docs/assets/model-card-wallet.png \
  openscad_scripts/card_wallet/card_wallet.scad
```

### model-push-wallet.png (960 × 720)

Catalog card render for the push wallet (teardrop finger
slot, open mouth); 65°/30° camera, distance 260.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=46,6,29,65,0,30,260 \
  -o docs/assets/model-push-wallet.png \
  openscad_scripts/push_wallet/push_wallet.scad
```

### model-envelope-case.png (960 × 720)

Catalog card render for the envelope bill case (Assembled,
cap above the body); 55°/35° camera, distance 330.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=81,45,10,55,0,35,330 \
  -o docs/assets/model-envelope-case.png \
  openscad_scripts/envelope_case/envelope_case.scad
```

### model-infinity-cube.png (960 × 720)

Catalog card render for the infinity cube; 60°/35° camera,
distance 180.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=20,20,20,60,0,35,180 \
  -o docs/assets/model-infinity-cube.png \
  openscad_scripts/infinity_cube/infinity_cube.scad
```

### model-soak-tube.png (960 × 720)

Catalog card render for the parts soak tube, Assembled view;
60°/35° camera, distance 720 (the tube is 230 mm tall).

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  -D 'part_to_render="Assembled"' \
  --camera=0,0,110,60,0,35,720 \
  -o docs/assets/model-soak-tube.png \
  openscad_scripts/soak_tube/soak_tube.scad
```

### model-honeycomb-panel.png (960 × 720)

Catalog card render for the honeycomb panel, Assembled view
with hook plugged in; 55°/35° camera, distance 420.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  -D 'part_to_render="Assembled"' \
  --camera=100,100,0,55,0,35,420 \
  -o docs/assets/model-honeycomb-panel.png \
  openscad_scripts/honeycomb_panel/honeycomb_panel.scad
```

### model-cup-dispenser.png (960 × 720)

Catalog card render for the cup dispenser, Assembled view;
60°/35° camera, distance 980 (assembled height ~349 mm).

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  -D 'part_to_render="Assembled"' \
  --camera=0,0,175,60,0,35,980 \
  -o docs/assets/model-cup-dispenser.png \
  openscad_scripts/cup_dispenser/cup_dispenser.scad
```

### model-track-connector.png (960 × 720)

Catalog card render for the track connector; 55°/35° camera,
distance 150.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=26,15,0,55,0,35,150 \
  -o docs/assets/model-track-connector.png \
  openscad_scripts/track_connector/track_connector.scad
```

### model-first-layer-test.png (960 × 720)

Catalog card render for the first-layer test; 55°/35° camera,
distance 520 to frame the 184 mm pad spread. The pads are one
layer tall, so they read as flat yellow squares — that is the
model, not a render error.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,0,55,0,35,520 \
  -o docs/assets/model-first-layer-test.png \
  openscad_scripts/examples/first_layer_test.scad
```

### model-vive-xr-elite-dock.png (960 × 720)

Catalog card render for the VIVE XR Elite dock tray, Assembled
view (base with visor saddle and cradle channel, orange
controller wings tabbed into both sides); 55°/35° camera,
distance 760 to frame the 372 × 246 mm assembly.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  -D 'part_to_render="Assembled"' \
  --camera=0,0,10,55,0,35,760 \
  -o docs/assets/model-vive-xr-elite-dock.png \
  openscad_scripts/vive_xr_elite_dock/vive_xr_elite_dock.scad
```

### model-gift-tag-box.png (960 × 720)

Catalog card render for the gift tag box, Assembled view (A slim
preset, lid exploded above the box, debossed placeholder name
reading correctly, thumb notch at the front edge, finger scoop
in the box front wall); 60°/35° camera, distance 300.

```sh
xvfb-run -a openscad --export-format png --imgsize=960,720 \
  --camera=0,0,10,60,0,35,300 -D 'part_to_render="Assembled"' \
  -o docs/assets/model-gift-tag-box.png \
  openscad_scripts/gift_tag_box/gift_tag_box.scad
```

## Planned, not yet captured

- `tolerance-closeup.png`: one tolerance station engaged (needs a
  real print or a closer preview crop).
- `lid-section.svg`: dimensioned cross-section through the groove.
- `export-demo.gif`: a real terminal run of `./scripts/export_stl.sh`
  ending in the six PASS lines (record, do not stage the text).

## Planned visuals (not yet captured)

Content work, not convergence; listed here so the specs survive
outside README source comments:

- `tolerance-closeup.png` — tolerance plate with a pin station
  engaged (or the Both preview cropped to one station, label
  readable), for the README's flip-the-strip paragraph.
- `lid-section.svg` — cross-section through the ZenDrive groove
  showing wall, groove floor, lid, divider top, and the 0.4 mm
  sliding tolerance, for the lid-first warning.
- `export-demo.gif` — a real terminal run of
  `./scripts/export_stl.sh` ending in the PASS lines, for the
  README verification command. The one with real reader value.
