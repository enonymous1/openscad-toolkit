/* Business card phone stand
 *
 * Wallet-sized card (85 x 54 mm) that is a print-in-place flat
 * pack: snap the inner leg out of the frame, slot the leg into
 * the frame's edge slot, and the two pieces form an easel stand
 * with a cradle notch for the phone's bottom edge.
 *
 * Design notes:
 * - One flat extrusion. The leg outline is cut from the frame
 *   with a uniform gap, held only by four breakaway tabs, so
 *   the card prints as a single piece with no supports.
 * - The leg slot is angled, setting the easel's viewing angle
 *   when the frame edge seats into it.
 * - Emboss contact details in the slicer, not in code, so the
 *   card face stays parametric.
 *
 * Slot fit and stand stability are render-verified only and
 * have not been test-printed yet: print one card and try it
 * with a real phone before handing any out.
 *
 * Printing: flat on the bed, 0.2 mm layers (eight layers at
 * the default thickness), 100% infill. PETG flexes more for
 * snapping the leg out; PLA is stiffer as a stand.
 */

use <../lib/printer.scad>;

/* [Card] */
// Card width
card_w = 85; // [70:1:100]
// Card height
card_h = 54; // [45:1:70]
// Card thickness
thickness = 1.6; // [1.2:0.2:3]
// Corner radius
corner_radius = 3; // [1:1:8]

/* [Leg] */
// Leg length
leg_length = 62; // [40:1:75]
// Leg width
leg_width = 24; // [16:1:34]
// Gap between leg and frame
gap = 0.8; // [0.4:0.2:1.6]
// Slot clearance over thickness
slot_clearance = 0.25; // [0.1:0.05:0.6]
// Viewing angle set by the leg slot
view_angle = 15; // [5:1:30]

slot_w = thickness + slot_clearance;
leg_x = (card_w - leg_length) / 2;
leg_y = (card_h - leg_width) / 2;

$fn = 60;

assert(leg_length + 2 * gap < card_w, "leg must fit inside the card");
assert(leg_width + 2 * gap < card_h, "leg must fit inside the card");
assert(card_w <= build_volume()[0] && card_h <= build_volume()[1],
       "card exceeds the P1S build plate");

module rounded_rect(w, h, r) {
    hull() for (x = [r, w - r], y = [r, h - r])
        translate([x, y]) circle(r = r);
}

module leg_2d() {
    // Leg with cradle notch near the foot end and the angled
    // slot the frame edge seats into.
    difference() {
        polygon([
            [0, 0], [leg_length, 0], [leg_length, leg_width],
            [14, leg_width], [10, leg_width - 6], [4, leg_width - 6],
            [0, leg_width]
        ]);
        translate([leg_length - 22, leg_width / 2])
            rotate(-view_angle)
                translate([-10, -slot_w / 2])
                    square([20, slot_w]);
    }
}

linear_extrude(thickness) {
    difference() {
        rounded_rect(card_w, card_h, corner_radius);
        // Leg cutout with uniform gap.
        translate([leg_x, leg_y]) offset(r = gap) leg_2d();
        // Frame edge slot the leg seats into, on the right
        // short edge.
        translate([card_w - 15, card_h / 2 - slot_w / 2])
            square([16, slot_w]);
    }
    // Leg itself.
    translate([leg_x, leg_y]) leg_2d();
    // Breakaway tabs bridging the gap.
    for (tx = [leg_x + 12, leg_x + leg_length - 12])
        for (ty = [leg_y - gap, leg_y + leg_width])
            translate([tx - 1, ty]) square([2, gap]);
}
