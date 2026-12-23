// =====================================================================
//  TunnyBraille slim variant -- single-cell BELT test rig (v0.0, untested)
//
//  SPDX-FileCopyrightText: 2026 Saad Chinoy
//  SPDX-License-Identifier: CERN-OHL-S-2.0
//  Source location: https://github.com/saadcaffeine/dbdc
//
//  The v0.2 cam disc is replaced by a closed belt loop running front-back:
//  teeth on the inside drive it round two pulleys, and the same two de Bruijn
//  B(4,3) cam tracks ride on the outside as bumps. The pins read the top run.
//  64 positions x 2.5 mm = 160 mm of belt = 80 GT2 teeth (2 mm pitch).
//
//  This is the single-cell test rig from claude/design/slim-variant.md, built
//  to measure the open questions before any multi-cell layout:
//    - position error at the pins vs drag, in both directions (belt stretch)
//    - tooth skip margin, creep under preload, tracking drift, bump fatigue
//  Choices that follow the review of that note:
//    - the pin window sits right after the DRIVE pulley on the top run
//      (pin_window_y), so the stretchy span between pulley and pins is short
//    - teeth only in a central band (tooth_w); the belt's edge lands ride on
//      two support rails under the top run, clear of the teeth
//    - bump and tooth positions are laid out along the belt's pitch line, so
//      the straight run is correct whatever the bending on the pulleys
//    - home: a 1.5 x 1 mm magnet in the belt's right edge, seen by a hall
//      switch beside the top run; index: the v0.2 worm collar magnet, once
//      per worm turn = once per position
//  The drive is NOT packed to the 6.2 mm cell pitch: the worm wheel and motor
//  sit beside the belt. That is fine for a single-cell rig; packing many cells
//  is the open "Gap 2" question in the design note.
//
//  Reuses the v0.2 worm, N20 model, de Bruijn sequence and cam profile from
//  dbdc_3cell.scad (keep this file next to it).
//
//  Not modelled yet: pin return, fasteners joining the rail, guide and base
//  to the side plates (they butt against the plates; glue or add pockets),
//  the belt tensioner screw (the idler shaft sits in a +/-3 mm slot).
//  Long parts: the side plates and base (~85 mm) carry strain-relief windows
//  and underside grooves. The TPU belt prints on edge, as a loop, no splice.
//
//  Coordinates: belt width along X, belt runs along Y (reader at -Y), Z up.
//  Belt pitch line: top run at z = +r_p, pulleys at y = -/+ C/2.
//
//  Views:  view = "assembly" | "exploded" | "end_view" | "piece" (one part in place) |
//          print_belt, print_drive_pulley, print_idler_pulley, print_worm,
//          print_plate_left, print_plate_right, print_rail, print_guide,
//          print_base
//    openscad -D 'view="print_belt"' -o belt.stl tunny_belt_cell.scad
// =====================================================================

include <dbdc_3cell.scad>

/* [View] */
part = "none";      // keeps the included v0.2 file from drawing itself
view = "assembly";
// pattern shown at the pins, as a braille dot list ("h")
show = [1, 2, 5];

/* [Belt] */
tooth_p   = 2.0;      // GT2 tooth pitch; 2.5 gives custom teeth in phase with the positions
pul_teeth = 20;       // pulley teeth: 20T GT2 -> pitch dia 12.73, 16 positions per turn
pld       = 0.254;    // pitch line -> tooth land (GT2)
tooth_h   = 0.75;     // tooth height (GT2)
tooth_top = 0.70;     // tooth width at the tip   (approximate GT2 shape; tune for TPU)
tooth_bot = 1.40;     // tooth width at the root
tooth_w   = 2.6;      // width of the central toothed band
back_t    = 1.6;      // pitch line -> outer surface of the belt at a "0" bit
belt_w    = 2 * track_w;   // 4.1: two 2.05 mm tracks, as on the v0.2 disc
samp      = 0.1;      // belt outline sample step (mm along the pitch line)
// home magnet in the belt's right edge (pocket from the side)
hm_d = 1.5;  hm_t = 1.0;
hm_index = 3;         // belt index carrying the magnet; at the home position it sits
                      // hm_index * dot_pitch behind the middle pin, beside the home switch

