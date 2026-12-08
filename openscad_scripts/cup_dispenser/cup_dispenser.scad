/* Paper cup dispenser, freestanding
 *
 * Top-loading tube on a stand: cups nest lip-up in the tube,
 * the bottom cup's lip rests on a detent ring, and a downward
 * pull flexes the paper lip past the ring to vend one cup
 * into the open space under the tube. Defaults suit 9 oz
 * cups (lip about 76 mm, about 95 mm tall); measure your
 * cups -- lip diameter is the dimension that sets the vend.
 *
 * Design notes:
 * - The detent is a chamfered inward ring, not fingers: a
 *   paper cup lip flexes past it on a firm pull and springs
 *   back, while the stack's weight alone will not push a cup
 *   through. Rigid plastic cups will not vend this way.
 * - The stand is a separate part: base ring, three columns,
 *   and a collar the tube's flange rests in. The open space
 *   under the tube is one cup tall plus grab room, which is
 *   what makes bottom vending work freestanding.
 * - A loading funnel at the tube top guides a fresh stack in
 *   without catching lips on the rim.
 *
 * Render-verified only, not test-printed yet: print the tube
 * short (tube_height 120) and vend real cups before
 * committing to full height. If cups fall through, shrink
 * detent_opening; if they tear, open it up.
 *
 * Printing: tube upright, stand upright, no supports. PETG
 * flexes better at the detent and shrugs off splashes.
 */

use <../lib/printer.scad>;

/* [Cup] */
// Cup lip (top rim) diameter; 9 oz is about 76
cup_lip_diameter = 76; // [55:1:110]
// Cup height; sets the stand clearance
cup_height = 95; // [60:5:160]
// Radial clearance between cup lip and tube wall
clearance = 1; // [0.5:0.25:3]

/* [Tube] */
// Tube height; a nested stack adds roughly 7 mm per cup
tube_height = 220; // [120:10:250]
// Wall thickness
wall_thickness = 2.4; // [1.6:0.4:4]
// Detent ring opening; smaller holds harder
detent_opening = 72; // [50:1:105]

/* [Stand] */
// Base ring outer diameter
base_diameter = 120; // [90:5:180]
// Extra clearance under the tube beyond one cup height
grab_clearance = 20; // [10:5:50]

/* [Output] */
part_to_render = "Tube"; // [Tube, Stand, Assembled]

// --- Calculated values ---
inner_dia = cup_lip_diameter + 2 * clearance;
outer_dia = inner_dia + 2 * wall_thickness;
flange_dia = outer_dia + 16;
collar_inner = outer_dia + 1.2;
collar_outer = collar_inner + 12;
stand_height = cup_height + grab_clearance + 12;
column_r = collar_outer / 2 - 4;

assert(detent_opening < cup_lip_diameter,
       "detent_opening must be smaller than the cup lip or cups fall through");
assert(detent_opening > cup_lip_diameter - 12,
       "detent_opening more than 12 mm under the lip will tear cups");
assert(tube_height <= build_volume()[2],
       "tube_height exceeds the build height");
assert(base_diameter <= build_volume()[0] &&
       stand_height <= build_volume()[2],
       "stand exceeds the build volume");
assert(flange_dia > collar_inner,
       "flange must be wider than the collar opening");

$fn = 96;

module tube() {
    difference() {
        union() {
            cylinder(h = tube_height, d = outer_dia);
            // Resting flange near the bottom, sits in the collar.
            translate([0, 0, 8])
                cylinder(h = 5, d = flange_dia);
            // Loading funnel at the top.
            translate([0, 0, tube_height])
                cylinder(h = 10, d1 = outer_dia, d2 = outer_dia + 14);
        }
        // Hollow interior.
        translate([0, 0, -0.1])
            cylinder(h = tube_height + 10.2, d = inner_dia);
    }
    // Detent ring at the bottom: chamfered inward lip.
    difference() {
        cylinder(h = 6, d = inner_dia);
        translate([0, 0, -0.1])
            cylinder(h = 3.1, d1 = detent_opening + 4,
                     d2 = detent_opening);
        translate([0, 0, 3])
            cylinder(h = 3.1, d1 = detent_opening,
                     d2 = detent_opening + 6);
    }
}

module stand() {
    // Base ring.
    difference() {
        cylinder(h = 6, d = base_diameter);
        translate([0, 0, -0.1])
            cylinder(h = 6.2, d = base_diameter - 24);
    }
    // Three columns, embedded into base ring and collar so
    // the union is one closed mesh, not face-touching parts.
    for (angle = [90, 210, 330])
        rotate([0, 0, angle])
            translate([column_r - 6, -6, 0])
                cube([12, 12, stand_height]);
    // Collar ring the tube flange rests in.
    translate([0, 0, stand_height - 12])
        difference() {
            cylinder(h = 12, d = collar_outer);
            translate([0, 0, -0.1])
                cylinder(h = 12.2, d = collar_inner);
        }
}

if (part_to_render == "Tube") {
    tube();
} else if (part_to_render == "Stand") {
    stand();
} else if (part_to_render == "Assembled") {
    stand();
    // Tube flange resting on the collar.
    translate([0, 0, stand_height - 8])
        tube();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
