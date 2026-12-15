/* VIVE XR Elite desktop dock tray
 *
 * Low modular tray for an HTC VIVE XR Elite stored assembled
 * (battery cradle attached) with both controllers: a base tray
 * with a two-block visor saddle at the front and a channel rest
 * under the rear battery cradle, plus one controller wing per
 * side. The wing is front/back symmetric, so print it twice and
 * rotate one 180 degrees; its tabs drop into notches in the base
 * edge and a compliant rib on each tab clicks into a detent
 * notch. No glue or hardware.
 *
 * IMPORTANT: dimensions are nominal and UNVERIFIED. HTC does not
 * publish the headset's or controllers' outer dimensions and
 * third-party listings disagree, so no real unit was measured
 * for these defaults. The saddles are deliberately wide U
 * channels with foam/rubber pad recesses, not traced contours:
 * print the Coupon part first (visor saddle, cradle channel,
 * and controller cup profiles on one small plate), check all
 * three against the real hardware, then tune headset_width /
 * saddle_spacing / controller_width / controller_length before
 * committing to the full tray. Treat the first full print as a
 * measuring tool.
 *
 * Design notes:
 * - The shell carries the load: visor bottom edge in the front
 *   saddle (center gap clears the nose/gasket area), battery
 *   cradle bottom edge in the rear channel. Nothing touches the
 *   facial gasket, lenses, proximity sensor, or diopter dials.
 * - Cable slots run from the cradle channel and each controller
 *   cup to the tray edges (controller channels split by
 *   strain-relief bridges), so
 *   USB-C charging cables stay routed while docked. Vent slots
 *   under the cradle channel let charging warmth escape.
 * - Joinery tolerance stack: tab 18.6 mm in a 20 mm notch is
 *   0.7 mm clearance per side (drop-in by gravity, no exact
 *   friction fit); the rib protrudes 0.8 mm per side, so it
 *   interferes 0.1 mm per side until it seats in the 1.4 mm
 *   radius detent notch, where it has clearance again. The rib
 *   flexes, the notch locates: retention does not depend on one
 *   exact dimension. Tune joinery_clearance / rib_protrusion
 *   from the tolerance test result for your filament.
 * - Print flat, no supports: every part sits on its plate face,
 *   grooves and channels open upward or through. PETG for the
 *   base (constant headset load, charging warmth; PLA creeps),
 *   PETG or PLA for the wings, 3-4 wall loops, 15-25% infill.
 *   A brim helps the large thin base in PETG. Stick-on rubber
 *   feet go in the underside recesses.
 *
 * Render-verified only, not test-printed yet.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;
use <../lib/labels.scad>;

// Part to render; Assembled is a preview of base + both wings
part_to_render = "Assembled"; // [Base, Wing, Coupon, Assembled]

/* [Headset, nominal] */
// Assembled headset width; tray adds margin around it
headset_width = 190; // [160:1:220]
// Visor saddle to battery cradle channel spacing, center to center
saddle_spacing = 176; // [140:1:210]
// Visor saddle groove radius (wide U, pad recess in the floor)
visor_groove_radius = 30; // [18:1:45]
// Battery cradle channel groove radius
cradle_groove_radius = 24; // [14:1:40]

/* [Controller, nominal] */
// Controller widest width; cup inner width adds clearance
controller_width = 52; // [40:1:64]
// Controller overall length; cup inner length adds clearance
controller_length = 140; // [110:1:165]

/* [Tray] */
// Base tray width; wings attach to both long edges
tray_width = 212; // [190:1:248]
// Base tray depth, visor front to cradle back plus margin
tray_depth = 246; // [210:1:252]
// Plate thickness, base and wings
plate_thickness = 5; // [3.6:0.2:8]
// Saddle block height above the plate
saddle_height = 24; // [14:1:36]
// Corner radius of the plates
corner_radius = 10; // [4:1:16]

/* [Joinery] */
// Clearance per side between wing tab and base notch
joinery_clearance = 0.7; // [0.2:0.1:1.2]
// Rib protrusion per side past the tab face; must exceed clearance
rib_protrusion = 0.8; // [0.4:0.1:1.4]

/* [Cables and pads] */
// USB-C cable slot width
cable_slot_width = 13; // [9:1:18]
// Pad recess depth in saddle/cup floors (0 disables)
pad_recess_depth = 1.2; // [0:0.2:2.4]
// Rubber foot recess diameter on the underside (0 disables)
foot_recess_dia = 18; // [0:1:24]

