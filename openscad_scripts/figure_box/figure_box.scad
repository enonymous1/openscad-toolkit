/* Stackable figure storage box with snap lid
 *
 * A grid box for small vinyl figures (Blizzard Mystery Mini /
 * "Cute But Deadly" sized: roughly 63-76 mm tall), with a lid that
 * snaps onto the box and a locating rail on the lid top, so units
 * stack box -> lid -> box. The lid is the bridge between units:
 * without it there is nothing for the next box to locate in.
 *
 * How the stack works:
 * - The lid skirt slips over the box rim. Tabs on the box's long
 *   sides click into windows in the skirt; flex the skirt outward
 *   at the bottom edge to release. The tabs have a chamfered
 *   underside as a lead-in and a flat top for retention.
 * - Ribs under the lid plate rest on the rim and divider tops, so
 *   the plate sits rib_depth above the rim and tall figures keep
 *   their headroom. The ribs also make the lid printable: skirt
 *   and ribs sit on the bed and the plate bridges only between
 *   ribs, never across the whole box.
 * - The rail ring on the lid top receives the next box's base
 *   with a small clearance. Stacking is gravity plus the rail;
 *   only the lid-to-box joint snaps.
 *
 * Defaults (3 x 2 grid, 65 mm cells) suit figures up to about
 * 60 mm across the base/pose and 76 mm tall. Measure your widest
 * and tallest figure and adjust cell_width / cell_depth /
 * cell_height; the asserts fail loudly if the result outgrows the
 * P1S build plate. The snap fit is render-verified only and has
 * not been test-printed yet: print a 1 x 1 box and lid first and
 * check the click before committing to a full box.
 *
 * Printing: box upright, lid skirt-and-ribs down, no supports
 * either way. PLA or PETG; the snap tabs flex, so PETG survives
 * more lid cycles.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Part] */
// Select which part to render for STL export. "Assembled" is a
// preview only: export Box and Lid separately.
part_to_render = "Box"; // [Box, Lid, Assembled]

/* [Grid Layout] */
// Cells across; 1 for a cheap test print
cols = 3; // [1:1:6]
// Cells deep; 1 for a cheap test print
rows = 2; // [1:1:6]

/* [Cell] */
// Internal cell width; measure your widest figure and add clearance
cell_width = 65; // [30:1:120]
// Internal cell depth
cell_depth = 65; // [30:1:120]
// Internal cell height, floor top to rim
cell_height = 78; // [30:1:200]

/* [Box] */
// Outer wall thickness
wall_thickness = 2.4; // [1.2:0.4:6]
// Divider thickness between cells
divider_thickness = 1.6; // [0.8:0.4:6]
// Floor thickness
floor_thickness = 2.0; // [0.8:0.4:6]
// Outside corner radius
corner_radius = 5; // [1:0.5:15]

/* [Lid and Stacking] */
// Clearance per side between lid skirt/rail and the box
fit_clearance = 0.3; // [0.1:0.05:1]
// Lid skirt wall thickness
skirt_thickness = 2.0; // [1.2:0.4:6]
// How far the skirt overlaps the box rim when seated
skirt_overlap = 12; // [6:1:30]
// Rib depth under the lid plate (headroom above the rim)
rib_depth = 6; // [2:1:20]
// Lid plate thickness
plate_thickness = 2.4; // [1.2:0.4:6]
// Height of the locating rail on the lid top
rail_height = 4; // [2:1:15]
// Snap tab protrusion from the box wall
tab_protrusion = 1.2; // [0.6:0.2:3]

// --- Calculated values ---
total_w = cols * cell_width + (cols - 1) * divider_thickness
    + 2 * wall_thickness;
total_d = rows * cell_depth + (rows - 1) * divider_thickness
    + 2 * wall_thickness;
box_h = floor_thickness + cell_height;

lid_w = total_w + 2 * (fit_clearance + skirt_thickness);
lid_d = total_d + 2 * (fit_clearance + skirt_thickness);
skirt_depth = skirt_overlap + rib_depth;
lid_h = skirt_depth + plate_thickness + rail_height;

// Snap tabs: two per long side, centered on the outer cells.
tab_width = 24;
tab_height = 4;
tab_z = box_h - skirt_overlap + 4;  // tab bottom, box coordinates
tab_xs = cols == 1 ? [0]
    : [-(total_w / 2 - wall_thickness - cell_width / 2),
       total_w / 2 - wall_thickness - cell_width / 2];

// --- Checks ---
assert(cols >= 1 && rows >= 1, "grid must be at least 1 x 1");
assert(cell_width > 0 && cell_depth > 0 && cell_height > 0,
       "cell dimensions must be positive");
assert(wall_thickness > 0 && divider_thickness > 0
       && floor_thickness > 0, "box thicknesses must be positive");
assert(fit_clearance > 0 && skirt_thickness > 0,
       "lid fit values must be positive");
assert(tab_protrusion > fit_clearance,
       "snap tab must protrude past the skirt clearance to click");
assert(skirt_overlap > tab_height + 4,
       "skirt must overlap the rim past the snap tabs");
assert(total_w <= build_volume()[0] && total_d <= build_volume()[1],
       str("box footprint ", total_w, " x ", total_d,
           " mm exceeds the P1S build plate ",
           build_volume()[0], " x ", build_volume()[1], " mm"));
assert(lid_w <= build_volume()[0] && lid_d <= build_volume()[1],
       str("lid footprint ", lid_w, " x ", lid_d,
           " mm exceeds the P1S build plate ",
           build_volume()[0], " x ", build_volume()[1], " mm"));
