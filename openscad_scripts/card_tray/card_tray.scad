/* Trading-card photo and sorting tray (MTG-sized, up to double-sleeved)
 *
 * A shallow flat tray that spreads standard-size trading cards
 * (Magic: The Gathering and similar) face-up, one per cell, so all
 * six cards in the default 3 x 2 grid fit in one phone photo and
 * stay readable. The 70 x 95 mm slot takes raw, penny-sleeved,
 * single-sleeved, and double-sleeved cards (outer sleeve roughly
 * 66-67 x 91-92 mm). Toploaders (about 76 x 102 mm) do not fit,
 * stated plainly: widen card_width/card_length for those and the
 * tray outgrows the photo framing.
 *
 * Features, each toggleable in the Customizer:
 * - Alignment pads: two low pads per cell, one on the left long
 *   edge and one on the bottom short edge, protruding 1 mm into
 *   the slot. Nudge the card against both pad faces and it sits
 *   square in a 69 x 94 mm effective opening whatever sleeve it
 *   wears, so the photo grid stays straight.
 * - Thumb scoop: a dip in the top of the wall above each cell, so
 *   a fingertip can lift the card's top edge without picking the
 *   tray up. On the shared divider the dip serves both rows.
 * - Ribbed floor: a perimeter lip plus two lengthwise ribs hold
 *   the card flat for the photo, with a wide finger opening
 *   between the ribs to push the card up from underneath. There
 *   is no solid floor; that is where the material saving lives.
 * - Cell numbers 1-6 engraved on the wall top below each cell,
 *   numbered as they read in the photo (far row first), so a
 *   photo position can be referenced later.
 *
 * At the defaults the tray is 224 x 201 x 4.7 mm (3.5 mm wall
 * above a 1.2 mm floor) and fits the Bambu Lab P1S build plate.
 * The Coupon part is one cell at the same defaults,
 * 78 x 103 x 4.7 mm.
 *
 * Scope, stated plainly:
 * - Sorting and photographing tray, not storage: the 3.5 mm wall
 *   holds one double-sleeved card with room to spare, or a small
 *   stack (roughly three double-sleeved, six single-sleeved) with
 *   the top card readable.
 * - Sleeve outer dimensions vary by brand, so the fit is
 *   render-verified only and has not been test-printed yet.
 *   Print the Coupon first and check your thickest
 *   double-sleeved card drops in, nudges square against the
 *   pads, and lifts out by the scoop before committing to the
 *   full tray.
 *
 * Printing: flat on the bed, no supports; every feature is a
 * vertical wall, a flat floor rib, or a dip in a wall top, so
 * there are no overhangs. Matte medium gray PLA is recommended
 * for photo contrast: black merges with black card borders and
 * white blows out the exposure and merges with white borders.
 * The full tray is a large, thin footprint, so PETG may want a
 * brim against warping, and the finished tray should be lifted
 * with two hands.
 *
 * Previous defaults (before 2.20.0) were a chunkier sorting tray:
 * 69 x 94 mm slot, 5 mm depth, 8 mm outer border, 5 mm inner
 * walls, 1.5 mm floor, 2 mm lip, no pads, scoop, ribs, or
 * numbers, 233 x 209 x 6.5 mm overall. Those values with the
 * feature toggles off reproduce that tray roughly.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;
use <../lib/labels.scad>;

/* [Part] */
// Full tray, or a one-cell coupon to test sleeve fit first
part_to_render = "Tray"; // [Tray, Coupon]

/* [Card Slot] */
// Slot width; 70 fits up to double-sleeved cards with drop-in slack
card_width = 70; // [40:0.5:120]
// Slot length; 95 fits up to double-sleeved cards with drop-in slack
card_length = 95; // [40:0.5:160]
// Wall depth above the floor; shallow on purpose for the photo
card_depth = 3.5; // [1:0.5:30]

/* [Tray] */
// Thickness of the outside border around the whole tray
outer_border = 4.0; // [2:0.5:20]
// Thickness of the walls separating the cells
inner_border = 3.0; // [2:0.5:20]
// Thickness of the floor lip and ribs the cards rest on
bottom_thickness = 1.2; // [0.8:0.1:5]
// Width of the perimeter lip around the floor opening
lip_size = 5.0; // [1:0.5:10]
// Radius of the tray's outside corners
corner_radius = 4; // [1:0.5:10]

