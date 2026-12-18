// Exploded view for the TunnyBraille poster. Put next to dbdc_3cell.scad.
// Opens as the whole exploded view; -D sel=N (0-27) exports one part.
// E sets how far apart the parts are pulled (mm).
include <dbdc_3cell.scad>
part = "none";
E = 70;
sel = -2;
function dx(c) = (c - (n_cells-1)/2) * E * 0.28;
function wu(c) = worm_P(c) / norm(worm_P(c));
module home_sensor(c) {
    hx = cell_x(c) + gear_x0 + gear_t + hall_gap;
    translate([hx, -hall_w/2, home_top - hall_h]) cube([hall_t, hall_w, hall_h]);
    for (i = [-1:1]) translate([hx + hall_t/2, i * 1.27, sens_bot - 3])
        cylinder(d = 0.4, h = home_top - hall_h - sens_bot + 3, $fn = 8);
}
module index_sensor(c) {
    sg = slot_sign(wslot(c)); x = cell_x(c) + gear_xc;
    mirror([0, sg > 0 ? 0 : 1, 0]) {
        translate([x - hall_w/2, idx_face_y, -idx_mag_s - hall_h/2]) cube([hall_w, hall_t, hall_h]);
        for (i = [-1:1]) translate([x + i * 1.27, idx_face_y + hall_t/2, -idx_mag_s + hall_h/2])
            cylinder(d = 0.4, h = tower_top + idx_mag_s + 3, $fn = 8);
    }
}
module wormset(c) { u = wu(c); translate([dx(c), u[0]*E*0.32, u[1]*E*0.32]) children(); }
module motorset(c) {
    a = worm_alpha(c); ax = [0, -sin(a), cos(a)];
    wormset(c) translate(ax * E * 0.3) children();
}
module pieces(i) {
    if (i == 0) translate([-E*1.25, 0, 0]) panel_left();
    if (i == 1) translate([E*1.25, 0, 0]) panel_right();
    if (i == 2) translate([0, 0, E*0.95]) guide_plate();
    if (i == 3) translate([0, -E*0.75, 0]) motor_rail(0);
    if (i == 4) translate([0, E*0.75, 0]) motor_rail(1);
    if (i == 5) translate([0, 0, -E*0.55]) sensor_rail();
    if (i == 6) translate([0, 0, -E*0.95]) base();
    if (i == 7) translate([0, -E*1.0, E*0.35]) worm_comb(0);
    if (i == 8) translate([0, E*1.0, E*0.35]) worm_comb(1);
    if (i == 9) translate([-E*0.15, 0, 0]) axle();
    for (c = [0:n_cells-1]) {
        if (i == 10 + c) translate([dx(c) + cell_x(c), 0, 0]) rotate([cell_k(c) * step_ang, 0, 0]) disc();
        if (i == 13 + c) wormset(c) drive(c, cell_k(c) * step_ang);
        if (i == 16 + c) motorset(c) motor_of(c);
        if (i == 19 + c) translate([dx(c), 0, E*0.55]) pins_of(c);
        if (i == 22 + c) translate([dx(c), 0, -E*0.55]) home_sensor(c);
        if (i == 25 + c) translate([dx(c), (slot_sign(wslot(c)))*E*0.75, 0]) index_sensor(c);
    }
}
if (sel == -2) for (i = [0:27]) pieces(i); else pieces(sel);
