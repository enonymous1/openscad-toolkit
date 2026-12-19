/* Gift tag box
 *
 * Shallow rectangular gift box for a flat tag, card, or similar
 * keepsake, with a snap lid and debossed text. Four size presets
 * (A slim, B long, C square-ish, D large) share the same contents
 * pocket but differ in outside footprint and height, so a set of
 * wrapped gifts does not look or feel identical. Pick Custom to
 * use the outer size parameters directly.
 *
 * Design notes:
 * - Floor rails form a pocket sized to the contents parameters
 *   plus clearance, centered in the box; larger presets tie the
 *   pocket frame to the walls with ribs so the dead space reads
 *   as structure. Rails can be switched off for a plain tray.
 * - The lid is modeled in print orientation (plate down, plug
 *   tabs up) and flips over its long edge to seat. Segmented
 *   plug tabs carry snap detent bumps that click past the inner
 *   wall; the thumb notch is modeled on the far edge so it
 *   lands on the front edge once the lid is flipped and seated.
 * - A finger scoop dips into the front wall of the box so a
 *   fingertip can get under the contents edge.
 * - Debossed text sits on the lid top face and the box
 *   underside. Both faces print face-down, so the text geometry
 *   is mirrored internally and reads correctly once the part is
 *   flipped over. Default text is a placeholder name on the lid
 *   and a generic date stamp on the underside; set the text
 *   parameters to personalize, or blank a line to omit it.
 *   Text size 0 auto-fits by an estimated character width;
 *   OpenSCAD has no text metrics, so very wide glyphs in a
 *   custom font can still overflow: check the preview.
 *
 * Snap force and text legibility are render-verified only and
 * have not been test-printed yet: print the A slim box and lid
 * first (smallest, stiffest lid) and check the click, the
 * notch feel, and that the debossed text reads before printing
 * a set.
 *
 * Printing: box floor-down, lid plate-down, no supports.
 * PETG detents flex more forgivingly than PLA.
 */

use <../lib/printer.scad>;
use <../lib/shapes.scad>;

/* [Part] */
// Which part to render; lettered parts render that size preset
part_to_render = "Assembled"; // [Assembled, Box, Lid, Box A, Lid A, Box B, Lid B, Box C, Lid C, Box D, Lid D]
// Size preset for Box, Lid, and Assembled
size_preset = "A slim"; // [A slim, B long, C square-ish, D large, Custom]

/* [Contents] */
// Contents length (default tag)
contents_length = 90; // [20:1:220]
// Contents width
contents_width = 30; // [10:1:200]
// Contents thickness
contents_thickness = 3.4; // [0.5:0.1:40]
// Extra cavity depth above the contents (folded ring, padding)
contents_clearance = 2; // [0:0.5:20]
// Pocket clearance around the contents, total per axis
pocket_clearance = 4; // [0:0.5:20]

/* [Box] */
// Outer length (Custom preset only)
outer_length = 102; // [40:1:250]
// Outer width (Custom preset only)
outer_width = 42; // [30:1:250]
// Overall height including lid plate (Custom preset only)
outer_height = 10; // [6:1:80]
// Wall thickness
wall = 1.2; // [0.8:0.4:4]
// Floor thickness
floor_t = 1.0; // [0.8:0.2:4]
// Lid plate thickness
lid_t = 1.2; // [0.8:0.2:4]
// Corner radius
corner_radius = 4; // [1:1:12]
// Floor pocket rails
pocket_rails = true;
// Thumb notch in the lid edge
thumb_notch = true;
// Finger scoop in the box front wall
finger_scoop = true;

/* [Snap] */
// Lid plug clearance per side
plug_clearance = 0.25; // [0.1:0.05:0.8]
// Snap detent bump protrusion past the plug tab face
detent = 0.35; // [0.1:0.05:0.8]
// Lid plug tab depth
plug_depth = 3.2; // [2:0.4:10]

/* [Text] */
// Lid text, first line (blank omits)
lid_text_1 = "NAME";
// Lid text, second line (blank omits)
lid_text_2 = "ΟΝΟΜΑ";
// Box underside text, first line (blank omits)
base_text_1 = "CHRISTMAS 2026";
// Box underside text, second line (blank omits)
base_text_2 = "ΧΡΙΣΤΟΥΓΕΝΝΑ 2026";
// Deboss depth into lid plate and floor
text_depth = 0.6; // [0.2:0.2:1.2]
// First-line text size, 0 auto-fits
text_size = 0; // [0:1:30]
// Text font
text_font = "Liberation Sans:style=Bold";