/* [Pulleys] */
pul_clear  = 0.25;    // belt edge -> flange
flange_t   = 0.8;
flange_h   = 0.9;     // flange rises this far above the pitch radius
pul_shaft_d = 3.0;    // steel shafts, same 3 mm rod as the v0.2 axle
pul_bore   = 3.2;     // idler spins on its shaft
grip_bore  = 2.9;     // drive pulley presses onto its shaft
tension    = 3.0;     // +/- travel of the idler shaft slot (belt tensioning)

/* [Worm drive on the drive pulley] */
wheel_teeth = 16;     // = positions per pulley turn: one worm turn = one position
wheel_t     = 3.0;

/* [Pins and frame] */
pin_window_y = 12;    // middle pin, measured from the drive pulley centre
rail_len   = 26;      // support rails under the top run, centred on the window
rail_h     = 4.0;
guide_h2   = 5.0;
plate_t    = 3.0;
side_clear = 0.6;
base_t2    = 3.0;

// ---------------- derived ----------------
Lb   = L * dot_pitch;                         // 160
n_bt = Lb / tooth_p;                          // 80 teeth
assert(abs(n_bt - round(n_bt)) < 1e-6, "belt length must be a whole number of teeth");
r_p  = pul_teeth * tooth_p / PI / 2;          // pulley pitch radius 6.366
Cd   = (Lb - 2 * PI * r_p) / 2;               // centre distance 60
pos_per_turn = 2 * PI * r_p / dot_pitch;      // 16
assert(abs(pos_per_turn - wheel_teeth) < 1e-6, "wheel teeth must equal positions per pulley turn");
yD   = -Cd / 2;                               // drive pulley (front)
yI   =  Cd / 2;                               // idler pulley (back)
y_win = yD + pin_window_y;
s_win = y_win - yD;                           // pitch-line coordinate of the middle pin
k_show = find_k(show);

// path along the pitch line: top run front->back, back arc, bottom run, front arc
function path_pt(s) =
    let(t = ((s % Lb) + Lb) % Lb, a1 = Cd, a2 = Cd + PI * r_p, a3 = 2 * Cd + PI * r_p)
    t < a1 ? [[yD + t, r_p], [0, 1]]
  : t < a2 ? let(f = (t - a1) / r_p * 180 / PI) [[yI + r_p * sin(f), r_p * cos(f)], [sin(f), cos(f)]]
  : t < a3 ? [[yI - (t - a2), -r_p], [0, -1]]
  : let(f = (t - a3) / r_p * 180 / PI) [[yD - r_p * sin(f), -r_p * cos(f)], [-sin(f), -cos(f)]];

function pmod(a, m) = ((a % m) + m) % m;
function tooth_shape(d, top, bot) =
    d <= top / 2 ? 1 : d >= bot / 2 ? 0 : (1 + cos(180 * (d - top/2) / ((bot - top) / 2))) / 2;
function tooth_at(sig) = let(m = pmod(sig, tooth_p), d = min(m, tooth_p - m))
    tooth_shape(d, tooth_top, tooth_bot);
NS = round(Lb / samp);

// one cam track of the belt (t = 0 left, 1 right), belt advanced by k positions
module track_body_2d(t, k) {
    outer = [for (i = [0 : NS - 1]) let(s = i * samp, P = path_pt(s),
                 p = (s + k * dot_pitch - s_win) / dot_pitch)
             P[0] + P[1] * (back_t + dot_height * cam_f(t, p))];
    inner = [for (i = [0 : NS - 1]) let(P = path_pt(i * samp)) P[0] - P[1] * pld];
    polygon(concat(outer, inner), [[for (i = [0 : NS - 1]) i], [for (i = [0 : NS - 1]) NS + i]]);
}
module teeth_2d(k) {
    outer = [for (i = [0 : NS - 1]) let(P = path_pt(i * samp)) P[0] - P[1] * (pld - 0.05)];
    inner = [for (i = [0 : NS - 1]) let(s = i * samp, P = path_pt(s))
             P[0] - P[1] * (pld + tooth_h * tooth_at(s + k * dot_pitch))];
    polygon(concat(outer, inner), [[for (i = [0 : NS - 1]) i], [for (i = [0 : NS - 1]) NS + i]]);
}
// 2D (y, z) drawn in the XY plane, extruded along X
module yz() { multmatrix([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]]) children(); }

