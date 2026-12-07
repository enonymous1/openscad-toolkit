/* Envelope bill case
 *
 * Top-loading pocket for a stack of US bills, like a rigid
 * envelope: bills slide in along the long edge and a snap cap
 * presses over the mouth. A shallow V groove on the front
 * face echoes an envelope flap.
 *
 * Design notes:
 * - Cap retention is compliant ribs inside the cap's front and
 *   back walls pressing on the body faces, segmented along the
 *   length so the cap flexes locally. (The source draft used
 *   two r0.6 mm sphere nubs that barely protruded.)
 * - The V groove is a 0.6 mm emboss, not a cut most of the way
 *   through the front wall.
 * - Capacity is parameterized in bills: pocket depth derives
 *   from bill count at a used-bill thickness, so 50 bills
 *   (about $1000 in twenties) is the default.
 * - Body prints flat on its back; cap prints flat on its
 *   closed end. Assembled shows the cap above the body.
 *
 * Cap retention is render-verified only and has not been
 * test-printed yet: print body and cap once and check the
 * cap grip before trusting it with cash.
 *
 * Printing: both parts flat, no supports. PETG for cap flex.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Part] */
// Which part to render
part_to_render = "Assembled"; // [Body, Cap, Assembled]

/* [Bills] */
// Bill length (US dollar 156)
bill_length = 156; // [100:1:200]
// Bill width (US dollar 66)
bill_width = 66; // [50:1:120]
// Number of bills
bill_count = 50; // [10:5:200]
// Used-bill thickness each
bill_thickness = 0.3; // [0.1:0.05:0.6]

/* [Case] */
// Wall thickness
wall = 2; // [1.2:0.4:4]
// Cap clearance per side
tolerance = 0.3; // [0.1:0.1:0.8]
// Cap depth over the body
cap_depth = 20; // [12:1:40]
// Corner radius
corner_radius = 4; // [2:1:12]

inner_l = bill_length + 2;
inner_h = bill_width + 4;
inner_d = bill_count * bill_thickness;
outer_l = inner_l + 2 * wall;
outer_h = inner_h + wall;
outer_d = inner_d + 2 * wall;
cap_inner_l = outer_l + 2 * tolerance;
cap_inner_d = outer_d + 2 * tolerance;
cap_outer_l = cap_inner_l + 2 * wall;
cap_outer_d = cap_inner_d + 2 * wall;

$fn = 64;

assert(bill_count >= 1, "case must hold at least one bill");
assert(cap_depth < outer_h, "cap must not cover the whole body");
assert(cap_outer_l <= build_volume()[0],
       "case exceeds the P1S build plate");

module body() {
    difference() {
        rounded_box([outer_l, outer_h, outer_d], r = corner_radius);
        // Pocket, open at the top edge.
        translate([wall, wall, wall])
            cube([inner_l, outer_h, inner_d]);
        // Shallow V groove on the front face.
        for (s = [-1, 1])
            translate([outer_l / 2, outer_h - 16, outer_d - 0.6])
                rotate([0, 0, s * 18])
                    translate([s < 0 ? -78 : 0, -1, 0])
                        cube([78, 2, 1.2]);
        // Thumb scoop in the back wall at the mouth.
        translate([outer_l / 2, outer_h + 2, -1])
            cylinder(r = 12, h = wall + 1);
    }
}

module cap() {
    // Print orientation: closed end down, mouth up.
    difference() {
        rounded_box([cap_outer_l, cap_depth, cap_outer_d],
                    r = corner_radius);
        translate([wall, wall, wall])
            cube([cap_inner_l, cap_depth, cap_inner_d]);
    }
    // Compliant ribs inside front and back walls, segmented.
    for (fz = [wall, wall + cap_inner_d])
        for (fx = [0.18, 0.39, 0.61, 0.82])
            translate([cap_outer_l * fx - 9,
                       wall + 3,
                       fz < cap_outer_d / 2 ? fz - 0.1 : fz - 0.4])
                cube([18, cap_depth - wall - 6, 0.5]);
}

if (part_to_render == "Body") {
    body();
} else if (part_to_render == "Cap") {
    cap();
} else if (part_to_render == "Assembled") {
    body();
    translate([(outer_l - cap_outer_l) / 2, outer_h + 8,
               (outer_d - cap_outer_d) / 2])
        cap();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
