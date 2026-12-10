# What to measure

Step E1.1. Every number the enclosure uses comes from here or from a datasheet. Fill the tables,
then the values go into the part files under `cc_enclosures/parts/`. A blank stays blank: the
build names what is missing and stops, it never guesses.

## Before you start

- **Instrument.** A caliper (write which one, e.g. "digital caliper 0.01"). For a radius or a
  bend, write how you got it.
- **Three readings.** Measure each value three times and write the middle one.
- **Date and instrument** go once at the top of each table. A value from a datasheet gets the
  document name, version and page instead.
- **Photos explain, they never give a number.** Take them freely to show where a value is; the
  value itself comes from the caliper.
- Units: millimetres, two decimals at most.

## Coordinates

Every part is seen from one side, written in its table. The origin is the **lower-left corner**
of its outline seen from that side. X goes right, Y goes up, Z comes towards you.

```
            N (top edge)
      +------------------------+
      |                        |
    W |                        | E
      |                        |
      +------------------------+
   (0,0)    S (bottom edge)
```

- **Boards** are seen from the **component side**: the side with the tallest parts.
- **The display** is seen from the **front**: the glass, as the user looks at it.
- **Panel parts** (buttons, sockets, slots) are seen from the front of the panel they go into.

### Hole centres

A centre cannot be touched, so measure two edges and work it out:

```
 edge of board |<---- a ---->( hole )
               |<-------- b --------->|
 centre = (a + b) / 2        d = b - a
```

- `a` is the distance from the board edge to the near side of the hole.
- `b` is the distance from the board edge to the far side.

Do it once from the left edge (gives `x`) and once from the bottom edge (gives `y`).

### Connector positions

For each connector reached from outside, write:

| Field | Meaning |
|---|---|
| edge | N, S, E or W, the edge it faces |
| offset | its centre along that edge, from the origin (X for N/S, Y for E/W) |
| z | height of its centre above the PCB face seen (negative if on the other side) |
| w, h | the opening of its metal shell (width along the edge, height) |
| protrusion | how far the shell passes the PCB edge (negative if it stays inside) |

## 1. STM32H7_CORE V1.3

Seen from the component side. The FPC connector side is recorded too.

| Value | Field | Reading | Note |
|---|---|---|---|
| PCB width (X) | `pcb.w` | | |
| PCB height (Y) | `pcb.h` | | |
| PCB thickness, bare board | `pcb.thickness` | | |
| Corner radius, if rounded | `pcb.corner_r` | | 0 if square |
| Each mounting hole: x, y, d | `mount_holes` | | one line per hole |
| Tallest part on the component side, from the PCB face | `max_height_top` | | name the part |
| Tallest part on the other side, from the PCB face | `max_height_bottom` | | pins and solder included |
| USB-C 1: edge, offset, z, w, h, protrusion | `ports` | | |
| USB-C 2: same | `ports` | | |
| TF slot on the board, if any: same | `ports` | | the extension plugs in here |
| Display FPC connector: x, y of its centre, side, width | `fpc` | | |
| Anything else that must stay reachable (button, header, LED) | | | |

## 2. 7" display

Seen from the front. Write the module's name or the marking on its back.

| Value | Field | Reading | Note |
|---|---|---|---|
| Module width (X) | `outline.w` | | the widest part: glass or metal frame |
| Module height (Y) | `outline.h` | | |
| Thickness, glass to back | `outline.thickness` | | without the cable |
| Active area: x, y of the lower-left corner, w, h | `active` | | the lit pixels, not the black border |
| How it can be held: holes, tabs or none | `mount` | | |
| If holes or tabs: x, y, d of each | `mount_holes` | | |
| Flat cable: edge it leaves from | `cable.exit_edge` | W | left, seen from the front (plan) |
| Flat cable: centre along that edge | `cable.exit_offset` | | |
| Flat cable width | `cable.width` | | |
| Flat cable free length, from the module edge to the end of the contacts | `cable.free_length` | | |
| Minimum bend radius | `cable.min_bend_radius` | | from the panel's datasheet; if none, say so |

## 3. Raspberry Pi Pico W

Take the outline, holes and thickness from the Raspberry Pi **Pico W datasheet** (mechanical
drawing); write the document version and page. Check one or two values with the caliper.

| Value | Field | Reading | Source |
|---|---|---|---|
| PCB width, height, thickness | `pcb` | 21 x 51 x 1 | datasheet Fig. 3 |
| Each mounting hole: x, y, d | `mount_holes` | (4.8, 2), (16.2, 2), (4.8, 49), (16.2, 49); d 2.1 | datasheet Fig. 3 |
| Tallest part, top side | `max_height_top` | about 3 (micro USB) | owner, 2026-12-04 |
| Tallest part, bottom side | `max_height_bottom` | about 8 (header pins) | owner, 2026-12-04 |
| Antenna area: x, y, w, h | `keep_out` | 0, 0, 21, about 15 | owner, 2026-12-04 (R7) |
| Headers soldered? Which way? | | | changes the heights |

## 4. Panel parts

Seen from the front of the panel. For each part, also note how it is held: a nut, two screws or
clips.

| Value | Field | Button | USB-C power | USB-C ext. end | TF ext. slot |
|---|---|---|---|---|---|
| Round hole diameter | `hole_d` | 7.1 (coupon) | | | |
| Rectangular cutout w x h | `cut_w`, `cut_h` | | 14.4 x 5.9 (coupon) | | |
| Thinnest panel it still clamps | `panel_min` | | | | |
| Thickest panel it allows | `panel_max` | | | | |
| Room needed behind the panel, cable bend included | `depth_behind` | 15 (given) | | | |
| Body behind the panel, w x h | `body_w`, `body_h` | | | | |
| Front flange, nut or ears, w x h | `flange_w`, `flange_h` | | | | |
| Screw pitch, centre to centre | `screw_pitch` | | | 29.5 (seller) | |
| Screw size or ear hole | `screw_d` | | | ear hole 2.8-3 (seller) | |

The values marked "given" or "seller" are already in the part files; a caliper reading confirms
or replaces them.

### TF (microSD) extension

A fake microSD on one end, a flat cable, and a block with the card slot on the other end. The
block has no ears or screws: a printed cradle holds it behind the left wall, with a slot and a
finger recess in the wall. Measure with the block's slot facing you:

| Value | Reading |
|---|---|
| Block: width x length x thickness | |
| Side the card goes in (the one with the curved recess?) | |
| Card opening: width x height | |
| Bottom of the block to the bottom of the opening | |
| Card inserted: fully, with a click, or how far it stays out | |
| Cable: side it leaves the block, width, length | |
| Fake microSD: thickness where the cable is attached | |

## 5. Speaker, 40 mm

| Value | Field | Reading |
|---|---|---|
| Outer diameter | `outer_d` | |
| Depth, cone face to back of the magnet | `depth` | |
| Magnet diameter | `magnet_d` | |
| How it is held: flange holes, glue or clamp | `mount` | |
| If flange holes: x, y, d of each, from the centre | `flange_holes` | |

## 6. Send back

Fill in the tables, or send the values in a message with the date and the instrument. Photos
that show where each value was taken are welcome.
