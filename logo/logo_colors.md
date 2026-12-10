# Logo colours

The four colours of the three-colour logo inlay, taken from `logo.png` (2026-12-08). The front's
3MF (`wall_v13_logo`, `desk_v13_logo`) holds one object per colour: assign each to its AMS slot
in the slicer. The wordmark "COPPER & CODE" (2026-12-09) is in the same objects: COPPER in
`logo_copper`, & in `logo_light`, CODE in `logo_blue`.

| Part | Colour | RGB | Hex | What to look for |
|---|---|---|---|---|
| Front (and the logo's dark) | black, near graphite | 28, 28, 30 | `#1C1C1E` | black, or metallic black (owner's choice) |
| `logo_copper` | copper | 200, 118, 58 | `#C8763A` | copper, bronze, burnt orange |
| `logo_light` (the traces) | light copper | 237, 174, 120 | `#EDAE78` | peach, apricot, warm beige, light gold |
| `logo_blue` | blue | 63, 169, 245 | `#3FA9F5` | sky blue, light blue, light cyan |

- Material: PETG for the front and the logo alike (owner, 2026-12-08), so the inlay bonds to the
  front. The print profile's values come from a PETG coupon.
- Copper and light copper must differ clearly, or the traces disappear: a light peach is better
  than a second bronze.
- Fewer filaments, same 3MF, no rebuild:

  | Filaments | Assign | Result |
  |---|---|---|
  | 4 (black + 3) | each its own | full colour logo |
  | 3 (black + 2) | copper and light to copper, blue to blue | copper and blue, traces lost |
  | 3 (black + 2) | light to black, the rest to their colours | traces in black |
  | 2 (black + 1) | copper and blue to copper, light to black | the one-colour logo |
  | 1 (black) | print `wall_v13` (no logo) | plain face |

- The front prints face down: the logo is in the first layers, and the face copies the plate.
  Use the textured PEI plate with no release agent: PETG comes off it once the plate is cool.
  Wash the plate with warm water and dish soap, rinse well (distilled water last), dry it at
  once with clean paper, and hold it by its edges only. Grease, fingerprints and dried drops
  on the plate show as white hazy patches on a black face (owner's print, 2026-12-08).
