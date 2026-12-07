/* Sleeved trading-card sorting tray (MTG-sized)
 *
 * A shallow grid tray for sorting single-sleeved standard-size
 * trading cards (Magic: The Gathering and similar, about 66 x 91 mm
 * in a standard sleeve). Each cell is a slot with a wide push-out
 * hole in its floor: the card stack rests on a narrow lip around
 * the hole, and a finger through the hole pushes the whole stack
 * up and out. At the defaults (3 x 2 grid) the tray is
 * 233 x 209 x 6.5 mm and fits the Bambu Lab P1S build plate.
 *
 * Scope, stated plainly:
 * - Single-sleeved standard cards only. The default 69 x 94 mm slot
 *   gives about 1.5 mm of slack per side around a 66 x 91 mm
 *   sleeve, an easy drop-in fit for sorting. Toploaders (about
 *   76 x 102 mm) do not fit; widen card_width/card_length for those.
 * - Sorting tray, not storage: the 5 mm slot depth holds roughly
 *   8-12 sleeved cards per cell.
 * - The fit is render-verified only and has not been test-printed
 *   yet. Print a 1 x 1 grid first (85 x 110 mm at the defaults) and
 *   check your sleeves drop in and push out before committing to
 *   the full tray.
 *
 * Printing: flat on the bed, no supports. The lip is a flat ring
 * at the bottom face, so there are no overhangs. The full tray is
 * a large, thin footprint; PLA is fine as-is, PETG may want a brim
 * against warping.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Card Slot] */
// Slot width for a sleeved card (standard sleeve + slack)
card_width = 69; // [40:0.5:120]
// Slot length for a sleeved card
card_length = 94; // [40:0.5:160]
// Slot depth; roughly 8-12 sleeved cards at the default
card_depth = 5; // [1:0.5:30]

/* [Tray] */
// Thickness of the outside border around the whole tray
outer_border = 8.0; // [2:0.5:20]
// Thickness of the walls separating the cells
inner_border = 5.0; // [2:0.5:20]
// Thickness of the floor lip the cards rest on
bottom_thickness = 1.5; // [0.8:0.1:5]
// Width of the lip around the push-out hole; smaller is easier push-out
lip_size = 2.0; // [1:0.5:10]
// Radius of the tray's outside corners
corner_radius = 4; // [1:0.5:10]

/* [Grid Layout] */
// Cells across; 1 for a cheap test print
cols = 3; // [1:1:6]
// Cells deep; 1 for a cheap test print
rows = 2; // [1:1:6]

// --- Calculated values ---
total_w = (2 * outer_border) + (cols * card_width)
    + ((cols - 1) * inner_border);
total_l = (2 * outer_border) + (rows * card_length)
    + ((rows - 1) * inner_border);
total_h = bottom_thickness + card_depth;

// --- Checks ---
assert(card_width > 0 && card_length > 0 && card_depth > 0,
       "card slot dimensions must be positive");
assert(outer_border > 0 && inner_border > 0,
       "borders must be positive");
assert(bottom_thickness > 0, "bottom_thickness must be positive");
assert(cols >= 1 && rows >= 1, "grid must be at least 1 x 1");
assert(lip_size > 0 && 2 * lip_size < card_width
       && 2 * lip_size < card_length,
       "lip_size must leave a push-out hole inside the slot");
assert(corner_radius > 0
       && 2 * corner_radius <= min(total_w, total_l),
       "corner_radius must fit the tray footprint");
assert(total_w <= build_volume()[0] && total_l <= build_volume()[1],
       str("tray footprint ", total_w, " x ", total_l,
           " mm exceeds the P1S build plate ",
           build_volume()[0], " x ", build_volume()[1], " mm"));
assert(total_h <= build_volume()[2],
       "tray height exceeds the P1S build volume");

// Centered on the origin for easy placement in the slicer.
translate([-total_w / 2, -total_l / 2, 0]) {
    difference() {
        rounded_box([total_w, total_l, total_h], r = corner_radius);

        for (c = [0 : cols - 1]) {
            for (r_idx = [0 : rows - 1]) {
                x_pos = outer_border + c * (card_width + inner_border);
                y_pos = outer_border + r_idx * (card_length + inner_border);

                // Card slot, cut through the top face.
                translate([x_pos, y_pos, bottom_thickness])
                    rounded_box([card_width, card_length, card_depth + 1],
                                r = 1.5);

                // Push-out hole, leaving the lip ring as the floor.
                translate([x_pos + lip_size, y_pos + lip_size, -1])
                    rounded_box([card_width - 2 * lip_size,
                                 card_length - 2 * lip_size,
                                 bottom_thickness + 2],
                                r = 2);
            }
        }
    }
}