module belt(k = 0) {
    difference() {
        union() {
            translate([-belt_w/2, 0, 0]) yz() linear_extrude(belt_w/2 + 0.01) track_body_2d(0, k);
            yz() linear_extrude(belt_w/2) track_body_2d(1, k);
            translate([-tooth_w/2, 0, 0]) yz() linear_extrude(tooth_w) teeth_2d(k);
        }
        // home magnet pocket in the right edge
        let(s = s_win + hm_index * dot_pitch - k * dot_pitch, P = path_pt(s),
            c = P[0] + P[1] * ((back_t - pld) / 2))
            translate([belt_w/2 - hm_t - 0.1, c[0], c[1]]) rotate([0, 90, 0])
                cylinder(d = hm_d + 0.1, h = hm_t + 0.2, $fn = 20);
    }
}

// pulley: smooth lands under the belt edges, grooves in the central band, two flanges
function groove_r(a, a0) =
    let(arc = pmod((a - a0) * PI / 180 * r_p, tooth_p), d = min(arc, tooth_p - arc))
    r_p - pld - (tooth_h + 0.1) * tooth_shape(d, tooth_top + 0.15, tooth_bot + 0.2);
module pulley_core(a0, bore, left_cone = false) {
    land_w = (belt_w + 2 * pul_clear - tooth_w) / 2;
    difference() {
        union() {
            for (sx = [-1, 1]) translate([sx > 0 ? tooth_w/2 : -tooth_w/2 - land_w, 0, 0])
                yz() linear_extrude(land_w) circle(r = r_p - pld - 0.05, $fn = 96);
            translate([-tooth_w/2 - 0.01, 0, 0]) yz() linear_extrude(tooth_w + 0.02)
                polygon([for (i = [0 : 359]) let(a = i, rr = groove_r(a, a0)) rr * [cos(a), sin(a)]]);
            // flanges: the one that prints on top is a cone (<= ~50 deg overhang, no support)
            translate([-x_fl, 0, 0]) rotate([0, 90, 0])
                cylinder(r1 = left_cone ? hub_r2 : r_p + flange_h, r2 = r_p + flange_h, h = flange_t, $fn = 96);
            translate([belt_w/2 + pul_clear, 0, 0]) rotate([0, 90, 0])
                cylinder(r1 = r_p - pld - 0.05, r2 = r_p + flange_h, h = flange_t, $fn = 96);
        }
        yz() translate([0, 0, -20]) linear_extrude(40) circle(d = bore, $fn = 24);
    }
}
x_fl = belt_w/2 + pul_clear + flange_t;          // outer face of a flange (3.1)
hub_r2 = 6.4;                                      // hub radius at the flange (clears the worm)
rp_w = wheel_teeth * gm / 2;                       // wheel pitch radius 7.5
cd_w = rp_w + worm_pd / 2 + mesh_clear;            // wheel axis -> worm axis
x_w  = -(x_fl + side_clear + worm_pd / 2 + gm);    // worm and wheel plane: worm clears the flange
wheel_skew = tan(lead_ang) * wheel_t / rp_w * 180 / PI;

module drive_pulley(a0 = 0) {
    pulley_core(a0, grip_bore, true);
    difference() {
        union() {
            // hub out to the wheel, flaring so the flange above it prints without support
            translate([x_w + wheel_t/2 - 0.01, 0, 0]) rotate([0, 90, 0])
                cylinder(r1 = 4.5, r2 = hub_r2, h = -x_fl - x_w - wheel_t/2 + 0.02, $fn = 48);
            translate([x_w - wheel_t/2, 0, 0]) yz()
                linear_extrude(wheel_t, twist = wheel_skew, slices = 3) spur_2d(wheel_teeth, gm);
        }
        yz() translate([0, 0, -20]) linear_extrude(40) circle(d = grip_bore, $fn = 24);
    }
}
module idler_pulley(a0 = 0) { pulley_core(a0, pul_bore); }

