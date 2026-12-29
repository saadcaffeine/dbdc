---
title: Electronics
nav_order: 3.5
description: "TunnyBraille v0.4 electronics: ESP32-S3, two A4988 driver boards running three N20 gearmotors, and six DRV5023 hall switches. Schematic, breadboard wiring and driver control."
---

# Electronics (v0.4)
{: .no_toc }

{: .warning }
> Draft. Nothing on this page has been built or tested yet. Check every part against its datasheet before you power anything.

1. TOC
{:toc}

The 3-cell prototype uses an **ESP32-S3** and **two A4988 stepper-driver boards**. Each A4988 has two current-limited H-bridges, one per stepper coil, and here each coil output runs one N20 gearmotor instead. One board runs cells 1 and 2, and the second runs cell 3, with one channel spare for a fourth cell. Six **DRV5023 hall switches** report each cell's index pulse (once per position) and home position.

## Schematic

![Schematic: USB-C power and 3.3 V regulator, ESP32-S3-WROOM-1 with GPIO net labels, two A4988 driver boards with motors, decoupling and EN pull-ups, six hall-switch inputs with pull-ups and filters, buttons, VM sense divider, debug and expansion headers](assets/images/dbdc_schematic.svg)

[Open the schematic full size](assets/images/dbdc_schematic.svg). It is drawn from [`hardware/electronics/dbdc_esp32s3_schematic.py`](https://github.com/saadcaffeine/dbdc/blob/main/hardware/electronics/dbdc_esp32s3_schematic.py) with [schemdraw](https://schemdraw.readthedocs.io/). A KiCad version is still to do.

## Breadboard wiring

![Breadboard view: ESP32-S3-DevKitC-1 above a full-size breadboard holding two A4988 boards, six 10k hall pull-ups, two EN pull-ups and two buttons; six hall switches on leads above, three N20 motors, two 100 µF capacitors and a 9 V supply below](assets/images/dbdc_breadboard.svg)

[Open the wiring diagram full size](assets/images/dbdc_breadboard.svg). It is drawn from [`hardware/electronics/dbdc_breadboard.py`](https://github.com/saadcaffeine/dbdc/blob/main/hardware/electronics/dbdc_breadboard.py). A4988 clone boards print their pin names on the underside, and the order can differ, so wire by the labels on your board, not by position.

## GPIO map

| ESP32-S3 GPIO | Net | Goes to |
|---|---|---|
| 4 / 5 / 6 | STEP1 / DIR1 / EN1 | Driver 1 (cells 1 and 2) |
| 7 / 15 / 16 | STEP2 / DIR2 / EN2 | Driver 2 (cell 3, coil 2 spare) |
| 8 | DRV_RST | RST and SLP of both drivers (linked on each board) |
| 10 / 11 / 12 | IDX1 / IDX2 / IDX3 | Index hall switches; PCNT units 0–2 |
| 13 / 14 / 21 | HOME1 / HOME2 / HOME3 | Home hall switches; interrupts |
| 42 / 47 | IDX4 / HOME4 | Expansion header, for a fourth cell on driver 2's coil 2 |
| 38 / 39 | BTN_L / BTN_R | Pan buttons to GND, internal pull-ups |
| 1 | VM_SENSE | Motor supply ÷ 4.03 (100k / 33k) |
| 19 / 20 | USB D− / D+ | Native USB: power, flashing, serial for BRLTTY |
| 40 / 41 | EXP_SDA / EXP_SCL | Expansion header (I²C) |

Each driver board also needs **MS1 to 3.3 V** (half-step mode; MS2 and MS3 stay open, pulled low inside), **VDD to 3.3 V** so its logic levels match the ESP32, a **10 kΩ pull-up on EN**, and a **100 µF electrolytic capacitor (≥ 25 V)** across VMOT and GND, right beside the board.

## Power

- **Logic:** USB 5 V, regulated to 3.3 V for the ESP32, the hall switches and the drivers' VDD.
- **Motors:** a separate **9–12 V, 2 A** supply into VMOT. The A4988 needs at least 8 V, so USB 5 V cannot run the motors.
- **N20 voltage:** a 12 V N20 on a 9 V supply runs at about 75 % of its rated speed. A 6 V N20 also works if EN is PWM'd at no more than about 65 %.
- Join all grounds. Never bridge the 3.3 V and motor rails, and never plug or unplug a motor while VMOT is live: that can destroy an A4988.

## Driving DC motors with an A4988

The A4988 has no direction input per bridge. Its built-in sequencer (the "translator") sets the polarity of both coils together, and each STEP pulse moves it one state. In half-step mode there are 8 states, and between them they cover every combination of the two motors:

| State | Coil 1 (1A/1B) | Coil 2 (2A/2B) | Motors |
|---|---|---|---|
| 0 (Home, after reset) | +70 % | +70 % | both forward |
| 1 | 0 | +100 % | coil 1 motor stopped, coil 2 forward |
| 2 | −70 % | +70 % | coil 1 reverse, coil 2 forward |
| 3 | −100 % | 0 | coil 1 reverse, coil 2 stopped |
| 4 | −70 % | −70 % | both reverse |
| 5 | 0 | −100 % | coil 1 stopped, coil 2 reverse |
| 6 | +70 % | −70 % | coil 1 forward, coil 2 reverse |
| 7 | +100 % | 0 | coil 1 forward, coil 2 stopped |

"Forward" means whichever way a motor turns in state 0. Check each motor once and swap its leads if needed.

- **Set directions:** put EN high (outputs off), pulse STEP until the translator reaches the state you want (DIR sets which way it counts), then put EN low. The translator keeps counting while EN is high, so the motors see no glitches. STEP needs at least 1 µs high and 1 µs low, so a jump of up to 4 states takes well under 50 µs.
- **Speed:** PWM on EN, which is active low. Start around 1–5 kHz and tune.
- **Stop:** EN high stops both motors on a board (they coast). To stop just one, step to a state where its coil is at 0. The worm holds each disc once its motor stops. If a disc coasts past its position, start the stop slightly before the target index pulse.
- **Known start:** pulse DRV_RST low to reset both translators to state 0. Wait about 1 ms after it goes high before stepping, because SLP is linked to RST.
- **At boot:** EN has an internal pull-down, so without the 10 kΩ pull-ups the motors would start in state 0 as soon as VMOT is on.

## Current limit

Set the current limit with the board's trimpot **before connecting motors**. The limit is I<sub>max</sub> = Vref / (8 × R<sub>sense</sub>), with Vref measured between the trimpot's metal centre and GND. Boards with **R100 (0.1 Ω)** sense resistors give I<sub>max</sub> = 1.25 × Vref; some clones use 0.2 Ω. Start at **Vref ≈ 0.4 V (0.5 A)** with 0.1 Ω. A motor alone on a board gets 100 % of I<sub>max</sub>; with both running, each gets 70 %.

## Checking a second-hand A4988

1. **Diode test, unpowered**, with the meter in diode mode, not on a resistance range. Red on GND and black on each of 1A, 1B, 2A, 2B: about 0.4–0.7 V. Red on each output and black on VMOT: about 0.4–0.7 V. Reversed: open. An output that reads open both ways, or a short anywhere, means a damaged board.
2. **First power-up** from a supply limited to about 100 mA, with no motor: a few mA at idle, a cool chip, and a Vref that turns smoothly from 0 to about 2 V.
3. **Output test:** a 100 Ω resistor or a small stepper across each coil while you pulse STEP. The voltage should flip polarity every couple of pulses on both coils.