// --- Calculated values ---
wing_width = 80;
wing_depth = 196;
cup_wall = 6;
cup_height = 16;
tab_length = 20;       // how far tabs reach into the base notches
tab_width = 20 - 2 * joinery_clearance;
tab_y = 58;            // tab/notch center offset from tray center
visor_y = -saddle_spacing / 2;
cradle_y = saddle_spacing / 2;

// --- Checks ---
assert(tray_width <= build_volume()[0] && tray_depth <= build_volume()[1],
       "base tray exceeds the P1S build plate");
assert(wing_width + tab_length <= build_volume()[0]
       && wing_depth <= build_volume()[1],
       "controller wing exceeds the P1S build plate");
assert(headset_width + 8 <= tray_width,
       "tray too narrow for the headset width plus margin");
assert(saddle_spacing + 60 <= tray_depth,
       "saddles too far apart for the tray depth");
assert(rib_protrusion > joinery_clearance,
       "rib must protrude past the joinery clearance to detent");
assert(pad_recess_depth < plate_thickness,
       "pad recess would cut through the plate");
assert(controller_width + 2 * cup_wall + 8 <= wing_width,
       "controller cup too wide for the wing");
assert(controller_length + 2 * cup_wall + 16 <= wing_depth,
       "controller cup too long for the wing");

// Rounded plate centered on the origin, sitting on z = 0.
module plate(w, d) {
    translate([-w / 2, -d / 2, 0])
        rounded_box([w, d, plate_thickness], corner_radius);
}

// Rounded-end slot through the plate, centered, length along Y.
module through_slot(len, wid) {
    hull() {
        translate([0, -(len / 2 - wid / 2), -0.1])
            cylinder(h = plate_thickness + 0.2, r = wid / 2, $fn = 32);
        translate([0, len / 2 - wid / 2, -0.1])
            cylinder(h = plate_thickness + 0.2, r = wid / 2, $fn = 32);
    }
}

// Saddle block with a U groove across X and a pad recess in the
// groove floor. Origin at block center, base at z = 0.
module saddle_block(w, d, groove_r, groove_depth) {
    top = plate_thickness + saddle_height;
    difference() {
        translate([-w / 2, -d / 2, 0])
            rounded_box([w, d, top], 6);
        // U groove: cylinder axis along X.
        translate([0, 0, top - groove_depth + groove_r])
            rotate([0, 90, 0])
                cylinder(h = w + 2, r = groove_r, center = true, $fn = 64);
        // Pad recess: flat pocket in the groove floor.
        if (pad_recess_depth > 0)
            translate([0, 0, top - groove_depth - pad_recess_depth / 2])
                cube([w * 0.62, d * 0.55, pad_recess_depth + 0.1],
                     center = true);
    }
}

module foot_recesses(w, d) {
    if (foot_recess_dia > 0)
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (w / 2 - 24), sy * (d / 2 - 24), -0.1])
                cylinder(h = 1.7, r = foot_recess_dia / 2, $fn = 40);
}

// One wing tab with its detent rib, pointing in -X from the wing
// edge at local x = -wing_width/2. Origin at the wing center.
module wing_tab(y) {
    translate([-wing_width / 2 - tab_length, y - tab_width / 2, 0])
        rounded_box([tab_length + 4, tab_width, plate_thickness], 3);
    // Compliant rib: vertical half-round on each tab face.
    for (sy = [-1, 1])
        translate([-wing_width / 2 - tab_length + 7,
                   y + sy * (tab_width / 2 + rib_protrusion - 1.0), 0])
            cylinder(h = plate_thickness, r = 1.0, $fn = 24);
}

module base_tray() {
    difference() {
        union() {
            plate(tray_width, tray_depth);
            // Visor saddle: two blocks, center gap for nose/gasket.
            for (sx = [-1, 1])
                translate([sx * 52, visor_y, 0])
                    saddle_block(76, 36, visor_groove_radius, 9);
            // Battery cradle channel rest.
            translate([0, cradle_y, 0])
                saddle_block(156, 34, cradle_groove_radius, 8);
            // Low side rails locating the headset arms, between
            // the wing tab notches.
            for (sx = [-1, 1])
                translate([sx * (tray_width / 2 - 2), 0,
                           plate_thickness + 5])
                    cube([4, 76, 10], center = true);
        }
        // Wing tab notches in both long edges, with detent
        // notches in their walls where the tab ribs seat.
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * (tray_width / 2 - tab_length / 2 + 0.1),
                       sy * tab_y, plate_thickness / 2])
                cube([tab_length + 0.2, 20, plate_thickness + 0.2],
                     center = true);
            for (wy = [-1, 1])
                translate([sx * (tray_width / 2 - tab_length + 7),
                           sy * tab_y + wy * 10, -0.1])
                    cylinder(h = plate_thickness + 0.2, r = 1.4, $fn = 24);
        }
        // Vent slots through the cradle rest and plate, opening
        // into the channel groove.
        for (vx = [-60, -30, 0, 30, 60])
            hull()
                for (vy = [-5.5, 5.5])
                    translate([vx, cradle_y + vy, -0.1])
                        cylinder(h = plate_thickness + saddle_height,
                                 r = 5.5, $fn = 32);
        // Lightening slots between the saddles.
        for (lx = [-56, 56])
            translate([lx, 0, 0])
                through_slot(92, 16);
        // Cradle cable channel from under the rest to the rear
        // edge.
        translate([0, cradle_y + 24, 0])
            through_slot(28, cable_slot_width);
        // Controller cable channels to both side edges, aligned
        // with the wing channels at y = +/-40, each split by a
        // strain-relief bridge.
        for (sx = [-1, 1], sy = [-1, 1], seg = [0, 1])
            translate([sx * (tray_width / 2 - 6 - seg * 18), sy * 40, 0])
                rotate([0, 0, 90])
                    through_slot(14, cable_slot_width);
        foot_recesses(tray_width, tray_depth);
    }
}

