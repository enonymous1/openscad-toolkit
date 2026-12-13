/*
First-layer test — five single-layer pads (center + four quadrants)
for checking first-layer and bed-leveling consistency across the
whole plate, e.g. after a hotend swap or a plate change. One
center pad alone cannot tell a plate-seating or leveling problem
from a flow problem; five pads can.

Slicing:
 - Set the initial layer height equal to pad_height (0.2 mm at
   the defaults) so each pad is exactly one layer.
 - No brim, no supports. Bed leveling on, correct plate type
   selected, known-good filament.
 - The model is centered on the origin in X/Y with its base at
   Z = 0, so the slicer centers it on the plate. At the defaults
   (256 mm plate) the quadrant pad centers sit at +/-80 mm and
   the bounding box is 184 x 184 x 0.2 mm.

Reading the result:
 - Lines fused, no gaps, corners flat, all five pads alike:
   good.
 - Gaps between lines, lines look round and barely squished:
   nozzle too high or under-extrusion.
 - Raised ridges between lines, translucent scraped areas:
   nozzle too low or over-extrusion.
 - One corner or side different from the rest: plate seating
   or bed leveling — reseat the plate and rerun leveling
   before changing slicer settings.
 - All five pads show the same defect: flow, temperature,
   adhesion, or Z offset, not leveling.

Test-printed successfully 2026-12-13 on a Bambu Lab P1S after
swapping in a 0.4 mm hardened steel complete hotend: textured
PEI plate, PLA Basic, 0.20 mm Standard profile, bed leveling
on, all five pads clean.
*/

/* [Plate] */
// Build plate size (square), mm. 256 = Bambu Lab P1S.
plate_size = 256; // [120:1:350]
// Distance from plate edge to quadrant pad center, mm.
edge_inset = 48; // [15:1:120]

/* [Pads] */
// Pad width/depth, mm.
pad_size = 24; // [10:1:60]
// Pad height, mm. Match the slicer initial layer height.
pad_height = 0.2; // [0.08:0.02:0.4]

// Quadrant pad center offset from plate center.
offset = plate_size / 2 - edge_inset;

assert(plate_size > 0 && pad_size > 0 && pad_height > 0,
       "dimensions must be positive");
assert(offset > 0,
       "edge_inset must be less than half the plate size");
// Pads stay on the plate: pad outer edge within plate edge.
assert(offset + pad_size / 2 <= plate_size / 2,
       "pads overhang the plate; increase edge_inset or shrink pad_size");
// Quadrant pads clear the center pad (and each other).
assert(offset > pad_size,
       "pads overlap; decrease edge_inset or shrink pad_size");

module pad(cx, cy) {
  translate([cx - pad_size / 2, cy - pad_size / 2, 0])
    cube([pad_size, pad_size, pad_height]);
}

pad(0, 0);
for (sx = [-1, 1], sy = [-1, 1])
  pad(sx * offset, sy * offset);
