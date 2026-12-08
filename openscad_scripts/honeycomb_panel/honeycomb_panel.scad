/* Honeycomb wall panel
 *
 * Parametric honeycomb storage panel with a friction-fit hook:
 * print panels at any size up to the build plate (200 x 200 mm
 * default), screw them to the wall through the border holes,
 * and plug hooks into the hex cells wherever you need them.
 *
 * This is a generic system, deliberately NOT compatible with
 * Honeycomb Storage Wall (HSW) inserts: the cell size here is
 * a parameter, not a measured copy of that ecosystem. If you
 * already run HSW, print HSW panels; if you are starting
 * fresh, this gives you panels sized exactly to your wall
 * section, including narrow edge panels to finish a run
 * wall-to-wall without cutting.
 *
 * Design notes:
 * - Cells are pointy-top hexagons; cell_size is the inner
 *   flat-to-flat distance. Hex rings tile exactly, so wall
 *   thickness is uniform and partial cells at the edges are
 *   clipped by the solid border.
 * - Mounting holes sit in the border, countersunk for flat
 *   head screws, at corners and edge midpoints. Level the
 *   first panel; the border edges are the alignment reference
 *   for the next.
 * - The hook plug is a hex prism sized to the cell with
 *   clearance, with a front plate that stops it pushing
 *   through and a hook arm rising from the plate. Load hangs
 *   on the arm; the plug wedges against the cell walls.
 *
 * Render-verified only, not test-printed yet: print a small
 * panel (100 x 100) and one hook, and check the plug fit
 * before committing to a wall. Tune plug_clearance if the
 * hook is loose or will not seat.
 *
 * Printing: panel flat on the bed, no supports. PETG or PLA+
 * for load-bearing panels; 3-4 wall loops. Hook on its side
 * so the arm layers run along the load.
 */

use <../lib/printer.scad>;

/* [Panel] */
// Panel width
panel_width = 200; // [60:5:250]
// Panel height
panel_height = 200; // [60:5:250]
// Panel thickness
panel_thickness = 10; // [6:1:16]
// Solid border width around the hex field
border = 10; // [6:1:20]

/* [Cells] */
// Inner flat-to-flat cell size
cell_size = 25; // [15:1:40]
// Hex wall thickness
wall_thickness = 2.4; // [1.6:0.4:4]

/* [Mounting] */
// Screw hole diameter
screw_dia = 4.5; // [3:0.5:6]
// Countersink diameter for the screw head
countersink_dia = 9; // [6:0.5:12]

/* [Hook] */
// Clearance between plug and cell, per side
plug_clearance = 0.3; // [0.1:0.1:0.8]
// Hook arm reach out from the panel face
hook_reach = 35; // [15:5:60]
// Hook arm thickness
hook_thickness = 5; // [3:1:8]

/* [Output] */
part_to_render = "Panel"; // [Panel, Hook, Assembled]

// --- Calculated values ---
outer_flat = cell_size + 2 * wall_thickness;
outer_r = outer_flat / sqrt(3);
inner_r = cell_size / sqrt(3);
pitch_x = outer_flat;
pitch_y = 1.5 * outer_r;
cols = ceil(panel_width / pitch_x) + 1;
rows = ceil(panel_height / pitch_y) + 1;

assert(panel_width <= build_volume()[0] &&
       panel_height <= build_volume()[1],
       str("panel ", panel_width, " x ", panel_height,
           " mm exceeds the ", build_volume()[0], " x ",
           build_volume()[1], " mm build plate"));
assert(border * 2 < min(panel_width, panel_height),
       "border leaves no room for cells");
assert(countersink_dia < border * 1.6,
       "countersink too wide for the border");
assert(cell_size > 2 * wall_thickness,
       "cell_size too small for the wall thickness");

module hex_prism(r, h) {
    // Pointy-top hexagon: vertices on the Y axis.
    cylinder(h = h, r = r, $fn = 6);
}

module hex_field() {
    for (row = [0 : rows - 1])
        for (col = [0 : cols - 1]) {
            x = col * pitch_x + (row % 2) * pitch_x / 2;
            y = row * pitch_y;
            translate([x, y, 0])
                difference() {
                    hex_prism(outer_r, panel_thickness);
                    translate([0, 0, -0.1])
                        hex_prism(inner_r, panel_thickness + 0.2);
                }
        }
}

module screw_hole() {
    translate([0, 0, -0.1])
        cylinder(h = panel_thickness + 0.2, d = screw_dia, $fn = 32);
    // Countersink cone on the front face.
    translate([0, 0, panel_thickness -
               (countersink_dia - screw_dia) / 2])
        cylinder(h = (countersink_dia - screw_dia) / 2 + 0.1,
                 d1 = screw_dia, d2 = countersink_dia, $fn = 32);
}

module panel() {
    difference() {
        union() {
            // Hex field clipped to the panel outline.
            intersection() {
                translate([-pitch_x / 2, -pitch_y / 2, 0])
                    hex_field();
                cube([panel_width, panel_height, panel_thickness]);
            }
            // Solid border frame.
            difference() {
                cube([panel_width, panel_height, panel_thickness]);
                translate([border, border, -0.1])
                    cube([panel_width - 2 * border,
                          panel_height - 2 * border,
                          panel_thickness + 0.2]);
            }
        }
        // Mounting holes: corners and edge midpoints.
        for (x = [border / 2, panel_width / 2,
                  panel_width - border / 2])
            for (y = [border / 2, panel_height - border / 2])
                translate([x, y, 0]) screw_hole();
        for (y = [panel_height / 2])
            for (x = [border / 2, panel_width - border / 2])
                translate([x, y, 0]) screw_hole();
    }
}

module hook() {
    plug_flat = cell_size - 2 * plug_clearance;
    plug_r = plug_flat / sqrt(3);
    // Hex plug, modeled lying flat: axis along Z like the panel.
    hex_prism(plug_r, panel_thickness);
    // Front stop plate, wider than the cell.
    translate([0, 0, panel_thickness])
        cylinder(h = 3, d = cell_size + 6, $fn = 48);
    // Hook arm: out from the plate, then up.
    translate([-hook_thickness / 2, -hook_thickness / 2,
               panel_thickness + 3])
        cube([hook_thickness, hook_thickness, hook_reach]);
    translate([-hook_thickness / 2, -hook_thickness / 2,
               panel_thickness + 3 + hook_reach])
        cube([hook_thickness, 18, hook_thickness]);
}

if (part_to_render == "Panel") {
    panel();
} else if (part_to_render == "Hook") {
    hook();
} else if (part_to_render == "Assembled") {
    panel();
    // Hook plugged into the cell nearest the center.
    row = round((panel_height / 2 + pitch_y / 2) / pitch_y);
    col = round((panel_width / 2 + pitch_x / 2 -
                 (row % 2) * pitch_x / 2) / pitch_x);
    translate([col * pitch_x + (row % 2) * pitch_x / 2 - pitch_x / 2,
               row * pitch_y - pitch_y / 2, 0])
        hook();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