/* [Grid Layout] */
// Cells across (Tray part; the Coupon is always 1 x 1)
cols = 3; // [1:1:6]
// Cells deep (Tray part; the Coupon is always 1 x 1)
rows = 2; // [1:1:6]

/* [Features] */
// Reference-corner alignment pads on the left and bottom edges
alignment_nubs = true;
// How far each pad protrudes into the slot
nub_protrusion = 1.0; // [0.4:0.2:3]
// Thumb scoop dipped into the wall above each cell
thumb_scoop = true;
// Lengthwise floor ribs; off leaves one wide push-out opening
floor_ribs = true;
// Width of each floor rib
rib_width = 2.4; // [1.2:0.4:6]
// Engraved cell numbers, numbered as they read in the photo
cell_numbers = true;

// --- Calculated values ---
eff_cols = part_to_render == "Coupon" ? 1 : cols;
eff_rows = part_to_render == "Coupon" ? 1 : rows;
total_w = (2 * outer_border) + (eff_cols * card_width)
    + ((eff_cols - 1) * inner_border);
total_l = (2 * outer_border) + (eff_rows * card_length)
    + ((eff_rows - 1) * inner_border);
total_h = bottom_thickness + card_depth;

// Scoop cutter: a horizontal cylinder whose lower arc dips the
// wall top down to just above the floor at the cell center. The
// radius sets how wide the dip opens at the wall top (about
// 18 mm at the defaults); the wall stays connected below the dip.
scoop_radius = 16;
scoop_floor_z = bottom_thickness + 0.6;

// Engraved digit size; must fit the narrower wall top it sits on.
number_size = 2.5;
number_depth = 0.5;

// --- Checks ---
assert(part_to_render == "Tray" || part_to_render == "Coupon",
       str("unknown part_to_render: ", part_to_render));
assert(card_width > 0 && card_length > 0 && card_depth > 0,
       "card slot dimensions must be positive");
assert(outer_border > 0 && inner_border > 0,
       "borders must be positive");
assert(bottom_thickness > 0, "bottom_thickness must be positive");
assert(cols >= 1 && rows >= 1, "grid must be at least 1 x 1");
assert(lip_size > 0 && 2 * lip_size < card_width
       && 2 * lip_size < card_length,
       "lip_size must leave a floor opening inside the slot");
assert(!alignment_nubs
       || (nub_protrusion > 0
           && card_width - nub_protrusion >= 68
           && card_length - nub_protrusion >= 93),
       "alignment pads must leave room for a double-sleeved card");
assert(!floor_ribs
       || (rib_width > 0
           && 0.28 * card_width - rib_width / 2 > lip_size
           && 0.72 * card_width + rib_width / 2
               < card_width - lip_size),
       "floor ribs must land inside the floor opening");
assert(!thumb_scoop || scoop_floor_z < total_h,
       "thumb scoop must dip below the wall top");
assert(!cell_numbers
       || number_size < min(outer_border,
                            eff_rows > 1 ? inner_border
                                         : outer_border),
       "cell numbers need a wall top wider than the digit");
assert(corner_radius > 0
       && 2 * corner_radius <= min(total_w, total_l),
       "corner_radius must fit the tray footprint");
assert(total_w <= build_volume()[0] && total_l <= build_volume()[1],
       str("tray footprint ", total_w, " x ", total_l,
           " mm exceeds the P1S build plate ",
           build_volume()[0], " x ", build_volume()[1], " mm"));
assert(total_h <= build_volume()[2],
       "tray height exceeds the P1S build volume");

// One alignment pad: a flat-faced bump with rounded ends, standing
// from the floor top to the wall top. `length` runs along the
// wall, `thickness` across it (half sunk into the wall for a solid
// union, half protruding into the slot at the defaults).
module alignment_pad(length, thickness) {
    hull() {
        for (end = [-1, 1])
            translate([0, end * (length / 2 - thickness / 2),
                       bottom_thickness])
                cylinder(h = card_depth, r = thickness / 2, $fn = 24);
    }
}