$fn = 48;

// Preset outer sizes [length, width, overall height]. All four
// hold the default contents pocket; only the outside changes.
function preset_dims(preset) =
    preset == "A slim" ? [102, 42, 10] :
    preset == "B long" ? [116, 50, 14] :
    preset == "C square-ish" ? [106, 82, 12] :
    preset == "D large" ? [128, 66, 18] :
    [outer_length, outer_width, outer_height];

// Lettered part selectors pin the preset so the manifest can
// render every preset size; plain Box/Lid/Assembled follow the
// size_preset parameter.
function part_preset() =
    part_to_render == "Box A" || part_to_render == "Lid A" ? "A slim" :
    part_to_render == "Box B" || part_to_render == "Lid B" ? "B long" :
    part_to_render == "Box C" || part_to_render == "Lid C" ? "C square-ish" :
    part_to_render == "Box D" || part_to_render == "Lid D" ? "D large" :
    size_preset;

dims = preset_dims(part_preset());
outer_l = dims[0];
outer_w = dims[1];
outer_h = dims[2];
base_h = outer_h - lid_t;
inner_l = outer_l - 2 * wall;
inner_w = outer_w - 2 * wall;
pocket_l = contents_length + pocket_clearance;
pocket_w = contents_width + pocket_clearance;
cavity_depth = base_h - floor_t;

assert(outer_l <= build_volume()[0] && outer_w <= build_volume()[1]
       && outer_h + plug_depth <= build_volume()[2],
       "gift box exceeds the P1S build plate");
assert(!pocket_rails
       || (inner_l >= pocket_l + 3.4 && inner_w >= pocket_w + 3.4),
       "pocket rails do not fit inside the box; enlarge the outer size");
assert(cavity_depth >= contents_thickness + contents_clearance,
       "cavity too shallow for the contents plus clearance");
assert(detent > plug_clearance,
       "detent must protrude past the plug clearance to click");
assert(text_depth < lid_t && text_depth < floor_t,
       "text depth must stay inside the lid plate and floor");

// Estimated rendered width of a text line. OpenSCAD exposes no
// text metrics, so this uses a conservative average glyph width
// for a bold sans; it sizes and bounds the text, it does not
// prove a custom font fits.
function est_text_width(line, size) = len(line) * size * 0.75;

function fit_size(line, max_w, max_size) =
    len(line) == 0 ? max_size :
    min(max_size, max_w / (len(line) * 0.75));

// Two debossed lines centered at the origin, cut from z = -0.1
// up to text_depth. The caller places this on a face-down face;
// geometry is mirrored in Y so the text reads correctly after
// the part flips over its long (X) edge.
module debossed_text(line1, line2, max_w, max_h, y_shift = 0) {
    size1 = text_size > 0 ? text_size
        : fit_size(line1, max_w, max_h * 0.42);
    size2 = fit_size(line2, max_w, size1 * 0.62);
    assert(est_text_width(line1, size1) <= max_w + 0.01
           && est_text_width(line2, size2) <= max_w + 0.01,
           "text line too wide for the face; shorten it or reduce text_size");
    assert(size1 * 1.05 + size2 * 1.05 <= max_h + 0.01,
           "text lines too tall for the face");
    translate([0, y_shift, 0])
    scale([1, -1, 1])
        translate([0, 0, -0.1])
            linear_extrude(height = text_depth + 0.1) {
                if (len(line1) > 0)
                    translate([0, size1 * 0.62, 0])
                        text(line1, size = size1, font = text_font,
                             halign = "center", valign = "center");
                if (len(line2) > 0)
                    translate([0, -size2 * 0.85, 0])
                        text(line2, size = size2, font = text_font,
                             halign = "center", valign = "center");
            }
}

module centered_rounded_box(length, width, height, r) {
    translate([-length / 2, -width / 2, 0])
        rounded_box([length, width, height], r = r);
}