// groove phase so a groove meets a belt tooth on each arc
function first_tooth_s(s0, k) = s0 + pmod(-(s0 + k * dot_pitch), tooth_p);
function arc_groove_angle(front, k) =
    let(s0 = front ? 2 * Cd + PI * r_p : Cd, st = first_tooth_s(s0, k), f = (st - s0) / r_p * 180 / PI)
    front ? atan2(-cos(f), -sin(f)) : atan2(cos(f), sin(f));

// ---- pins ----
bump_top = r_p + back_t + dot_height;
guide_b  = bump_top + 0.7;
z_top2   = guide_b + guide_h2;
module pins_belt(k) {
    for (col = [0, 1]) for (j = [-1, 0, 1]) {
        y = y_win + j * dot_pitch;
        z0 = r_p + back_t + dot_height * cam_f(col, k + j);
        translate([col_x[col], y, z0 + pin_d/2]) {
            sphere(d = pin_d, $fn = 16);
            cylinder(d = pin_d, h = z_top2 - (r_p + back_t) - pin_d/2, $fn = 16);
        }
    }
}

// ---- worm placement: under the wheel, axis along +Y, motor pointing back ----
worm_y = yD; worm_z = -cd_w;
module worm_placed(spin = 0) {
    translate([x_w, worm_y, worm_z]) rotate([-90, 0, 0]) rotate([0, 0, spin]) {
        worm(0);
        translate([0, 0, -worm_len/2 - journal_out]) cylinder(d = journal_d, h = journal_in + journal_out, $fn = 20);
        translate([0, 0, idx_mag_s]) rotate([0, 90, 0]) translate([0, 0, collar_r - idx_mag_t - 0.05])
            cylinder(d = idx_mag_d, h = idx_mag_t, $fn = 20);
    }
}
module motor_placed() { translate([x_w, worm_y, worm_z]) rotate([-90, 0, 0]) translate([0, 0, motor_start]) n20(); }

// ---- frame ----
x_pl_l = x_w - mot_w/2 - 0.6;                     // left plate inner face (motor side)
x_pl_r = max(x_fl + side_clear, belt_w/2 + 0.4 + hall_t + 0.5);   // right plate inner face (clears the home switch)
z_bot  = worm_z - mot_h/2 - 0.6;                  // base top
y_front = yD - r_p - back_t - dot_height - 2.5;
y_back  = yI + r_p + back_t + dot_height + tension + 2.5;
mot_y0 = worm_y + motor_start;                    // gearbox face
mot_y1 = mot_y0 + gbox_len + can_len + tail_len;
y_back2 = max(y_back, mot_y1 + 1.5);

