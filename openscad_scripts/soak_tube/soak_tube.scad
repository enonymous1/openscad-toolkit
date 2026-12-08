/* Parts soak tube
 *
 * Tall, narrow, watertight tube with a snap lid for soaking a
 * long part in solvent: degreasing hardware, dissolving carbon
 * and lead buildup, or any overnight soak a jar is too short
 * for. Defaults suit a part about 42 mm across and 215 mm
 * long; measure yours and set part_diameter / part_length --
 * clearance is added for you, it is not baked into the numbers.
 *
 * Design notes:
 * - The lid is not optional decoration: an open tube of solvent
 *   evaporates, fumes, and spills if knocked. The cap skirt
 *   slips over the rim with compliant ribs, like the CD box.
 * - A fill-line groove on the outside marks the height that
 *   just covers a part_length part, so you can fill without
 *   dunking and guessing.
 * - The flared base keeps a 230 mm tube of liquid from tipping;
 *   the flare is part of the floor, not a separate stand.
 * - Watertightness is a print-settings property, not just
 *   geometry: PETG (not PLA) for solvent resistance, 5-6 wall
 *   loops, concentric bottom pattern, hot and slow outer walls.
 *   PLA softens in harsh solvents and warps in a heated bath.
 *   Check what your solvent does to your part's finish too --
 *   CLR, for example, attacks aluminum and some coatings.
 *
 * Render-verified only, not test-printed yet: print a short
 * tube (part_length 40) in PETG, fill it with water overnight,
 * and check for seepage before trusting it with solvent.
 *
 * Printing: tube upright, lid plate-down. No supports. A tall
 * tube wobbles as it grows; a brim helps.
 */

use <../lib/printer.scad>;

/* [Part] */
// Diameter of the part being soaked
part_diameter = 42; // [20:1:120]
// Length of the part being soaked
part_length = 215; // [40:5:235]
// Radial clearance between part and inner wall
clearance = 1; // [0.5:0.25:4]
// Headroom above the part, under the lid
headroom = 10; // [4:1:40]

/* [Tube] */
// Wall thickness; 4 mm with 5-6 wall loops stays watertight
wall_thickness = 4; // [2.4:0.4:8]
// Floor thickness
base_thickness = 5; // [3:0.5:10]
// Extra base diameter beyond the tube, for stability
base_flare = 25; // [0:1:60]
// Fill-line groove depth (0 disables)
fill_line_depth = 0.6; // [0:0.2:1.2]

/* [Lid] */
// Radial clearance between tube rim and lid skirt
lid_clearance = 0.3; // [0.1:0.1:1]
// How far the lid skirt slips over the rim
skirt_depth = 15; // [8:1:30]
// Lid top thickness
lid_top = 3; // [2:0.5:6]

/* [Output] */
part_to_render = "Tube"; // [Tube, Lid, Assembled]

// --- Calculated values ---
inner_dia = part_diameter + 2 * clearance;
outer_dia = inner_dia + 2 * wall_thickness;
base_dia = outer_dia + base_flare;
tube_height = base_thickness + part_length + headroom;
fill_line_z = base_thickness + part_length;
lid_inner_dia = outer_dia + 2 * lid_clearance;
lid_outer_dia = lid_inner_dia + 2 * wall_thickness;
lid_height = skirt_depth + lid_top;

assert(part_diameter > 0 && part_length > 0,
       "part dimensions must be positive");
assert(wall_thickness >= 2.4,
       "wall_thickness under 2.4 mm will not stay watertight");
assert(fill_line_depth < wall_thickness,
       "fill_line_depth must be shallower than the wall");
assert(base_dia <= build_volume()[0],
       str("base diameter ", base_dia, " mm exceeds the ",
           build_volume()[0], " mm build plate"));
assert(tube_height <= build_volume()[2],
       str("tube height ", tube_height, " mm exceeds the ",
           build_volume()[2], " mm build height; shorten ",
           "part_length or headroom"));
assert(lid_outer_dia <= build_volume()[0],
       "lid diameter exceeds the build plate");

$fn = 96;

module tube() {
    difference() {
        union() {
            // Flared base, part of the floor.
            cylinder(h = base_thickness, d = base_dia);
            // Tube wall with a chamfered rim.
            cylinder(h = tube_height - 1.5, d = outer_dia);
            translate([0, 0, tube_height - 1.5])
                cylinder(h = 1.5, d1 = outer_dia,
                         d2 = outer_dia - 2);
        }
        // Hollow interior, floor stays solid.
        translate([0, 0, base_thickness])
            cylinder(h = tube_height, d = inner_dia);
        // Fill-line groove around the outside.
        if (fill_line_depth > 0)
            translate([0, 0, fill_line_z - 0.75])
                difference() {
                    cylinder(h = 1.5, d = outer_dia + 2);
                    cylinder(h = 1.5,
                             d = outer_dia - 2 * fill_line_depth);
                }
    }
}

module lid() {
    // Modeled in print orientation: top plate down, skirt up.
    difference() {
        cylinder(h = lid_height, d = lid_outer_dia);
        translate([0, 0, lid_top])
            cylinder(h = lid_height, d = lid_inner_dia);
    }
    // Compliant grip ribs inside the skirt.
    for (angle = [0 : 30 : 330])
        rotate([0, 0, angle])
            translate([lid_inner_dia / 2 - 0.4, -1, lid_top])
                cube([0.8, 2, skirt_depth - 2]);
}

if (part_to_render == "Tube") {
    tube();
} else if (part_to_render == "Lid") {
    lid();
} else if (part_to_render == "Assembled") {
    tube();
    // Lid flipped and seated on the rim.
    translate([0, 0, tube_height + lid_top])
        rotate([180, 0, 0])
            lid();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
