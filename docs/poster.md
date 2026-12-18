---
title: Poster
nav_order: 9
description: "Blueprint-style poster of the TunnyBraille 3-cell prototype in exploded view, as a PNG and a PDF."
---

# Exploded-view poster

A blueprint-style poster of the 3-cell prototype, pulled apart to show every part, with a parts list and a short explanation of how one cell works.

[Download PDF](assets/poster/tunnybraille_poster.pdf){: .btn .btn-primary .mr-2 } [Full-size PNG (2800 × 4240)](assets/poster/tunnybraille_poster.png){: .btn }

![TunnyBraille blueprint poster: an exploded line drawing of the 3-cell prototype with 14 numbered parts, a parts list, three detail panels on the cam rim, worm drive and sensing, and a strip of key numbers](assets/poster/tunnybraille_poster_web.png)

## How the drawing was made

The drawing is rendered from the CAD, not drawn by hand. [`hardware/cad/tunny_explode.scad`](https://github.com/saadcaffeine/dbdc/blob/main/hardware/cad/tunny_explode.scad) includes `dbdc_3cell.scad` and places every part, pulled apart from the others. Open it in OpenSCAD to see the same view; change `E` to set how far apart the parts sit. Each part was exported on its own and turned into line work.

The PDF is 1400 × 2120 px (about 37 × 56 cm at 96 dpi) and keeps its text as vector type.
