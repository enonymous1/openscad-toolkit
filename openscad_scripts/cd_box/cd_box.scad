/* CD/DVD spindle box with deep slip-on lid
 *
 * Storage canister for standard 120 mm discs (or 80 mm mini
 * discs via the disc_size selector): a spindle base with two
 * finger slots and a deep lid whose skirt covers the slots
 * completely when closed, so the stack is enclosed rather than
 * exposed through an open band. For a 30-disc mini box, pick
 * Mini and set capacity to 30.
 *
 * Design notes:
 * - The bottom disc rests on a raised hub pad, not flat on the
 *   floor across its whole face.
 * - Finger slots have rounded bottoms starting just above the
 *   floor, so nearly the whole stack can be gripped at the edge.
 * - The lid is retained by compliant ribs inside its skirt, not
 *   full-circumference friction: the skirt has honest radial
 *   clearance and only the ribs touch, flexing as they engage.
 *   Ribs sit away from the finger slots so they always land on
 *   solid wall.
 * - The lid is modeled in print orientation (plate on the bed,
 *   skirt up, like a bowl) and flips over to seat on the base.
 *
 * The lid fit is render-verified only and has not been
 * test-printed yet: print a short base ring and the lid first
 * (or scale capacity down) and check the rib engagement before
 * committing to the full base.
 *
 * Printing: base upright, lid plate-down, no supports either way.
 * PLA or PETG.
 */

use <../lib/printer.scad>;

/* [Part] */
// Select which part to render for STL export. "Assembled" is a
// preview only: export Box and Lid separately.
part_to_render = "Box"; // [Box, Lid, Assembled]

/* [Capacity] */
// Number of discs the stack height is sized for
capacity = 25; // [5:1:100]

/* [Disc] */
// Disc size preset; Custom uses disc_diameter below
disc_size = "Standard"; // [Standard, Mini, Custom]
// Disc diameter for the Custom preset
disc_diameter = 120; // [50:1:130]
// Center hole diameter
disc_hole = 15; // [10:0.5:25]
// Disc thickness
disc_thickness = 1.2; // [0.8:0.1:2]
// Radial clearance between disc edge and the inner wall
disc_clearance = 1.5; // [0.5:0.25:4]

/* [Box] */
// Outer wall thickness
wall_thickness = 2.4; // [1.2:0.4:6]
// Floor thickness
floor_thickness = 2.4; // [1.2:0.4:6]
// Raised hub pad height under the stack
hub_pad_height = 1.2; // [0:0.4:4]
// Hub pad diameter
hub_pad_diameter = 34; // [20:1:60]
// Headroom between the top disc and the rim
headroom = 6; // [2:1:20]
// Finger slot width
slot_width = 30; // [15:1:50]
// Slot bottom height above the floor top
slot_bottom = 4; // [1:1:20]

/* [Lid] */
// Radial clearance between lid skirt and the base wall
fit_clearance = 0.4; // [0.1:0.1:1]
// Lid skirt wall thickness
skirt_thickness = 2.0; // [1.2:0.4:6]
// Lid plate thickness
plate_thickness = 2.4; // [1.2:0.4:6]
// How far the rib tips protrude past the skirt clearance
rib_interference = 0.2; // [0:0.1:0.6]

// --- Calculated values ---
effective_disc_diameter = disc_size == "Standard" ? 120
    : disc_size == "Mini" ? 80
    : disc_size == "Custom" ? disc_diameter
    : assert(false, str("unknown disc_size: ", disc_size));
inner_dia = effective_disc_diameter + 2 * disc_clearance;
outer_dia = inner_dia + 2 * wall_thickness;
stack_height = capacity * disc_thickness;
rim_z = floor_thickness + hub_pad_height + stack_height + headroom;
slot_bottom_z = floor_thickness + slot_bottom;
spindle_dia = disc_hole - 0.6;

