/* Snapping money box
 *
 * Slim cash box sized to a US dollar bill with a snap-on lid.
 * Diamond-section snap ridges inside the long walls engage
 * grooves in the lid plug; the 45-degree lead-in prints
 * without supports and releases with a firm pull.
 *
 * Design notes:
 * - Ridges are segmented (three per long side) rather than one
 *   continuous ridge, so the lid flexes locally to snap and
 *   release instead of fighting the full wall length.
 * - The lid is modeled in print orientation (plate down, plug
 *   up) and flips over to seat; Assembled shows it exploded
 *   above the box.
 * - A finger scoop in the lid edge starts the release.
 *
 * Snap force is render-verified only and has not been
 * test-printed yet: print box and lid once in PETG and check
 * the snap before trusting it with cash.
 *
 * Printing: box floor-down, lid plate-down, no supports.
 * PETG for snap flex; PLA works but snaps harder.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Part] */
// Which part to render
part_to_render = "Assembled"; // [Box, Lid, Assembled]

/* [Box] */
// Bill length (US dollar 156)
bill_length = 158; // [100:1:200]
// Bill width (US dollar 66)
bill_width = 68; // [50:1:120]
// Internal height (roughly 50-75 bills at the default)
internal_height = 16; // [8:1:60]
// Wall and floor thickness
wall = 1.6; // [1.2:0.4:4]
// Corner radius
corner_radius = 4; // [2:1:12]

/* [Snap] */
// Lid plug clearance per side
tolerance = 0.3; // [0.1:0.1:0.8]
// Snap ridge protrusion
snap_depth = 0.6; // [0.3:0.1:1.2]
// Lid plug depth
plug_depth = 5; // [3:1:10]

outer_l = bill_length + 2 * wall;
outer_w = bill_width + 2 * wall;
box_h = internal_height + wall;
lid_plate = 2;
ridge_z = box_h - 3;

$fn = 64;

assert(bill_length > 0 && bill_width > 0 && internal_height > 0,
       "box dimensions must be positive");
assert(snap_depth < wall, "snap ridge must not pierce the wall");
assert(outer_l <= build_volume()[0] && outer_w <= build_volume()[1],
       "box exceeds the P1S build plate");

// Diamond-section ridge along x, centered at origin.
module ridge(length) {
    rotate([0, 90, 0]) rotate([0, 0, 45])
        cylinder(h = length, r = snap_depth / sqrt(2) * 2,
                 center = true, $fn = 4);
}

module box() {
    difference() {
        rounded_box([outer_l, outer_w, box_h], r = corner_radius);
        translate([wall, wall, wall])
            rounded_box([bill_length, bill_width, box_h],
                        r = max(corner_radius - wall, 1));
    }
    // Segmented snap ridges inside both long walls.
    for (sy = [wall, outer_w - wall])
        for (fx = [0.22, 0.5, 0.78])
            translate([outer_l * fx, sy, ridge_z])
                ridge(outer_l * 0.18);
}

module lid() {
    // Print orientation: plate down, plug up. Flips to seat.
    plug_l = bill_length - 2 * tolerance;
    plug_w = bill_width - 2 * tolerance;
    difference() {
        union() {
            rounded_box([outer_l, outer_w, lid_plate],
                        r = corner_radius);
            translate([(outer_l - plug_l) / 2,
                       (outer_w - plug_w) / 2, lid_plate])
                difference() {
                    rounded_box([plug_l, plug_w, plug_depth],
                                r = max(corner_radius - wall, 1));
                    translate([wall, wall, -0.1])
                        rounded_box([plug_l - 2 * wall,
                                     plug_w - 2 * wall,
                                     plug_depth + 0.2],
                                    r = max(corner_radius - 2 * wall, 1));
                }
        }
        // Grooves matching the box ridges, at the seated height:
        // plug tip reaches ridge_z when the plate seats on the
        // rim, so groove sits plug_depth - 3 below the tip.
        groove_z = lid_plate + plug_depth - 3;
        for (sy = [(outer_w - plug_w) / 2,
                   (outer_w + plug_w) / 2])
            for (fx = [0.22, 0.5, 0.78])
                translate([outer_l * fx, sy, groove_z])
                    ridge(outer_l * 0.18 + 1);
        // Finger scoop in the front plate edge.
        translate([outer_l / 2, -2, lid_plate / 2])
            cylinder(r = 12, h = lid_plate + 2, center = true);
    }
}

if (part_to_render == "Box") {
    box();
} else if (part_to_render == "Lid") {
    lid();
} else if (part_to_render == "Assembled") {
    box();
    translate([0, outer_w, box_h + 14 + lid_plate + plug_depth])
        rotate([180, 0, 0]) lid();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