module plate_2d(right) {
    difference() {
        hull() for (y = [y_front + 3, y_back2 - 3]) for (z = [z_bot - base_t2 + 3, z_top2 - 3])
            translate([y, z]) circle(r = 3, $fn = 24);
        // strain relief / lightening windows: break up the long plate so it can't build
        // warping stress along its length (see the print notes)
        for (yc = [yD + 14, yI - 14]) hull() for (dy = [-6, 6])
            translate([yc + dy, -0.5]) circle(r = 2.5, $fn = 24);
        // shafts: drive fixed, idler in a tension slot
        translate([yD, 0]) circle(d = pul_shaft_d + 0.15, $fn = 24);
        hull() for (dy = [-tension, tension]) translate([yI + dy, 0]) circle(d = pul_shaft_d + 0.3, $fn = 24);
    }
}
module plate(right) {
    translate([right ? x_pl_r : x_pl_l - plate_t, 0, 0]) yz() linear_extrude(plate_t) plate_2d(right);
}
// the rail starts just behind the drive pulley (and its worm wheel) and runs past the window
rail_y0 = yD + max(r_p + flange_h, rp_w + gm) + 0.8;
rail_y1 = y_win + rail_len / 2;
// support rails: two edge rails under the top run with a slot for the teeth,
// joined into one bar that spans the plates
module rail() {
    z1 = r_p - pld - 0.1;                          // rail top, just under the belt land
    difference() {
        translate([x_pl_l, rail_y0, z1 - rail_h]) cube([x_pl_r - x_pl_l, rail_y1 - rail_y0, rail_h]);
        translate([-tooth_w/2 - 0.3, rail_y0 - 1, z1 - tooth_h - 0.6])
            cube([tooth_w + 0.6, rail_y1 - rail_y0 + 2, tooth_h + 0.7]);
        // notch for the home switch beside the belt edge
        translate([belt_w/2 + 0.2, home_y - hall_w/2 - 0.5, z1 - rail_h - 1]) cube([10, hall_w + 1, rail_h + 2]);
    }
}
module guide() {
    difference() {
        translate([x_pl_l, y_win - 7, guide_b]) cube([x_pl_r - x_pl_l, 14, guide_h2]);
        for (col = [0, 1]) for (j = [-1, 0, 1])
            translate([col_x[col], y_win + j * dot_pitch, guide_b - 1]) cylinder(d = pin_d + 2*pin_clear, h = guide_h2 + 2, $fn = 20);
    }
}
// home switch beside the top run's right edge, hm_index positions behind the window
home_y = y_win + hm_index * dot_pitch;
module home_switch() {
    translate([belt_w/2 + 0.4, home_y - hall_w/2, r_p + (back_t - pld)/2 - hall_h/2])
        cube([hall_t, hall_w, hall_h]);
}
// index switch under the worm collar, branded face up
module index_switch() {
    translate([x_w - hall_w/2, worm_y + idx_mag_s - hall_h/2, worm_z - collar_r - 0.5 - hall_t])
        cube([hall_w, hall_h, hall_t]);
}
// base: motor cradle and worm journal block on one plate
module base2() {
    difference() {
        union() {
            translate([x_pl_l, y_front, z_bot - base_t2]) cube([x_pl_r - x_pl_l, y_back2 - y_front, base_t2]);
            // motor cradle (gearbox) and journal block
            translate([x_w - mot_w/2 - 0.6, mot_y0, z_bot - 0.01]) cube([mot_w + 1.2, gbox_len, mot_h/2 + 0.01]);
            translate([x_w - 3, worm_y - worm_len/2 - journal_out - 0.5, z_bot - 0.01])
                cube([6, journal_out + 0.5 - 0.6, worm_z - z_bot + 3]);
        }
        motor_placed_solid();
        translate([x_w, worm_y, worm_z]) rotate([-90, 0, 0]) translate([0, 0, -worm_len/2 - journal_out - 1])
            cylinder(d = journal_d + 2 * journal_clear, h = journal_out + 1.5, $fn = 20);
        // strain-relief grooves across the underside of the long base
        for (yc = [yD + 15, 0, yI - 10]) translate([x_pl_l - 1, yc - 0.6, z_bot - base_t2 - 0.01])
            cube([x_pl_r - x_pl_l + 2, 1.2, base_t2 * 0.5]);
    }
}
module motor_placed_solid() {
    translate([x_w, worm_y, worm_z]) rotate([-90, 0, 0]) translate([0, 0, motor_start]) {
        translate([-mot_w/2 - mfit, -mot_h/2 - mfit, 0]) cube([mot_w + 2*mfit, mot_h + 2*mfit, gbox_len + can_len + tail_len]);
        translate([0, 0, -2]) cylinder(d = 4.2, h = 2.1, $fn = 24);
    }
}
module shafts() {
    for (y = [yD, yI]) translate([x_pl_l - plate_t, y, 0]) rotate([0, 90, 0])
        cylinder(d = pul_shaft_d, h = x_pl_r - x_pl_l + 2 * plate_t, $fn = 24);
}

// ---------------- assembly ----------------
worm_spin = 75;  // worm phase in the assembly (found by interference search)
module assembly2(e = 0) {
    color("SteelBlue") belt(k_show);
    color("Gold") translate([0, 0, e * 0.9]) pins_belt(k_show);
    color("LightSteelBlue") translate([0, 0, e * 1.4]) guide();
    color("Orange") translate([0, 0, 0]) translate([0, -e * 0.3, 0]) translate([0, yD, 0]) drive_pulley(arc_groove_angle(true, k_show));
    color("Orange") translate([0, e * 0.3, 0]) translate([0, yI, 0]) idler_pulley(arc_groove_angle(false, k_show));
    color("Plum") translate([0, 0, -e * 0.25]) rail();
    color("Silver") shafts();
    color("Tomato") translate([-e * 0.3, -e * 0.3, -e * 0.5]) worm_placed(worm_spin);
    translate([-e * 0.3, e * 0.1, -e * 0.5]) motor_placed();
    color("DimGray") translate([e * 0.4, 0, e * 0.4]) home_switch();
    color("DimGray") translate([-e * 0.6, -e * 0.3, -e * 0.5]) index_switch();
    color("Gainsboro", 0.45) translate([-e * 0.8, 0, 0]) plate(false);
    color("Gainsboro", 0.45) translate([e * 0.8, 0, 0]) plate(true);
    color("Tan") translate([0, 0, -e * 1.1]) base2();
}

