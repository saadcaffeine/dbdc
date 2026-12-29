// Exports the TunnyBraille parts for the "hi" animation (docs/demo/hi.html).
// Put next to dbdc_3cell.scad. Static parts are exported in place; the disc
// and the two worms in their own local frames, so the page can turn them.
// Example: openscad -D 'sel="disc"' -o disc.stl tunny_anim_parts.scad
// sel="consts" echoes the numbers the page needs as JSON.
include <dbdc_3cell.scad>
part = "none";
sel = "";
worm_slices = 36;
module wormlocal(sl) {
    worm(mag_angle(sl));
    translate([0, 0, idx_mag_s]) rotate([0, 0, mag_angle(sl)]) rotate([0, 90, 0]) translate([0, 0, collar_r - idx_mag_t - 0.05]) cylinder(d = idx_mag_d, h = idx_mag_t, $fn = 20);
    translate([0, 0, -worm_len/2 - journal_out]) cylinder(d = journal_d, h = journal_in + journal_out, $fn = 20);
    translate([0, 0, motor_start - shaft_len]) linear_extrude(shaft_len) d_shape(shaft_d, shaft_flat);
}
module disclocal() { disc(); translate([gear_x0 - magnet_collar, 0, -magnet_r]) rotate([0, 90, 0]) cylinder(d = magnet_d, h = magnet_t, $fn = 20); }
if (sel == "panel_left") panel_left();
if (sel == "panel_right") panel_right();
if (sel == "guide_plate") guide_plate();
if (sel == "rail0") motor_rail(0);
if (sel == "rail1") motor_rail(1);
if (sel == "sensor_rail") sensor_rail();
if (sel == "base") base();
if (sel == "comb0") worm_comb(0);
if (sel == "comb1") worm_comb(1);
if (sel == "axle") axle();
if (sel == "bolts") bolts();
if (sel == "halls") hall_sensors();
if (sel == "motors") for (c = [0:n_cells-1]) motor_of(c);
if (sel == "disc") disclocal();
if (sel == "worm0") wormlocal(0);
if (sel == "worm1") wormlocal(1);
if (sel == "consts") {
  echo(str("JSON{\"R\":",R,",\"dot_height\":",dot_height,",\"pin_d\":",pin_d,",\"z_top\":",z_top,",\"step\":",step_ang,",\"dot_pitch\":",dot_pitch,",\"cell_pitch\":",cell_pitch,",\"dwell\":",dwell,",\"seq\":",seq,
   ",\"cells\":[", [for (c=[0:n_cells-1]) [cell_x(c), gear_xc, worm_P(c)[0], worm_P(c)[1], worm_alpha(c), worm_phase(c,0), worm_phase(c,1)-worm_phase(c,0), wslot(c)]], "]}"));
  cube(1);
}
