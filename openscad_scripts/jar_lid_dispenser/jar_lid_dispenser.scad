/* Mason jar lid dispenser
 *
 * Gravity-fed tower for flat canning lids: lids stack inside,
 * and the bottom one vends out the front slot with a push from
 * the back finger slot and a tug past the detent ribs.
 *
 * Defaults suit regular-mouth flat lids (about 71 mm across);
 * set lid_diameter to about 87 for wide-mouth. Measure your
 * lids first if you can: diameter and rim height set the slot,
 * and how your lids nest sets the vend feel.
 *
 * Design notes:
 * - The dispensing slot cuts only the front of the wall. The
 *   back half of the annulus stays, connecting tower to base;
 *   a full cross-section slot would sever the two.
 * - Detent ribs stand on the floor at the slot's front corners,
 *   tied into the slot roof, protruding into the lid's path.
 *   The lid flexes past them; they hold the stack otherwise.
 * - The back finger slot lets you push the bottom lid forward.
 *   A hole in the floor would only lift the whole stack.
 * - Slot height is one lid plus clearance, asserted below two
 *   lid thicknesses so two cannot vend at once.
 *
 * The vend action is render-verified only and has not been
 * test-printed yet: print a short tower (tower_height 40) and
 * try a handful of real lids before committing to full height.
 * Flat lids nest, so if yours stick, raise slot_clearance or
 * lower detent_protrusion.
 *
 * Printing: upright, no supports. The slot roof bridges the
 * front opening; the P1S handles that span in PLA or PETG.
 */

use <../lib/printer.scad>;

/* [Lid] */
// Lid diameter (regular mouth ~71, wide mouth ~87)
lid_diameter = 71; // [50:1:110]
// Lid rim height
lid_thickness = 2.8; // [1.5:0.1:20]

/* [Tower] */
// Total tower height; capacity is roughly height / lid thickness
tower_height = 100; // [40:5:240]
// Wall thickness
wall_thickness = 2.4; // [1.2:0.4:6]
// Floor thickness
floor_thickness = 2.4; // [1.2:0.4:6]
// Radial clearance between lid edge and inner wall
lid_clearance = 0.75; // [0.25:0.25:3]
// Extra slot height above one lid
slot_clearance = 0.8; // [0.2:0.2:3]
// How far the detent ribs protrude into the lid's path
detent_protrusion = 0.6; // [0:0.2:1.6]
// Visibility slot width
visibility_slot_width = 12; // [6:1:24]

// --- Calculated values ---
inner_dia = lid_diameter + 2 * lid_clearance;
outer_dia = inner_dia + 2 * wall_thickness;
flange_dia = outer_dia + 10;
flange_h = 3;
slot_h = lid_thickness + slot_clearance;
slot_top_z = floor_thickness + slot_h;

$fn = 128;

// --- Checks ---
assert(lid_diameter > 0 && lid_thickness > 0,
       "lid dimensions must be positive");
assert(slot_h < 2 * lid_thickness,
       "slot must be under two lid thicknesses or two vend at once");
assert(tower_height > slot_top_z + 20,
       "tower too short for the slot and visibility window");
assert(flange_dia <= build_volume()[0]
       && flange_dia <= build_volume()[1],
       str("base flange ", flange_dia,
           " mm exceeds the P1S build plate"));
assert(tower_height <= build_volume()[2],
       "tower height exceeds the P1S build volume");

module dispenser() {
    difference() {
        union() {
            cylinder(h = tower_height, d = outer_dia);
            cylinder(h = flange_h, d = flange_dia);
        }
        // Storage shaft.
        translate([0, 0, floor_thickness])
            cylinder(h = tower_height, d = inner_dia);
        // Loading funnel at the top rim.
        translate([0, 0, tower_height - 3])
            cylinder(h = 3.1, d1 = inner_dia, d2 = inner_dia + 4);
        // Front dispensing slot: front segment only, back half
        // of the annulus keeps tower and base connected.
        translate([-(inner_dia / 2 + 2), -2, floor_thickness])
            cube([inner_dia + 4, outer_dia, slot_h]);
        // Back finger slot to push the bottom lid forward,
        // with a rounded top.
        translate([-10, -outer_dia / 2 - 2, floor_thickness])
            cube([20, wall_thickness + 8, slot_h + 8]);
        translate([0, -outer_dia / 2, floor_thickness + slot_h + 8])
            rotate([90, 0, 0])
                cylinder(h = wall_thickness + 12, d = 20,
                         center = true);
        // Front visibility slot with rounded ends.
        vis_bottom = slot_top_z + 10;
        vis_top = tower_height - 12;
        translate([-visibility_slot_width / 2, inner_dia / 2 - 4,
                   vis_bottom])
            cube([visibility_slot_width, wall_thickness + 8,
                  vis_top - vis_bottom]);
        for (z = [vis_bottom, vis_top])
            translate([0, outer_dia / 2, z])
                rotate([90, 0, 0])
                    cylinder(h = wall_thickness + 12,
                             d = visibility_slot_width,
                             center = true);
    }
    // Detent ribs at the slot's front corners: standing on the
    // floor, tied into the slot roof, centers on the inner wall
    // circle so they protrude into the lid's path.
    rib_r = detent_protrusion + 1.4;
    for (side = [-1, 1])
        translate([side * (inner_dia / 2) * sin(38),
                   (inner_dia / 2) * cos(38), 0])
            cylinder(h = slot_top_z + 2, r = rib_r);
}

dispenser();