assert(box_h <= build_volume()[2] && lid_h <= build_volume()[2],
       "part height exceeds the P1S build volume");

// Centered rounded box: footprint centered on the origin, base z=0.
module cbox(w, d, h, r) {
    translate([-w / 2, -d / 2, 0]) rounded_box([w, d, h], r = r);
}

// Hollow ring: outer rounded box minus an inner rounded box.
module ring(w, d, h, r, wall) {
    difference() {
        cbox(w, d, h, r);
        translate([0, 0, -1])
            cbox(w - 2 * wall, d - 2 * wall, h + 2, max(r - wall, 0.5));
    }
}

// Cell center coordinates along one axis.
function centers(count, cell, divider, wall, total) =
    [for (i = [0 : count - 1])
        -total / 2 + wall + cell / 2 + i * (cell + divider)];

module snap_tab() {
    // Profile in the YZ plane, extruded along X: flat top for
    // retention, 45-degree underside as the lead-in that flexes
    // the lid skirt outward while seating. Local origin at the
    // wall face, tab bottom; +Y points out of the wall.
    rotate([0, 90, 0])
        linear_extrude(height = tab_width, center = true)
            polygon([
                [0, -1],                       // embedded in the wall
                [0, 0],
                [-tab_protrusion, tab_protrusion],  // 45-degree lead-in
                [-tab_height, tab_protrusion],
                [-tab_height, -1],
            ]);
}

module draw_box() {
    union() {
        difference() {
            cbox(total_w, total_d, box_h, corner_radius);
            for (x = centers(cols, cell_width, divider_thickness,
                             wall_thickness, total_w),
                 y = centers(rows, cell_depth, divider_thickness,
                             wall_thickness, total_d))
                translate([x, y, floor_thickness])
                    cbox(cell_width, cell_depth, cell_height + 1,
                         corner_radius - 1);
        }
        // Snap tabs on both long sides.
        for (x = tab_xs, side = [-1, 1])
            translate([x, side * total_d / 2, tab_z])
                scale([1, side, 1]) snap_tab();
    }
}

module lid_ribs() {
    // Rib grid under the plate: lines over the walls/dividers
    // (which it rests on) plus lines over the cell centers (which
    // halve the plate's bridge span). Local z: rib bottoms at
    // skirt_overlap, plate underside at skirt_depth.
    rib_w = 2.4;
    xs = concat(
        [-(total_w / 2 - wall_thickness / 2),
         total_w / 2 - wall_thickness / 2],
        [for (i = [1 : cols - 1])
            -total_w / 2 + wall_thickness + i * cell_width
            + (i - 0.5) * divider_thickness],
        centers(cols, cell_width, divider_thickness,
                wall_thickness, total_w));
    ys = concat(
        [-(total_d / 2 - wall_thickness / 2),
         total_d / 2 - wall_thickness / 2],
        [for (i = [1 : rows - 1])
            -total_d / 2 + wall_thickness + i * cell_depth
            + (i - 0.5) * divider_thickness],
        centers(rows, cell_depth, divider_thickness,
                wall_thickness, total_d));
    // Ribs extend 1 mm into the plate: solids that only touch at a
    // face union into a non-closed mesh.
    translate([0, 0, skirt_overlap]) {
        for (x = xs)
            translate([x - rib_w / 2, -total_d / 2, 0])
                cube([rib_w, total_d, rib_depth + 1]);
        for (y = ys)
            translate([-total_w / 2, y - rib_w / 2, 0])
                cube([total_w, rib_w, rib_depth + 1]);
    }
}

module draw_lid() {
    // Modeled in print orientation: skirt and ribs on the bed,
    // plate above them, locating rail on top. Seated on the box,
    // local z=0 sits skirt_overlap below the rim.
    difference() {
        union() {
            // Skirt, extended into the plate so the union is a
            // closed mesh rather than face-touching solids.
            ring(lid_w, lid_d, skirt_depth + plate_thickness / 2,
                 corner_radius + fit_clearance + skirt_thickness,
                 skirt_thickness);
            // Plate.
            translate([0, 0, skirt_depth])
                cbox(lid_w, lid_d, plate_thickness,
                     corner_radius + fit_clearance + skirt_thickness);
            // Locating rail for the next box. Its inner opening is
            // the box footprint plus fit_clearance per side because
            // the rail wall equals the skirt thickness.
            translate([0, 0, skirt_depth + plate_thickness - 1])
                ring(lid_w, lid_d, rail_height + 1,
                     corner_radius + fit_clearance + skirt_thickness,
                     skirt_thickness);
            lid_ribs();
        }
        // Snap windows through the skirt's long sides, aligned with
        // the box tabs. Peaked top so the window bridges cleanly
        // when printed skirt-down.
        win_w = tab_width + 2;
        // Straight section clears the tab height; the peak above
        // it is only for print bridging and must not eat into the
        // tab's top corners.
        win_h = tab_height + 3;
        win_z = tab_z - (box_h - skirt_overlap) - 0.5;
        for (x = tab_xs, side = [-1, 1])
            translate([x, side * lid_d / 2, win_z])
                rotate([90, 0, 0])
                    linear_extrude(height = skirt_thickness + 2,
                                   center = true)
                        polygon([
                            [-win_w / 2, 0],
                            [win_w / 2, 0],
                            [win_w / 2, win_h - 2],
                            [0, win_h],
                            [-win_w / 2, win_h - 2],
                        ]);
    }
}

if (part_to_render == "Box") {
    draw_box();
} else if (part_to_render == "Lid") {
    draw_lid();
} else if (part_to_render == "Assembled") {
    draw_box();
    translate([0, 0, box_h - skirt_overlap]) draw_lid();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