// ---------------- report ----------------
echo(str("Belt: ", Lb, " mm = ", n_bt, " teeth of ", tooth_p, " mm; pulley ", pul_teeth, "T, pitch dia ",
         2 * r_p, "; centre distance ", Cd, "; ", pos_per_turn, " positions per pulley turn"));
echo(str("Showing k = ", k_show, " (", show, ") at the pins; window ", pin_window_y, " mm after the drive pulley"));
echo(str("Rig envelope: x ", x_pl_l - plate_t, "..", x_pl_r + plate_t, " (", x_pl_r - x_pl_l + 2*plate_t, " wide)",
         ", y ", y_front, "..", y_back2, " (", y_back2 - y_front, " deep)",
         ", z ", z_bot - base_t2, "..", z_top2 + dot_height, " (", z_top2 + dot_height - z_bot + base_t2, " tall)"));
echo(str("Belt loop alone: ", 2 * (Cd / 2 + r_p + back_t + dot_height), " deep x ", 2 * (r_p + back_t + dot_height), " tall"));

// ---------------- part selector ----------------
if (view == "assembly") assembly2(0);
else if (view == "exploded") assembly2(14);
else if (view == "end_view") assembly2(0);
else if (view == "print_belt") rotate([0, -90, 0]) translate([belt_w/2, 0, 0]) belt(0);
else if (view == "print_drive_pulley") rotate([0, -90, 0]) translate([-x_w + wheel_t/2, 0, 0]) drive_pulley();
else if (view == "print_idler_pulley") rotate([0, -90, 0]) translate([x_fl, 0, 0]) idler_pulley();
else if (view == "print_worm") translate([0, 0, worm_len/2]) worm(0);
else if (view == "print_plate_left") rotate([0, -90, 0]) translate([-(x_pl_l - plate_t), 0, 0]) plate(false);
else if (view == "print_plate_right") rotate([0, -90, 0]) translate([-x_pl_r, 0, 0]) plate(true);
else if (view == "print_rail") translate([0, 0, -(r_p - pld - 0.1 - rail_h)]) rail();
else if (view == "print_guide") translate([0, 0, -guide_b]) guide();
else if (view == "print_base") translate([0, 0, -(z_bot - base_t2)]) base2();
// single components in assembly position, for renders (piece = name, ex = explode)
piece = ""; ex = 0;
if (view == "piece") {
    e = ex;
    if (piece == "belt") belt(k_show);
    if (piece == "pins") translate([0, 0, e * 0.9]) pins_belt(k_show);
    if (piece == "guide") translate([0, 0, e * 1.4]) guide();
    if (piece == "drive_pulley") translate([0, -e * 0.3, 0]) translate([0, yD, 0]) drive_pulley(arc_groove_angle(true, k_show));
    if (piece == "idler_pulley") translate([0, e * 0.3, 0]) translate([0, yI, 0]) idler_pulley(arc_groove_angle(false, k_show));
    if (piece == "rail") translate([0, 0, -e * 0.25]) rail();
    if (piece == "shafts") shafts();
    if (piece == "worm") translate([-e * 0.3, -e * 0.3, -e * 0.5]) worm_placed(worm_spin);
    if (piece == "motor") translate([-e * 0.3, e * 0.1, -e * 0.5]) motor_placed();
    if (piece == "switches") { translate([e * 0.4, 0, e * 0.4]) home_switch(); translate([-e * 0.6, -e * 0.3, -e * 0.5]) index_switch(); }
    if (piece == "plate_left") translate([-e * 0.8, 0, 0]) plate(false);
    if (piece == "plate_right") translate([e * 0.8, 0, 0]) plate(true);
    if (piece == "base") translate([0, 0, -e * 1.1]) base2();
}
