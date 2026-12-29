---
title: Home
nav_order: 1
description: "TunnyBraille is an open-source, 3D-printable refreshable braille display: one de Bruijn cam disc and one small DC motor per braille cell."
permalink: /
---

# TunnyBraille
{: .fs-9 }

An open-source refreshable braille display. One printed cam disc and one small motor per braille cell, instead of six piezo actuators. Open hardware, built for makerspaces and affordable for many more readers.
{: .fs-6 .fw-300 }

[How it works](how-it-works.md){: .btn .btn-primary .mr-2 } [Try the simulator](demo/hi.html){: .btn .btn-green .mr-2 } [Build guide](build-guide.md){: .btn .mr-2 } [Source on GitHub](https://github.com/saadcaffeine/dbdc){: .btn }

![Rendered 3-cell DBDC prototype: three cam discs with toothed wheels between two end panels, a pin guide plate on top with raised brass pins, and three small gearmotors below](assets/images/dbdc_assembly.png)

{: .warning }
> **v0.4 is a prototype design.** It has been modelled and collision-checked, the print files are ready, and there is a draft [schematic and wiring diagram](electronics.md), but no unit has been built or tested yet. Pin return, a KiCad board and firmware are still to come. Builders and testers are very welcome.

## The idea in four sentences

1. Each braille cell has **one disc with two cam tracks**: one for dots 1-2-3 and one for dots 4-5-6.
2. The three pins of each column rest on **three neighbouring positions** of the rim, 2.5 mm apart, so one disc position sets all six dots.
3. The rim carries a **de Bruijn sequence**, B(4,3), so all **64 braille patterns appear exactly once** in a single turn of a 51 mm disc.
4. A **worm and a plain N20 gearmotor** turn the disc. The wheel has one tooth per position, so the controller counts one pulse per worm turn from a magnet and hall switch, with no encoder. The worm holds the disc with no power, and a finger can't push the dots down.

## Try it in your browser

The [**simulator**](demo/hi.html) is a 3D model of the 3-cell prototype, built from the CAD. Type up to three letters and watch each worm turn its disc the short way round to the right position, at the prototype's real speed, while the pins ride the cams up and down. You can slow it down, rotate the model and zoom in on the reading surface. There's also a [short video and notes](animation.md).

## From 3 cells to a full line

![Concept render of a 40-cell TunnyBraille line: forty alternating blue and red cam discs on one axle under a long pin guide plate, forty worms and N20 gearmotors in two rows below, between two end panels. The raised pins spell "tunnybraille: a cam disc for every cell."](assets/images/tunnybraille_40cell.png)

The same cell, repeated. This 40-cell line is rendered from `dbdc_3cell.scad` with 40 cells: about 265 × 88 × 89 mm, with a 248 mm reading line, 40 motors and 240 pins. It is only longer than the prototype, not taller or deeper. It's a concept render: the frame is simply stretched, and a real line will need intermediate supports.

## What's here

| Page | What you'll find |
|---|---|
| [How it works](how-it-works.md) | The de Bruijn cam, the geometry, the drive and homing, and the trade-offs |
| [Build guide](build-guide.md) | Bill of materials, printing, assembly, wiring and first tests |
| [Position table](position-table.md) | Disc position for every one of the 64 braille patterns |
| [Design history](design-history.md) | Earlier iterations and why they changed |
| [Related projects and products](related-projects.md) | Open-source projects, research and commercial displays |
| [Why cost matters](why-cost-matters.md) | Prices, braille literacy and employment, and the case for open hardware |
| [OSHWA certification](oshwa-certification.md) | How the project maps to the certification requirements, and what's left |
| [Poster](poster.md) | Blueprint-style exploded-view poster, as a PDF and a PNG |
| [Animation](animation.md) | 3D animation of the prototype displaying "hi", as a video and an interactive page |

## Licences

| What | Licence |
|---|---|
| Hardware (CAD, STL, BOM) | [CERN-OHL-S-2.0](https://ohwr.org/cern_ohl_s_v2.txt) |
| Software | [MIT](https://opensource.org/license/mit) |
| Documentation | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

DBDC is **not yet certified** by the [Open Source Hardware Association](https://certification.oshwa.org/). Certification is planned for the first built and released version.
