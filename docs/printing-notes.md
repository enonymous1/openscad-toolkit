# Printing notes

Per-model printing guidance for openscad-toolkit, moved out of
the README so it can grow with the catalog. Start with the
calibration prints, and print each model's test piece before
committing to a full print.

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
