/* Infinity cube fidget
 *
 * Eight cubelets in a 2 x 2 x 2 block, connected in a cycle by
 * eight print-in-place barrel hinges with captive pins, so the
 * block folds inside-out endlessly. The one toy in this
 * toolkit; everything else earns its keep.
 *
 * Design notes:
 * - Hinge barrels sit on the outer edge between each connected
 *   pair, with segments alternating ownership: each segment's
 *   web reaches into one cubelet only, and segment gaps carry
 *   real clearance, so segments cannot fuse to both sides.
 *   (A barrel overlapping both cubelets equally locks solid.)
 * - Pins are captive in the barrel bores and print in place;
 *   bore clearance is the tuning knob if hinges feel fused or
 *   sloppy on a given printer.
 * - Cubelets are rounded so corners clear each other through
 *   the fold.
 *
 * Hinge freedom is render-verified only and has not been
 * test-printed yet: print one cube and work the hinges free
 * gently before printing gifts. The helical-egg mechanism
 * from the same source doc was deliberately not included:
 * a dozen iterations fused, escaped, or never moved endlessly,
 * and none showed a successful print.
 *
 * Printing: as modeled, no supports, brim recommended. PLA
 * for crisp hinges; PETG hinges flex but may string in bores.
 */

use <../lib/printer.scad>;

/* [Cube] */
// Cubelet size
cubelet = 20; // [14:1:30]
// Gap between cubelets
gap = 0.6; // [0.3:0.1:1.2]
// Cubelet corner radius
corner_radius = 2; // [1:0.5:4]

/* [Hinge] */
// Barrel radius
barrel_r = 2.4; // [1.8:0.2:3.4]
// Pin radius
pin_r = 1.1; // [0.8:0.1:1.6]
// Bore clearance over the pin
bore_clearance = 0.3; // [0.15:0.05:0.6]
// Segment gap along the barrel
segment_gap = 0.6; // [0.3:0.1:1.2]

pitch = cubelet + gap;
overall = 2 * cubelet + gap;

$fn = 48;

assert(overall <= build_volume()[0], "cube exceeds the P1S build plate");
assert(pin_r + bore_clearance < barrel_r, "bore must fit in the barrel");

module cubelet_at(c) {
    translate(c)
        minkowski() {
            cube(cubelet - 2 * corner_radius, center = true);
            sphere(r = corner_radius);
        }
}

// Hinge in local space: x = pair direction, y = hinge axis,
// z = outward. Barrel on the outer edge, segments alternate
// webs into the two cubelets, captive pin through the bore.
module hinge_local() {
    seg_count = 5;
    span = cubelet - 8; // keep barrel ends clear of corner hinges
    seg_len = (span - (seg_count - 1) * segment_gap) / seg_count;
    difference() {
        union() {
            for (i = [0 : seg_count - 1]) {
                y0 = -span / 2 + i * (seg_len + segment_gap);
                translate([0, y0, 0])
                    rotate([-90, 0, 0])
                        cylinder(r = barrel_r, h = seg_len);
                // Web into alternating cubelet, stopping short
                // of the bore so the pin stays captive-free.
                side = i % 2 == 0 ? -1 : 1;
                translate([0, y0 + seg_len / 2, 0])
                    rotate([0, -side * 45, 0])
                        translate([-1.2, -seg_len / 2, -6])
                            cube([2.4, seg_len, 4.2]);
            }
        }
        // Clearance: each segment keeps only its own cubelet's
        // side below the edge, so it cannot fuse to both.
        for (i = [0 : seg_count - 1]) {
            y0 = -span / 2 + i * (seg_len + segment_gap);
            side = i % 2 == 0 ? -1 : 1;
            translate([side > 0 ? -10 : 0, y0 - 0.1, -10])
                cube([10, seg_len + 0.2, 10]);
        }
        // Pin bore.
        translate([0, -span / 2 - 1, 0])
            rotate([-90, 0, 0])
                cylinder(r = pin_r + bore_clearance, h = span + 2);
    }
    // Captive pin.
    translate([0, -span / 2, 0])
        rotate([-90, 0, 0])
            cylinder(r = pin_r, h = span);
}

// Place a hinge between cubelet centers c1 and c2. Axis is
// chosen perpendicular to the pair direction; the barrel sits
// on the outer edge away from the block center.
module hinge_between(c1, c2) {
    mid = (c1 + c2) / 2;
    p = (c2 - c1) / pitch; // pair direction, unit axis
    // Hinge axis: y for x-pairs, x otherwise.
    a = abs(p[0]) > 0.5 ? [0, 1, 0] : [1, 0, 0];
    // Outward: third axis, signed away from block center.
    o_raw = cross(p, a);
    o = o_raw * (mid[0] * o_raw[0] + mid[1] * o_raw[1] +
                 mid[2] * o_raw[2] >= 0 ? 1 : -1);
    // Re-derive axis so basis is right-handed: a = cross(o, p).
    a2 = cross(o, p);
    edge = mid + o * (cubelet / 2 + 0.4);
    multmatrix([
        [p[0], a2[0], o[0], edge[0]],
        [p[1], a2[1], o[1], edge[1]],
        [p[2], a2[2], o[2], edge[2]],
        [0, 0, 0, 1]
    ]) hinge_local();
}

function center(bx, by, bz) =
    [(bx - 0.5) * pitch, (by - 0.5) * pitch, (bz - 0.5) * pitch];

// Hamiltonian cycle through the eight cubelets.
cycle = [
    [0,0,0], [1,0,0], [1,1,0], [0,1,0],
    [0,1,1], [1,1,1], [1,0,1], [0,0,1]
];

translate([overall / 2, overall / 2, overall / 2]) {
    for (b = cycle)
        cubelet_at(center(b[0], b[1], b[2]));
    for (i = [0 : 7]) {
        b1 = cycle[i];
        b2 = cycle[(i + 1) % 8];
        hinge_between(center(b1[0], b1[1], b1[2]),
                      center(b2[0], b2[1], b2[2]));
    }
}
