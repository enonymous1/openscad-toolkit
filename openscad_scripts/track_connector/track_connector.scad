/* Toy track connector
 *
 * Flat connector plate that joins two lengths of 1:64 toy
 * car track (Hot Wheels style): each end slides into the
 * channel under a track piece, and a locking ridge near
 * each end clicks into the track's underside notch.
 *
 * IMPORTANT: dimensions are nominal and UNVERIFIED. No
 * original connector or track piece was measured for these
 * defaults (52 x 30 x 2.2 mm plate). Track channels vary by
 * brand and era, so treat the first print as a measuring
 * tool: check tab fit, then tune tab_width / thickness /
 * ridge_height until it seats with a firm click and pulls
 * out without tearing the track.
 *
 * Design notes:
 * - Rounded, tapered tab ends lead into the channel without
 *   catching; the ridge is a low half-round bar across the
 *   tab, ramped on the insertion side.
 * - A shallow flex groove across the center lets the plate
 *   bend slightly with track joints instead of levering the
 *   tabs out.
 * - Print flat: pull-apart stress runs along the plate, and
 *   flat orientation keeps it off the layer lines. PETG or
 *   ABS/ASA flex without snapping; PLA is brittle here.
 *   0.12-0.16 mm layers and 3-4 wall loops for the ridge.
 *
 * Render-verified only, not test-printed yet.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Plate] */
// Overall connector length
length = 52; // [36:1:80]
// Tab width; tune to your track channel
tab_width = 30; // [20:0.5:40]
// Plate thickness; tune to your track channel
thickness = 2.2; // [1.4:0.2:4]
// Corner radius
corner_radius = 4; // [1:1:8]

/* [Locking ridge] */
// Ridge height above the plate
ridge_height = 0.9; // [0.4:0.1:1.6]
// Ridge distance from each end
ridge_inset = 9; // [5:1:16]
// Center flex groove depth (0 disables)
flex_groove_depth = 0.7; // [0:0.1:1.4]

assert(length <= build_volume()[0] && tab_width <= build_volume()[1],
       "connector exceeds the build plate");
assert(ridge_inset * 2 < length,
       "ridges would meet in the middle; shorten ridge_inset");
assert(flex_groove_depth < thickness,
       "flex groove would cut through the plate");
assert(corner_radius * 2 < tab_width,
       "corner_radius too large for the tab width");

module ridge() {
    // Half-round bar across the tab, ramped both sides.
    translate([0, tab_width - 2, thickness])
        rotate([90, 0, 0])
            cylinder(h = tab_width - 4, r = ridge_height, $fn = 32);
}

difference() {
    union() {
        rounded_box([length, tab_width, thickness], corner_radius);
        translate([ridge_inset, 0, 0]) ridge();
        translate([length - ridge_inset, 0, 0]) ridge();
    }
    // Center flex groove across the top.
    if (flex_groove_depth > 0)
        translate([length / 2 - 1.5, -0.1,
                   thickness - flex_groove_depth])
            cube([3, tab_width + 0.2, flex_groove_depth + 0.1]);
}
