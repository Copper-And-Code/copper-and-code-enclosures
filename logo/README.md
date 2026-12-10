# Copper and Code logo

| File | |
|---|---|
| `logo.png` | the brand's logo, 800 x 800, as provided by the owner (2026-12-03) |
| `logo-mono.svg` | one-colour version for the inlay of R6, traced from `logo.png` (2026-12-03) |
| `logo-all.svg`, `logo-light.svg`, `logo-blue.svg` | three-colour inlay (2026-12-08): the whole outline, the light copper traces, the blue half; made by `trace_colours.py` |
| `logo_colors.md` | the four colours to buy, and how to print with fewer filaments |
| `trace_colours.py` | the tracing script (run by hand, `potracer` not a project dependency) |
| `wordmark-copper.svg`, `wordmark-light.svg`, `wordmark-blue.svg` | "COPPER & CODE" between the grille and the logo (2026-12-09), one SVG per colour, in register; Barlow ExtraBold outlines (SIL Open Font License 1.1) |
| `make_wordmark.py` | writes the wordmark SVGs from the font file (run by hand, `fonttools` not a project dependency; the font is not committed) |

`logo-mono.svg` keeps copper, blue, pins and pixels as one filled shape; the light traces and the
dark bars are cut-outs, where the face's colour shows. Traced by classifying each pixel to the
nearest of the four logo colours and running potrace (the `potracer` port, not a project
dependency). Width at least 30 mm on a case: the narrowest cut-outs are then about 0.9 mm, two
lines of a 0.4 mm nozzle.

Three-colour inlay (owner, 2026-12-08): copper, light copper and blue, each its own body in the
front's 3MF (a filament each with the AMS); the dark of the logo is the front itself, printed
black. The library splits the whole outline exactly (blue = all & blue, light = all & light -
blue, copper = the rest), so the colours neither overlap nor leave gaps. At 40 mm wide the
light traces are about 1.1 mm.

The logo, the wordmark and the name Copper and Code are the brand's marks: they are not under
the MIT license of the code nor under CC BY 4.0 with the models, and remain the author's (see
`LICENSE-models`). The scripts in this folder are MIT.
