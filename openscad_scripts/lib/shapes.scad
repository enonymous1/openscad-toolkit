/*
Shared shape modules for this repo.

Import with `use`, not `include`:

  use <../lib/shapes.scad>;

`use` imports only modules and functions, so nothing here leaks
variables into the Customizer of the model that imports it.
*/

/* Box with rounded vertical corners, sitting on z = 0 with its
   footprint corner at the origin: the solid spans
   [0, dim[0]] x [0, dim[1]] x [0, dim[2]], with each vertical edge
   rounded to radius r. The top and bottom faces stay flat, so a
   part built from this prints flat on the bed with no supports.
   r must be positive and no more than half the smaller footprint
   side; the caller owns that check, since only the caller knows
   which radius is a design choice and which is a mistake. */
module rounded_box(dim, r) {
    hull() {
        translate([r, r, 0]) cylinder(h = dim[2], r = r, $fn = 32);
        translate([dim[0] - r, r, 0]) cylinder(h = dim[2], r = r, $fn = 32);
        translate([r, dim[1] - r, 0]) cylinder(h = dim[2], r = r, $fn = 32);
        translate([dim[0] - r, dim[1] - r, 0])
            cylinder(h = dim[2], r = r, $fn = 32);
    }
}
