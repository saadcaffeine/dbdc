# Changelog

All notable changes to the DBDC hardware, software and documentation.
Versions follow `MAJOR.MINOR` for the hardware; each released version can be certified separately with OSHWA.

## v0.4 (prototype, unreleased)

- **Motor drivers: two A4988 stepper-driver boards** replace the two DRV8833 modules. Each A4988 runs two N20 motors, one per coil. Directions come from stepping its translator to one of 8 half-step states, EN switches the outputs and sets speed by PWM, and the chip's current limit protects stalled motors. See `docs/electronics.md`.
- **Motor supply now 9–12 V** (the A4988 needs VMOT of at least 8 V); USB 5 V powers the logic only. A 12 V N20 is recommended; a 6 V N20 works with EN PWM at no more than about 65 %.
- **Controller: ESP32-S3-DevKitC-1.** New GPIO map: STEP/DIR/EN on GPIO 4/5/6 and 7/15/16, driver reset on GPIO 8, index switches on GPIO 10–12 (PCNT), home switches on GPIO 13/14/21, pan buttons on GPIO 38/39.
- **New: draft schematic** (`hardware/electronics/dbdc_esp32s3_schematic.py`) **and Fritzing-style breadboard wiring diagram** (`hardware/electronics/dbdc_breadboard.py`), both drawn as SVG, plus a new Electronics page on the docs site with the GPIO map, power, current-limit setting and a check for second-hand A4988 boards.
- Each A4988 needs a 10 kΩ pull-up on EN (its internal pull-down would otherwise start the motors at boot), MS1 tied high, RST linked to SLP, VDD on 3.3 V and a 100 µF capacitor on VMOT. BOM updated to match.
- `dbdc_panel_left` regenerated for the "DBDC v0.4" label. No other printed part changed.

## v0.3 (prototype, superseded)

- **One magnet part for both sensors.** The home magnet in each wheel is now the same 2 × 1.5 mm magnet as the worm's index magnet (it was 3 × 1 mm), so the BOM needs six of one magnet instead of three each of two.
- The wheel itself is unchanged (1.2 mm thick, same gaps and teeth). A 0.15 mm collar on the wheel's inner (disc) side makes the snug 2.05 mm through-pocket 1.35 mm deep, so the magnet, pressed in from the flat face, ends flush with the collar and 0.15 mm proud of the flat face (`magnet_fit`, `magnet_collar`).
- Clearances, checked by sweeping the magnet and collar through a full turn: 0.35 mm to the pins of this cell and the next, 0.30 mm to the next disc, 0.35 mm to the home hall switch (was 0.5 mm, so the switch sees a stronger field), and no contact with the worm, rails, combs, sensor rail or guide plate with a 0.25 mm margin.
- Changed print files: `dbdc_disc` (magnet pocket and collar) and `dbdc_panel_left` (label now reads "DBDC v0.3"). All other parts are unchanged from v0.2.

## v0.2 (prototype, superseded)

- **No encoder needed.** The worm wheel now has 64 teeth (module 0.94), one per position, so one turn of the worm moves the disc exactly one position.
- **Index sensing:** a 2 × 1.5 mm magnet in a collar on each worm sleeve passes a hall switch held in a tower on the motor rail, giving one pulse per position, centred on the cam's flat top. The front and back worms differ only in the angle of the magnet hole.
- **Home sensing:** a 3 × 1 mm magnet in each wheel and a hall switch on a raised pedestal beside it. Position 0 is the middle index pulse while the home switch is active.
- Plain N20 gearmotors (about 27 mm long instead of 41.5 mm). The unit is 14 mm shorter, and the base, bolts and panels are updated to match.
- Wheel 1.2 mm thick with 0.45 mm gaps; worm 8.9 mm across with a 7.6° lead angle (still self-locking); pins 11.25 / 11.13 mm.
- Recommended hall switch: TI DRV5023 (TO-92), two per cell.

## v0.1 (prototype, superseded)

- First printable 3-cell prototype: one 51 mm two-track de Bruijn cam disc per cell, 120-tooth side worm wheel, worm on an N20 encoder gearmotor, hall-sensor homing.
- Flat-printable frame: two end panels with locating pockets, pin guide plate, front and back motor rails, sensor rail and base, clamped with four M3 bolts.
- `software/dbdc_table.py` generates the pattern-to-position tables (C header, JSON, Markdown) and checks them against the CAD file.
- Design history kept in `hardware/cad/history/`: two-disc cam cell with steppers, worm-driven strips for 8 mm and 4 mm micro steppers.

- Fix: the disc and its worm wheel were joined only by a 10 mm hub, leaving a 0.55 mm gap that the cam had to bridge when printed wheel-face down. The gap is now filled with a solid web out to 0.1 mm inside the cam's lowest radius (`hub_r = R - web_margin`). The gap stays open above the cam surface, where the wheel needs 0.6 mm clearance to the right-hand column of pins.

- Worm support: a 2 mm metal journal pin in each worm's free end runs in a printed comb (front and back), so the worm can't deflect away from the wheel teeth. New parts `dbdc_comb_front` and `dbdc_comb_back`, with matching pockets in the end panels.
- Assembly fix: the base now has a channel for each row of encoder ends instead of closed pockets, so it can slide in after the motors are fitted. With closed pockets, the base and motors could not both be fitted.

- Assembly fix: the rail lip's inner edge moved outward to 0.3 mm beyond the worm's outer diameter. Before, the lip reached 0.45 mm into the worm's path, so a motor with its worm fitted could not be pushed up into place. A swept-path check now covers insertion.

Not yet done: pin return, electronics schematic, firmware, a built and tested unit.