// Centered on the origin for easy placement in the slicer.
// Construction order matters: slots and floor openings are cut
// first, alignment pads are unioned on second (the slot cut would
// erase their protruding half), and the thumb scoops and cell
// numbers are cut last so they engrave and dip cleanly through
// pad and wall alike.
translate([-total_w / 2, -total_l / 2, 0]) {
    difference() {
        union() {
            difference() {
                rounded_box([total_w, total_l, total_h],
                            r = corner_radius);

                for (c = [0 : eff_cols - 1])
                    for (r_idx = [0 : eff_rows - 1]) {
                        x_pos = outer_border
                            + c * (card_width + inner_border);
                        y_pos = outer_border
                            + r_idx * (card_length + inner_border);

                        // Card slot, cut through the top face,
                        // leaving the floor lip and ribs below.
                        translate([x_pos, y_pos, bottom_thickness])
                            rounded_box([card_width, card_length,
                                         card_depth + 1], r = 1.5);

                        // Floor opening: perimeter lip plus,
                        // optionally, two lengthwise ribs. The
                        // cutter is the opening minus the rib
                        // strips, so the ribs stay as floor
                        // material between the side openings and
                        // the central finger opening.
                        translate([x_pos, y_pos, -1])
                            difference() {
                                translate([lip_size, lip_size, 0])
                                    rounded_box(
                                        [card_width - 2 * lip_size,
                                         card_length - 2 * lip_size,
                                         bottom_thickness + 2],
                                        r = 2);
                                if (floor_ribs)
                                    for (frac = [0.28, 0.72])
                                        translate(
                                            [frac * card_width
                                                 - rib_width / 2,
                                             lip_size - 2, -1])
                                            cube(
                                                [rib_width,
                                                 card_length
                                                     - 2 * lip_size
                                                     + 4,
                                                 bottom_thickness
                                                     + 4]);
                            }
                    }
            }

            // Alignment pads: left long edge and bottom short
            // edge of each cell, faces protruding nub_protrusion
            // into the slot to form the reference corner.
            if (alignment_nubs)
                for (c = [0 : eff_cols - 1])
                    for (r_idx = [0 : eff_rows - 1]) {
                        x_pos = outer_border
                            + c * (card_width + inner_border);
                        y_pos = outer_border
                            + r_idx * (card_length + inner_border);
                        pad_t = 2 * nub_protrusion;
                        translate([x_pos, y_pos + card_length / 2, 0])
                            alignment_pad(34, pad_t);
                        translate([x_pos + card_width / 2, y_pos, 0])
                            rotate([0, 0, 90])
                                alignment_pad(28, pad_t);
                    }
        }

        for (c = [0 : eff_cols - 1])
            for (r_idx = [0 : eff_rows - 1]) {
                x_pos = outer_border + c * (card_width + inner_border);
                y_pos = outer_border
                    + r_idx * (card_length + inner_border);
                wall_above = r_idx == eff_rows - 1 ? outer_border
                                                   : inner_border;
                wall_below = r_idx == 0 ? outer_border : inner_border;

                // Thumb scoop in the wall above the cell. On a
                // shared divider it also dips the alignment pad
                // of the cell above; the pad face below the dip
                // and at its ends still references that card.
                if (thumb_scoop)
                    translate([x_pos + card_width / 2,
                               y_pos + card_length + wall_above / 2,
                               scoop_floor_z + scoop_radius])
                        rotate([90, 0, 0])
                            cylinder(h = wall_above + 4,
                                     r = scoop_radius, center = true,
                                     $fn = 64);

                // Cell number on the wall top below the cell,
                // offset from the scoop and pad centers, numbered
                // as the cells read in a photo (far row first).
                if (cell_numbers)
                    translate([x_pos + 7, y_pos - wall_below / 2,
                               total_h])
                        engrave_label(
                            str((eff_rows - 1 - r_idx) * eff_cols
                                + c + 1),
                            size = number_size, depth = number_depth,
                            font = "Liberation Sans:style=Bold");
            }
    }
}
