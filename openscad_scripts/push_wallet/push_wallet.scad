/* Push wallet, 10 cards
 *
 * Upright-printing rigid wallet for ten cards. No lever and no
 * assembly: a finger slot in the front wall pushes the stack
 * up, retention lips at the mouth click over the stack to
 * hold it in, and hidden leaf springs in the side walls grip
 * the card edges so a partial stack does not rattle.
 *
 * Design notes:
 * - Springs are solid arms unioned into pockets cut into the
 *   side walls, with a guaranteed outer skin: the pocket stops
 *   1.2 mm short of the outside face, so there are no
 *   see-through holes, and every part overlaps its neighbour
 *   so the mesh is a single manifold volume. (Cutting a void
 *   and dropping a separate spring into it is how the source
 *   draft produced slicer non-manifold errors.)
 * - Slot width carries real tolerance over the card width;
 *   grip comes from the spring arms protruding past the slot
 *   face, not from an exact-width slot binding on the cards.
 * - The finger slot roof is a 45-degree teardrop and the
 *   retention lips slope at 45 degrees, so the upright print
 *   needs no supports.
 *
 * Spring grip and lip click are render-verified only and have
 * not been test-printed yet: print one in PETG and check with
 * real cards, full and partial stack, before carrying it.
 *
 * Printing: standing upright as modeled, no supports. PETG
 * for spring flex; PLA springs grip harder and fatigue sooner.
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
num_cards = 10; // [3:1:15]

/* [Wallet] */
// Side wall thickness (houses the springs)
side_wall = 3; // [2.4:0.2:5]
// Front and back wall thickness
face_wall = 2; // [1.2:0.4:4]
// Slot width tolerance over the card width
width_tolerance = 1.2; // [0.6:0.2:2.4]
// Stack tolerance over the card stack
stack_tolerance = 1; // [0.4:0.2:2]
// Spring arm protrusion into the slot
spring_protrusion = 0.5; // [0.2:0.1:1]
// Retention lip overhang per face
lip_overhang = 0.4; // [0.2:0.1:0.8]
// Corner radius
corner_radius = 4; // [2:1:10]

slot_w = card_w + width_tolerance;
slot_d = num_cards * card_t + stack_tolerance;
outer_w = slot_w + 2 * side_wall;
outer_d = slot_d + 2 * face_wall;
floor_t = 3;
outer_h = floor_t + card_h + 1;
skin = 1.2; // guaranteed outer skin over spring pockets

$fn = 64;

assert(num_cards >= 1, "wallet must hold at least one card");
assert(side_wall > skin + 1, "side wall too thin for spring pocket");
assert(outer_w <= build_volume()[0] && outer_d <= build_volume()[1],
       "wallet exceeds the P1S build plate");

module spring(side) {
    // Pocket in the side wall plus a solid arm unioned into it,
    // attached at the bottom, free at the top, protruding past
    // the slot face. side = -1 left, +1 right.
    pocket_depth = side_wall - skin;
    x_face = side < 0 ? side_wall : outer_w - side_wall;
    x_pocket = side < 0 ? skin : outer_w - skin - pocket_depth;
    // Pocket void.
    translate([x_pocket, outer_d / 2 - 3, 12])
        cube([pocket_depth, 6, 30]);
}

module spring_arm(side) {
    x_face = side < 0 ? side_wall : outer_w - side_wall;
    x_arm = side < 0 ? x_face - 1.2 : x_face - spring_protrusion;
    arm_w = 1.2 + spring_protrusion;
    // Arm overlaps the wall below the pocket and protrudes
    // spring_protrusion into the slot.
    translate([x_arm, outer_d / 2 - 2, 8])
        cube([arm_w, 4, 32]);
}

difference() {
    union() {
        difference() {
            rounded_box([outer_w, outer_d, outer_h], r = corner_radius);
            // Card slot, open at the top.
            translate([side_wall, face_wall, floor_t])
                cube([slot_w, slot_d, outer_h]);
            // Spring pockets.
            spring(-1);
            spring(1);
            // Finger slot through the front wall, teardrop roof.
            translate([outer_w / 2, -1, 14])
                rotate([-90, 0, 0])
                    hull() {
                        cylinder(r = 9, h = face_wall + 2);
                        translate([0, -9, 0])
                            rotate([0, 0, 45])
                                cylinder(r = 9 / sqrt(2), h = face_wall + 2,
                                         $fn = 4);
                    }
        }
        spring_arm(-1);
        spring_arm(1);
        // Retention lips at the mouth, 45-degree lead-in.
        for (fy = [face_wall, outer_d - face_wall])
            translate([side_wall, fy, outer_h - 3])
                hull() {
                    cube([slot_w, 0.1, 3]);
                    translate([0, fy < outer_d / 2 ? lip_overhang
                                                   : -lip_overhang, 1.5])
                        cube([slot_w, 0.1, 1.5]);
                }
    }
    // Re-open the slot above the lips' inner faces is not
    // needed: lips protrude into the slot by design.
}
