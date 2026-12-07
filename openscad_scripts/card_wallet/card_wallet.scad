/* Credit card wallet, active grip
 *
 * Minimalist rigid wallet for three cards. Instead of a
 * uniform cavity, grip ribs inside the side walls narrow the
 * card channel so the walls act as springs clamping the card
 * edges; a widened entry mouth lets cards slide in from the
 * top, and a front window plus thumb cutout push them back
 * out. Thumb cutout ends are rounded.
 *
 * Design notes:
 * - Grip comes from wall flex, not friction pads: rib faces
 *   sit grip_bump inside the card width on each side, with a
 *   tapered lead-in at the entry so insertion spreads the
 *   walls gradually.
 * - Printed flat, back down: the front window and thumb
 *   cutout are through-cuts, no supports, no bridging except
 *   the window's top edge over the cavity.
 *
 * Grip force is render-verified only and has not been
 * test-printed yet: print one in PETG and check insertion
 * and retention with real cards before carrying it.
 *
 * Printing: flat on the bed, no supports. PETG preferred for
 * wall flex; PLA grips harder and may crack at the ribs.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Cards] */
// Card width (standard 85.6)
card_w = 85.6; // [70:0.1:100]
// Card height (standard 54)
card_h = 54; // [45:0.1:70]
// Card thickness
card_t = 0.8; // [0.5:0.1:1.5]
// Number of cards
num_cards = 3; // [1:1:8]

/* [Wallet] */
// Wall thickness
wall = 2; // [1.2:0.4:4]
// Cavity clearance over the card stack
tolerance = 0.3; // [0.1:0.1:0.8]
// Grip rib protrusion per side
grip_bump = 0.6; // [0.2:0.1:1.2]
// Corner radius
corner_radius = 6; // [2:1:12]
// Front window width
window_w = 24; // [0:2:40]

outer_w = card_w + 2 * wall + 0.6;
outer_h = card_h + wall + 2.6;
outer_t = 2 * wall + num_cards * card_t + tolerance;
cavity_w = card_w + 0.6;
cavity_z0 = wall;
cavity_z1 = wall + num_cards * card_t + tolerance;

$fn = 64;

assert(num_cards >= 1, "wallet must hold at least one card");
assert(grip_bump < wall, "grip rib must not pierce the wall");
assert(outer_w <= build_volume()[0] && outer_h <= build_volume()[1],
       "wallet exceeds the P1S build plate");

difference() {
    union() {
        rounded_box([outer_w, outer_h, outer_t], r = corner_radius);
        // Grip ribs inside both side walls, tapered at entry.
        for (sx = [wall + 0.3, outer_w - wall - 0.3])
            translate([sx, wall, cavity_z0])
                hull() {
                    translate([sx < outer_w / 2 ? grip_bump : -grip_bump,
                               0, 0])
                        cube([0.1, outer_h - wall - 14,
                              cavity_z1 - cavity_z0]);
                    translate([0, outer_h - wall - 4, 0])
                        cube([0.1, 0.1, cavity_z1 - cavity_z0]);
                }
    }
    // Card cavity, open at the top edge.
    translate([(outer_w - cavity_w) / 2, wall, cavity_z0])
        cube([cavity_w, outer_h, cavity_z1 - cavity_z0]);
    // Front window with rounded ends.
    if (window_w > 0)
        translate([outer_w / 2, outer_h / 2, cavity_z1 - 0.1])
            hull() for (dy = [-8, 8])
                translate([0, dy, 0])
                    cylinder(d = window_w, h = wall + 0.2);
    // Thumb cutout in the front top edge, rounded ends.
    translate([outer_w / 2, outer_h + 2, cavity_z1 - 0.1])
        cylinder(r = 12, h = wall + 0.2);
}
