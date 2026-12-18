---
title: Animation
nav_order: 10
description: "3D animation of the TunnyBraille prototype turning its cam discs to show the word hi, as a video and an interactive page."
---

# Animation: displaying "hi"

The 3-cell prototype goes from blank to **hi**. Cell 1 turns 31 positions to **h** (position 32) while cell 2 turns 19 positions to **i** (position 20), in parallel. Cell 3 stays blank at position 1.

[Try it: type your own letters](demo/hi.html){: .btn .btn-primary .mr-2 } [Download the video (MP4)](assets/video/tunnybraille_hi.mp4){: .btn }

<video controls muted playsinline preload="metadata" poster="assets/video/tunnybraille_hi_poster.jpg" style="width:100%;height:auto" aria-label="Animation of the TunnyBraille prototype: two cam discs turn while their worms spin, the braille pins rise and fall over the cam rims, and the camera moves in to the reading surface showing h and i">
  <source src="assets/video/tunnybraille_hi.mp4" type="video/mp4">
</video>

In the interactive version you type up to three characters and the model responds as you type. Each disc turns the short way round to its new position at the prototype's real speed, and a new letter typed mid-move simply changes where it's heading. It accepts uncontracted letters a–z, space, the single-cell punctuation marks , ; : . ! ? ' - and pasted braille characters (any of the 64 patterns). Capitals are shown without the capital sign, and digits are shown blank because they need a number sign in a second cell. You can also slow it to ¼ speed, rotate the model, switch to a close-up of the reading surface and hide the frame; a panel shows each cell's raised dots, disc position and how long until it's ready.

## What it shows

- **Real timing.** It assumes an N20 at 600 rpm. One worm turn moves the disc one position, so each position takes 0.1 s, and "hi" is complete after about 3.1 s.
- **Real geometry.** Every part is exported from the CAD by [`hardware/cad/tunny_anim_parts.scad`](https://github.com/saadcaffeine/dbdc/blob/main/hardware/cad/tunny_anim_parts.scad). Each worm turns 64 times for one disc turn, as in the model.
- **Pins riding the cams.** Each pin's height follows the de Bruijn rim beneath it, so dots rise and fall as the rims pass and then settle on the target pattern. The shape of the ramps between positions is an approximation, using the CAD's 0.4 dwell.
- **No power to hold.** Once the discs stop, the worms hold them; a finger can't push the dots down.
