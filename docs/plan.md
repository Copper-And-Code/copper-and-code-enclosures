# Plan: Copper and Code Enclosures, parametric cases for the boards

Repo: `Copper-And-Code/copper-and-code-enclosures`. Written 2026-12-02, updated 2026-12-03 with
the owner's decisions, for a Claude Code session with `build123d-mcp` connected.

Kept as it was written, as the record of what was planned. Some choices changed while building
(no buttons, no USB-C extensions: the core board's USB-C go through the wall; PETG, not PLA);
the part files and the layouts are the current state.

## 0. Rules

- Italian with the owner; code, comments and documents in English.
- No commit, push, tag or release without an explicit request. Work on a branch `enclosures`.
- **No dimension is invented.** Every number in a part file is measured by the owner (date and
  instrument noted) or taken from a datasheet (reference noted). An unknown value stays `None`,
  and the generator refuses to build, naming the missing field.
- Photos are for understanding a part, never a source of dimensions.
- No vendor drawing, STEP or STL is committed.
- **verify** marks an assumption of this plan that nobody has checked yet. Check it before
  building on it, and report the result even when it holds.

## 1. What it is

A small Python library on build123d, plus one data file per component. From them it builds
the printable parts of a case, a fit-test jig, and the checks that say whether the case is
worth printing. The agent fills in data, runs the build, looks at the renders and reports;
the geometry rules live in code, so the second board costs a data file and not a new design.

Decided with the owner on 2026-12-02 and 2026-12-03:

| | |
|---|---|
| Tool | `build123d-mcp` plus an own library. No new MCP server, no stand-alone program |
| Home | this repository |
| First boards | STM32H7_CORE **V1.3, then V1.0** (owner, 2026-12-03), each with the 7" RGB panel. Treated as mechanically different |
| Display | A separate body. Its flat cable leaves from the centre of the left side, **seen from the front**: from behind, where the tray is, it is on the right |
| Fixed to the shell | 40 mm speaker, 3 panel-mount buttons, panel-mount USB-C socket for power, Raspberry Pi Pico W (original; its USB is not reachable from outside), two 5 cm USB-C extensions with panel-mount end for the board's USB-C on the right side, a TF (microSD) extension with panel-mount slot |
| Speaker | On the front, under the display |
| Side panels | Seen from the front (owner, 2026-12-03). **Right side:** upper half, the 3 panel-mount buttons; lower half, the two USB-C extension ends, one above the other, ears vertical. Side walls: probably on the front shell, to settle when the shells are drawn. **Left side:** upper half, a rectangular cutout for the TF extension's panel slot; lower half, the USB-C power socket (moved from the back: it would face the wall when hung) |
| Shapes | Inclined desk console; flat tablet for the wall |
| Fasteners | M3 heat-set inserts |
| Printer | Bambu Lab X2D, 256 x 256 x 260 mm, with AMS |
| Colours | One for now. A second one later, for the Copper and Code logo only |
| Licences | Code MIT; models and part data CC BY 4.0 |
| Visibility | Public tool, if it turns out well |

Not goals of 1.0: a GUI, a generator for any board of any maker, snap fits, a battery,
colours beyond the logo.

## 2. Architecture

The layout below is the proposal; E0.0 adapts it to what the repo already has.

```
cc_enclosures/
  parts/      data only: one file per physical component
  layouts/    where each part sits in a given shell
  shells/     geometry: front, desk back, wall back
  features/   cutouts, insert bosses, grilles, logo inlay
  jigs/       fit-test plate, print coupons
  checks.py   the automatic checks of R9
  __main__.py python -m cc_enclosures build <layout> --out build/
tests/
docs/
```

A part file, with the provenance the rules ask for:

```python
# parts/stm32h7_core_v1_0.py
# SPDX-License-Identifier: MIT
PART = Board(
    name="STM32H7_CORE V1.0",
    source="measured by owner, caliper, <date>",
    pcb=Outline(w=None, h=None, thickness=None),
    mount_holes=[],              # Hole(x, y, d), origin at the PCB's lower-left corner
    max_height_top=None,         # tallest component, each side
    max_height_bottom=None,
    ports=[],                    # Port(kind, edge, offset, w, h), e.g. kind="usb_a"
    fpc=FpcConnector(x=None, y=None, side=None),
)
```

The display is a part too, with a `FlatCable(exit_edge, exit_offset, width, free_length,
min_bend_radius)`. Panel-mount parts (buttons, USB-C socket) carry the hole diameter, the
panel thickness they accept and the depth they need behind the panel.

Every part file states the side its coordinates are seen from. The display is described from
the front, the boards from their component side; the layout does the mirroring, once.

## 3. Design rules

- **R1. Data and geometry are separate.** Nothing in `shells/` or `features/` contains a
  number that belongs to a board.
- **R2. One front, two backs.** The front is the same in the desk and the wall version: the
  bezel, the strip under the display with the speaker grille, and the
  tray that holds the boards. The backs meet it through one set of interface constants: screw
  positions and the mating lip. The USB-C power socket is on the left side, lower half, so the
  same place serves the desk and the wall (owner, 2026-12-03).
- **R3. It runs without the agent.** `python -m cc_enclosures build` on a clean machine with
  pinned dependencies gives the same parts. The MCP server is for looking and measuring.
  **verify** that its sandbox can import a local package (the PyPI page describes a restricted
  namespace and an `--allow-all-imports` switch). If it cannot, the agent runs the command
  line and loads the STEP into the MCP session to render and measure.
- **R4. Print rules in one place.** A `PrintProfile` holds wall thickness, clearances, the
  insert hole and boss, the steepest overhang, the largest part. Its first values are starting
  points; the coupon of phase E0 sets the real ones.
- **R5. The flat cable is a constraint, and it is checked.** The build computes the cable's
  path between display and board and fails if the bend is tighter than the minimum or the
  cable is too short.
- **R6. The logo is its own body.** An inlay 0.6 mm deep, flush with the face, exported as a
  separate body. In one colour it prints as part of the face; with the AMS it takes a second
  filament with no change to the model. Artwork from the brand's own SVG: **verify** where it
  is (the `copper-and-code` repo).
- **R7. Nothing metallic near the Pico W's antenna.** No brass insert, screw, speaker magnet
  or panel-mount part inside the keep-out at the antenna end; that end is held by printed pegs
  or clips. **verify** the keep-out, the outline (51 x 21 mm) and the hole pattern (4 holes of
  2.1 mm, 11.4 x 47.0 mm between centres) on the Pico W datasheet before use.
- **R8. Parts that print without supports on visible faces.** The front prints face down.
- **R9. Checks are automatic and run at every build.**
  - No interference between any part and any shell, or between two parts.
  - Every port has an opening, with the clearance of the profile.
  - Every insert boss has the wall the profile asks for, and a screw path that is free.
  - Every panel-mount part has its depth free behind the panel.
  - Each printed part fits the printer with a margin. **verify** whether printing the logo
    with the second nozzle narrows the usable bed of the X2D.
  - R5 and R7 hold.
- **R10. Licences and names.**
  - Code: MIT, with `# SPDX-License-Identifier: MIT` on every file, as in
    `copper-and-code-mcu-boards`.
  - Models and part data: CC BY 4.0, stated in the README and in a `LICENSE-models` file.
  - **verify** whether anything in the repo came from someone else (a downloaded model, a
    vendor file); anything that did is listed for the owner before the repo goes public.
  - The Copper and Code name, logo and wordmark are not under MIT or CC BY 4.0: they stay the
    author's (owner, 2026-12-10).
  - build123d and build123d-mcp are Apache-2.0 tools that are used, not redistributed. They
    get a line in `docs/CREDITS.md`.
  - Other makers' names (the board, Raspberry Pi, Bambu Lab) are used to describe what a case
    is for, never in the tool's name, and no third-party logo goes on a model.

## 4. Phases

### Phase E0: foundations

| # | Step | Notes |
|---|---|---|
| E0.0 | Survey of the repo | What the repository holds before the library, and the folder layout proposed for it. A report to the owner. Nothing is changed in this step. |
| E0.1 | Skeleton | `uv`, Python 3.12, pinned build123d, `.mcp.json` with the server's documented command, unless the repo has them. **verify** `install_skill` (target `claude`, skill `modeling`) and read what it writes before keeping it. |
| E0.2 | Data model | The dataclasses of section 2, with validation: a `None` stops the build with the field's name. |
| E0.3 | `PrintProfile` and the checks | R4 and R9, each with a test on a toy box. |
| E0.4 | Export | STL and STEP per part. 3MF with the logo as a second body: **verify**, since the server's export lists STEP, STL, DXF and SVG only; build123d's own `Mesher` is the candidate. |
| E0.5 | Print coupon | One small plate: the insert hole at three diameters around the nominal one, a clearance ladder, the holes for one button and for the USB-C socket. |

**Gate E0.** The owner has read the survey and agreed the layout. Tests green. The coupon is
printed, the owner fits an insert, a button and the socket, and picks the values that go into
the profile. Two builds from the same data give parts of the same volume and bounding box.

### Phase E1: the parts of the V1.3 set

| # | Step | Notes |
|---|---|---|
| E1.1 | `docs/measuring.md` | What to measure on each component, from which corner and seen from which side, with a sketch. The owner fills it in. |
| E1.2 | Part files | Display, STM32H7_CORE V1.3, Pico W, speaker, button, USB-C socket. |
| E1.3 | Fit-test jig | A 1 mm plate with the board's holes and port outlines, and corner pieces for the display. Minutes of printing instead of hours. |

**Gate E1.** The jig is printed, the board sits on it and every hole lines up. Each
deviation goes back into the part file, and the jig is printed again until none is left.

### Phase E2: desk console, V1.3

| Part | What | Notes |
|---|---|---|
| Front | Bezel around the active area, seat for the display, strip under it with the speaker grille | **verify** whether the panel has holes or tabs. If not, it is held by the bezel lip and printed clamps. |
| Tray | Carries the core board on insert bosses, behind the display | Position set by R5, with the cable on the right seen from behind. |
| Desk back | The wedge: tilt, feet, room for the Pico W | Tilt is a parameter (E-D4). |
| Ports | The core board's connectors reachable from outside | Which ones, and on which edge, comes from the part file. |
| Logo | R6 | |

**Gate E2.** Renders of three tilt angles are shown to the owner before anything is printed.
Checks of R9 green. Printed, assembled, photographed; what did not fit is logged with its
cause.

### Phase E3: wall back

Flat back on the same front: two keyhole slots at a parameter distance, depth as small as R5, the speaker, the
buttons and the side ports allow. A port that would face the wall is reported, not hidden.

**Gate E3.** As E2, plus the case hung on two screws with the cable connected.

### Phase E4: V1.0

A new part file and a new layout. Nothing else.

**Gate E4.** This is the test of the approach. Each change that had to be made in `shells/`
or `features/` is listed with its reason; the owner decides whether the design held.

### Phase E5: publication (the owner's call)

README with photos of the printed cases and an honest account of how they were made (data
measured by a person, geometry generated by code, an AI agent in the loop, each print
checked by hand). `docs/add-your-board.md`. A CI job that builds every layout and attaches
the files to a release. The licence check of R10 closed. Then visibility.

## 5. How the agent works

For every change of geometry: build, run the checks, render front, back, side and a section,
measure what the change was about, show the renders to the owner. A part is called ready to
print only with the checks green. A failed print is logged with its photo and its cause.

## 6. Decisions for the owner

Closed on 2026-12-03: the home (this repository), the side of the flat cable (left,
seen from the front), speaker (front, under the display), buttons and side ports (right and
left side, see section 1), the models' licence
(CC BY 4.0).

| # | Question | Proposal |
|---|---|---|
| E-D2 | Names | Package `cc_enclosures`; repository `copper-and-code-enclosures` (owner, 2026-12-10). |
| E-D4 | Tilt of the desk console | A parameter; chosen from the three renders of gate E2. |
| E-D7 | Material | PLA for jig, coupon and first cases; PETG for a wall unit that sees sun. |
| E-D8 | Model sites (MakerWorld, Printables) | After E5, with a link back to the repo. |
| E-D9 | What is said in public | How it was made, as in E5. Nothing like "the first" before a search of the prior art. |

## 7. Deliverables

- The survey of E0.0.
- The library, its tests and the command line.
- Part files for the V1.0 and V1.3 sets, each with its provenance.
- `docs/measuring.md`, `docs/add-your-board.md`, `docs/CREDITS.md`.
- STL, STEP and (if E0.4 holds) 3MF of the desk and wall cases, the jig and the coupon.
- A log of each gate with photos, and a report to the owner: what was verified, each
  **verify** item with its answer, what was not done and why.
