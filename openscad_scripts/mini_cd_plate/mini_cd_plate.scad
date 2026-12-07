/* Stackable mini CD plate
 *
 * Flat plate holding four 80 mm mini CDs in a 2 x 2 grid, each
 * snapped onto a flex hub. Corner posts with alignment nibs let
 * plates stack: the nibs drop into holes in the plate above,
 * and the post height clears the hubs and discs below.
 *
 * Design notes:
 * - The hub lip band sits just above the disc's top face, so
 *   the disc is retained without vertical rattle. Cross cuts
 *   start above the hub base, keeping the four flex quadrants
 *   connected to the plate as one solid.
 * - Hubs are added after the recess cuts and embedded into the
 *   recess floor. Cutting recesses after adding hubs deletes
 *   the hub bases and leaves floating regions in the slicer.
 * - Corner posts are inset from the plate edges with solid
 *   wall around the stacking holes, and the stack pitch is
 *   sized to clear the hub, no more.
 * - Finger scoops face the plate center, inside the plate
 *   outline, for lifting discs off their hubs.
 *
 * Hub snap feel is render-verified only and has not been
 * test-printed yet: print one plate and snap real mini CDs
 * on and off before printing a stack.
 *
 * Printing: flat on the bed, no supports. PLA or PETG; PETG
 * flex hubs survive more disc swaps.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Disc] */
// Disc diameter (mini CD 80; standard 120 will not fit 2 x 2)
disc_diameter = 80; // [50:1:130]
// Center hole diameter
disc_hole = 15; // [10:0.5:25]
// Disc thickness
disc_thickness = 1.2; // [0.8:0.1:2]

/* [Plate] */
// Discs across
cols = 2; // [1:1:3]
// Discs deep
rows = 2; // [1:1:3]
// Margin around and between discs
margin = 6; // [3:1:15]
// Plate thickness
plate_thickness = 2.4; // [1.6:0.4:6]
// Recess depth under each disc
recess_depth = 0.8; // [0.4:0.2:1.6]
// Plate corner radius
corner_radius = 8; // [2:1:20]

/* [Stacking] */
// Stack pitch: post top height, clears hub and disc below
stack_pitch = 6; // [4:0.5:12]
// Alignment nib height above the post
nib_height = 2; // [1:0.5:4]
// Corner post radius
post_radius = 6; // [4:0.5:10]

// --- Calculated values ---
plate_w = cols * disc_diameter + (cols + 1) * margin;
plate_d = rows * disc_diameter + (rows + 1) * margin;
recess_floor_z = plate_thickness - recess_depth;
disc_top_z = recess_floor_z + disc_thickness;
hub_top_z = disc_top_z + 1.2;
post_inset = post_radius + 5;

$fn = 96;

// --- Checks ---
assert(cols >= 1 && rows >= 1, "grid must be at least 1 x 1");
assert(disc_diameter > 0 && disc_hole > 0 && disc_thickness > 0,
       "disc dimensions must be positive");
assert(recess_depth < plate_thickness,
       "recess must not cut through the plate");
assert(stack_pitch > hub_top_z,
       "stack pitch must clear the hub top");
assert(plate_w <= build_volume()[0] && plate_d <= build_volume()[1],
       str("plate ", plate_w, " x ", plate_d,
           " mm exceeds the P1S build plate ",
           build_volume()[0], " x ", build_volume()[1], " mm"));

function centers(count, disc, margin, total) =
    [for (i = [0 : count - 1])
        -total / 2 + margin + disc / 2 + i * (disc + margin)];

module hub() {
    // Flex hub embedded into the recess floor. Lip band bottom
    // sits just above the disc top face.
    hub_base_z = recess_floor_z - 0.4;
    lip_bottom_z = disc_top_z + 0.2;
    difference() {
        union() {
            translate([0, 0, hub_base_z])
                cylinder(h = lip_bottom_z - hub_base_z,
                         d = disc_hole - 0.2);
            translate([0, 0, lip_bottom_z])
                cylinder(h = hub_top_z - lip_bottom_z,
                         d1 = disc_hole + 0.4, d2 = disc_hole - 1);
        }
        // Cross cuts start above the hub base so the quadrants
        // stay connected as one solid.
        translate([0, 0, hub_base_z + 1]) {
            translate([-disc_hole, -1, 0])
                cube([disc_hole * 2, 2, hub_top_z]);
            translate([-1, -disc_hole, 0])
                cube([2, disc_hole * 2, hub_top_z]);
        }
        cylinder(d = 5, h = hub_top_z + 2, center = true);
    }
}

module plate() {
    union() {
        difference() {
            union() {
                translate([-plate_w / 2, -plate_d / 2, 0])
                    rounded_box([plate_w, plate_d, plate_thickness],
                                r = corner_radius);
                // Corner posts with alignment nibs.
                for (sx = [-1, 1], sy = [-1, 1])
                    translate([sx * (plate_w / 2 - post_inset),
                               sy * (plate_d / 2 - post_inset), 0]) {
                        cylinder(r = post_radius, h = stack_pitch);
                        translate([0, 0, stack_pitch])
                            cylinder(r1 = 3, r2 = 2, h = nib_height);
                    }
            }
            // Disc recesses and finger scoops.
            for (x = centers(cols, disc_diameter, margin, plate_w),
                 y = centers(rows, disc_diameter, margin, plate_d)) {
                translate([x, y, recess_floor_z])
                    cylinder(d = disc_diameter + 1,
                             h = recess_depth + 1);
                // Scoop toward the plate center, inside the
                // plate outline, floor left intact.
                dir = atan2(-y, -x);
                translate([x + (disc_diameter / 2) * cos(dir),
                           y + (disc_diameter / 2) * sin(dir),
                           recess_floor_z])
                    cylinder(r = 10, h = plate_thickness);
            }
            // Stacking holes in the post bottoms.
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx * (plate_w / 2 - post_inset),
                           sy * (plate_d / 2 - post_inset), -0.1])
                    cylinder(r1 = 3.4, r2 = 2.6,
                             h = nib_height + 0.6);
        }
        // Hubs after the recess cuts, embedded in the floor.
        for (x = centers(cols, disc_diameter, margin, plate_w),
             y = centers(rows, disc_diameter, margin, plate_d))
            translate([x, y, 0]) hub();
    }
}

plate();