// The seated skirt reaches down to this height, covering the
// finger slots with margin.
skirt_bottom_z = slot_bottom_z - 2;
skirt_depth = rim_z - skirt_bottom_z;
lid_inner_dia = outer_dia + 2 * fit_clearance;
lid_outer_dia = lid_inner_dia + 2 * skirt_thickness;
lid_h = skirt_depth + plate_thickness;
grip_rib_r = 1;

$fn = 128;

// --- Checks ---
assert(capacity >= 1, "capacity must be at least 1");
assert(effective_disc_diameter > 0 && disc_hole > 0 && disc_thickness > 0,
       "disc dimensions must be positive");
assert(spindle_dia > 0, "disc hole too small for a spindle");
assert(slot_width < effective_disc_diameter, "slot must be narrower than a disc");
assert(skirt_bottom_z > 0, "slot bottom too low for the lid skirt");
assert(outer_dia <= build_volume()[0] && outer_dia <= build_volume()[1],
       str("box diameter ", outer_dia,
           " mm exceeds the P1S build plate"));
assert(lid_outer_dia + 2 * grip_rib_r <= build_volume()[0],
       str("lid diameter ", lid_outer_dia + 2 * grip_rib_r,
           " mm exceeds the P1S build plate"));
assert(rim_z <= build_volume()[2] && lid_h <= build_volume()[2],
       "part height exceeds the P1S build volume");

module draw_box() {
    union() {
        difference() {
            cylinder(h = rim_z, d = outer_dia);
            // Hollow interior.
            translate([0, 0, floor_thickness])
                cylinder(h = rim_z, d = inner_dia);
            // Finger slots: open at the rim, rounded bottoms.
            for (side = [0, 180])
                rotate([0, 0, side]) {
                    translate([inner_dia / 2 - 10, -slot_width / 2,
                               slot_bottom_z + slot_width / 2])
                        cube([wall_thickness + 12, slot_width,
                              rim_z]);
                    translate([outer_dia / 2, 0,
                               slot_bottom_z + slot_width / 2])
                        rotate([0, 90, 0])
                            cylinder(h = wall_thickness + 12,
                                     d = slot_width, center = true);
                }
        }
        // Raised hub pad the stack rests on.
        translate([0, 0, floor_thickness])
            cylinder(h = hub_pad_height, d = hub_pad_diameter);
        // Central spindle with a chamfered tip, ending below the
        // rim so the lid plate clears it.
        cylinder(h = rim_z - 5, d = spindle_dia);
        translate([0, 0, rim_z - 5])
            cylinder(h = 3, d1 = spindle_dia, d2 = spindle_dia - 4);
    }
}

module draw_lid() {
    // Print orientation: plate on the bed, skirt up. Seated, it
    // flips over the base with the plate underside at the rim.
    union() {
        difference() {
            union() {
                cylinder(h = lid_h, d = lid_outer_dia);
                // Grip ribs around the outside.
                for (a = [0 : 15 : 345])
                    rotate([0, 0, a])
                        translate([lid_outer_dia / 2, 0, 0])
                            cylinder(h = lid_h, r = grip_rib_r, $fn = 24);
            }
            // Skirt cavity.
            translate([0, 0, plate_thickness])
                cylinder(h = lid_h, d = lid_inner_dia);
        }
        // Compliant retention ribs inside the skirt, near the
        // skirt's free edge (the top in print orientation, the
        // bottom when seated). Angles avoid the finger slots at
        // 0/180 degrees so every rib lands on solid wall. Rib
        // tips protrude rib_interference past the base wall and
        // flex as the lid seats.
        rib_depth = fit_clearance + rib_interference + 0.6;
        for (a = [45, 90, 135, 225, 270, 315])
            rotate([0, 0, a])
                translate([lid_inner_dia / 2 - rib_depth + 0.6,
                           -1.5, lid_h - 12])
                    cube([rib_depth, 3, 10]);
    }
}

if (part_to_render == "Box") {
    draw_box();
} else if (part_to_render == "Lid") {
    draw_lid();
} else if (part_to_render == "Assembled") {
    draw_box();
    translate([0, 0, rim_z + plate_thickness])
        rotate([180, 0, 0]) draw_lid();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