module controller_wing() {
    cup_inner_r = controller_width / 2;
    cup_outer_r = cup_inner_r + cup_wall;
    cup_span = controller_length / 2 - cup_inner_r + 4;
    difference() {
        union() {
            plate(wing_width, wing_depth);
            // Oval cup rim.
            hull()
                for (sy = [-1, 1])
                    translate([4, sy * cup_span, 0])
                        cylinder(h = plate_thickness + cup_height,
                                 r = cup_outer_r, $fn = 56);
            wing_tab(tab_y);
            wing_tab(-tab_y);
        }
        // Cup interior, floored just above the plate.
        hull()
            for (sy = [-1, 1])
                translate([4, sy * cup_span, plate_thickness + 1])
                    cylinder(h = cup_height + 1, r = cup_inner_r, $fn = 56);
        // Pad recess in the cup floor.
        if (pad_recess_depth > 0)
            hull()
                for (sy = [-1, 1])
                    translate([4, sy * (cup_span - 8),
                               plate_thickness + 1 - pad_recess_depth])
                        cylinder(h = pad_recess_depth + 0.1,
                                 r = cup_inner_r - 7, $fn = 48);
        // Cable slots through the cup floor at both ends (the
        // wing flips for the other side), and channels from the
        // cup to the inner edge at y = +/-40 with bridges.
        for (sy = [-1, 1]) {
            translate([4, sy * (cup_span + 12), 0])
                through_slot(26, cable_slot_width);
            for (seg = [0, 1])
                translate([-wing_width / 2 + 6 + seg * 15, sy * 40, 0])
                    rotate([0, 0, 90])
                        through_slot(12, cable_slot_width);
        }
        foot_recesses(wing_width, wing_depth);
    }
}

// Fit coupon: the three contact profiles on one small plate.
module coupon() {
    cw = 200;
    cd = 128;
    difference() {
        union() {
            translate([-cw / 2, -cd / 2, 0])
                rounded_box([cw, cd, 4], 8);
            translate([-68, 8, 0])
                saddle_block(56, 36, visor_groove_radius, 9);
            translate([0, 8, 0])
                saddle_block(56, 34, cradle_groove_radius, 8);
            // Controller cup channel: two rails at cup spacing.
            for (sx = [-1, 1])
                translate([68 + sx * (controller_width / 2 + cup_wall / 2),
                           8, 4 + cup_height / 2])
                    cube([cup_wall, 88, cup_height], center = true);
            translate([68, 8 - 44 + cup_wall / 2, 4 + cup_height / 2])
                cube([controller_width + 2 * cup_wall, cup_wall,
                      cup_height], center = true);
            // Labels on the front strip.
            for (label_x = [[-68, "VISOR"], [0, "CRADLE"], [68, "CTRL"]])
                translate([label_x[0], -cd / 2 + 14,
                           4 - label_overlap()])
                    emboss_label(label_x[1], 8, 0.6);
        }
        foot_recesses(cw, cd);
    }
}

if (part_to_render == "Base") {
    base_tray();
} else if (part_to_render == "Wing") {
    controller_wing();
} else if (part_to_render == "Coupon") {
    coupon();
} else if (part_to_render == "Assembled") {
    color([0.35, 0.38, 0.42]) base_tray();
    color([0.85, 0.55, 0.20])
        translate([-(tray_width / 2 + wing_width / 2), 0, 0])
            rotate([0, 0, 180]) controller_wing();
    color([0.85, 0.55, 0.20])
        translate([tray_width / 2 + wing_width / 2, 0, 0])
            controller_wing();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