module pocket_frame() {
    rail_t = 1.2;
    rail_h = min(3, cavity_depth - 1);
    assert(rail_h > 0.5, "cavity too shallow for pocket rails");
    translate([0, 0, floor_t]) {
        for (sy = [-1, 1])
            translate([0, sy * (pocket_w / 2 + rail_t / 2), rail_h / 2])
                cube([pocket_l + 2 * rail_t, rail_t, rail_h],
                     center = true);
        for (sx = [-1, 1])
            translate([sx * (pocket_l / 2 + rail_t / 2), 0, rail_h / 2])
                cube([rail_t, pocket_w, rail_h], center = true);
        // Tie the frame to the walls where there is dead space.
        if (inner_w - (pocket_w + 2 * rail_t) > 6)
            for (fx = [-0.3, 0.3])
                for (sy = [-1, 1]) {
                    y0 = pocket_w / 2 + rail_t;
                    translate([fx * pocket_l,
                               sy * (y0 + inner_w / 2) / 2, rail_h / 2])
                        cube([rail_t, inner_w / 2 - y0 + 0.1, rail_h],
                             center = true);
                }
        if (inner_l - (pocket_l + 2 * rail_t) > 6)
            for (sx = [-1, 1]) {
                x0 = pocket_l / 2 + rail_t;
                translate([sx * (x0 + inner_l / 2) / 2, 0, rail_h / 2])
                    cube([inner_l / 2 - x0 + 0.1, rail_t, rail_h],
                         center = true);
            }
    }
}

module box() {
    color([0.35, 0.45, 0.65])
    difference() {
        union() {
            difference() {
                centered_rounded_box(outer_l, outer_w, base_h,
                                     corner_radius);
                translate([0, 0, floor_t])
                    centered_rounded_box(
                        inner_l, inner_w, base_h,
                        max(corner_radius - wall, 1));
            }
            if (pocket_rails)
                pocket_frame();
        }
        // Finger scoop: dip the front wall top at center.
        if (finger_scoop)
            translate([0, -outer_w / 2, floor_t + 2.2])
                cylinder(r = 10, h = base_h);
        // Date stamp debossed into the underside.
        debossed_text(base_text_1, base_text_2,
                      outer_l - 14, outer_w - 10);
    }
}

module lid() {
    // Print orientation: plate down, plug tabs up. The thumb
    // notch sits on the +Y edge here so flipping the lid over
    // its long edge to seat it lands the notch at the front.
    tab_t = 1.6;
    color([0.75, 0.78, 0.85])
    difference() {
        union() {
            centered_rounded_box(outer_l, outer_w, lid_t,
                                 corner_radius);
            // Segmented plug tabs, clear of the notch center.
            for (sy = [-1, 1])
                for (fx = [-0.30, 0.30])
                    translate([fx * outer_l,
                               sy * (inner_w / 2 - plug_clearance)
                                   - sy * tab_t / 2,
                               lid_t + plug_depth / 2])
                        cube([16, tab_t, plug_depth], center = true);
            for (sx = [-1, 1])
                translate([sx * (inner_l / 2 - plug_clearance)
                               - sx * tab_t / 2,
                           0, lid_t + plug_depth / 2])
                    cube([tab_t, 14, plug_depth], center = true);
            // Snap detent bumps on the long-side tabs, near the tip.
            for (sy = [-1, 1])
                for (fx = [-0.30, 0.30])
                    translate([fx * outer_l,
                               sy * (inner_w / 2 - plug_clearance)
                                   + sy * detent / 2,
                               lid_t + plug_depth - 1.0])
                        cube([10, detent, 1.2], center = true);
        }
        if (thumb_notch)
            translate([0, outer_w / 2, -0.1])
                cylinder(r = 9, h = lid_t + 0.2);
        // Name debossed into the lid top face (the z = 0 face in
        // print orientation).
        // Shifted away from the notch edge (print +Y) so the
        // second line clears the notch semicircle.
        debossed_text(lid_text_1, lid_text_2,
                      outer_l - 14, outer_w - 18, y_shift = -5);
    }
}

if (part_to_render == "Box" || part_to_render == "Box A"
    || part_to_render == "Box B" || part_to_render == "Box C"
    || part_to_render == "Box D") {
    box();
} else if (part_to_render == "Lid" || part_to_render == "Lid A"
    || part_to_render == "Lid B" || part_to_render == "Lid C"
    || part_to_render == "Lid D") {
    lid();
} else if (part_to_render == "Assembled") {
    // Preview only: lid flipped and exploded above the box,
    // notch at the front, name reading correctly from above.
    box();
    translate([0, 0, base_h + lid_t + plug_depth + 10])
        rotate([180, 0, 0])
            lid();
} else {
    assert(false, str("unknown part_to_render: ", part_to_render));
}
