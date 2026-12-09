# Verdigris & Ivory theme for the ELFOS Nextion screens

A steampunk re-skin of the ELFOS Nextion interface. It's designed for the 7" Intelligent display (800 × 480).
- Verdigris (patina-green) background
- brass plates and an ivory slot behind each slider
- white enamel plates under the radio buttons
- oxblood/green Enable plates
- top-bar icons drawn to match

The theme only adds **pictures and attribute changes**. It doesn't change behaviour. Where Ed's code signals by
changing a background colour (`bco`), the guides change it to a text colour (`pco`), because a picture-backed
component ignores `bco`.

## Status

| Screen | Nextion page | Pictures | Guide | Notes |
|---|---|---|---|---|
| Home | pageSplash | `screens/Home` | THEME_HOME_GUIDE.md | Includes the Geo button artwork |
| Main | pageMain | `screens/Main` | THEME_MAIN_GUIDE.md | |
| One | pageOne | `screens/One` | THEME_ONE_GUIDE.md | Rosette + Holtzapffel D-profile rosette |
| Index | pageIndex | `screens/Index` | THEME_INDEX_GUIDE.md | Includes progress-bar pictures |
| Number pad | pageNumberPad | `screens/NumberPad` | THEME_NUMPAD_GUIDE.md | New layout, adds a Delete key (`bDel`) |
| Move, MultiSync, More, set-up pages | | | | Not started |

**Important: the pictures and guides were made against RE313c.HMI.** In RE314, Ed made these changes:
- He added the ± buttons as `bPlus_N` / `bMinus_N` (80 × 27), where our version used `bIncN` / `bDecN` (95 × 37).
- He narrowed the slider columns from 95 to 80 px.
- He made the speed boxes 33 px tall instead of 40.

On Main, One and Index everything else is where it was. So those three screens need their slider/± geometry
updating to RE314 (or RE314 updating to ours) before this theme can go in a pull request. Home and the number pad are
unaffected.

## Folder layout

```
fonts/     Fonts the generators use, plus the TTFs to turn into Nextion fonts (Tools > Font Generator)
tools/     Python generators (gen_*.py), preview scripts and build_all.sh
common/    slider_thumb.png: the slider lever, shared by every page
screens/   One folder per page: the pictures to import, a preview, and the step-by-step guide
```

Each guide lists, for its page:
- the pictures to import;
- which components become crop-image (and their text/colour changes);
- the code lines to change;
- a checklist for the Debug window.

## Regenerating the pictures

Every picture is made by code, so a change to the layout or the palette is a one-line edit.
- **Shared code:** `tools/gen_main.py` holds the palette, the drawing helpers (plates, rivets, gears, icons) and the
  RGB565 dithering. It also draws Main.
- **One script per page:** each other page has its own `gen_<page>.py`.
- **Component rectangles:** these sit at the top of each script, copied from the HMI.

```
cd tools
pip install -r requirements.txt      # also needs the Cairo library (macOS: brew install cairo)
./build_all.sh                       # writes every picture into ../screens and ../common
```

Pictures are dithered to exact RGB565 colours, so they show without banding on the Nextion. The radio-button squares
are kept pure white, and the Home porthole pure black.

The patina's mottling now uses a fixed random seed, so every picture of a page has identical grain and crops
match the page background exactly. The committed Main, Home and One pictures predate that change, so a rebuild gives
them very slightly different grain. If you rebuild them, re-import all three pictures of a page together (Picture
panel > Replace keeps their IDs).

## Fonts

| Font | Used for | Licence |
|---|---|---|
| Playfair Display SC Bold | Labels and buttons (engraved small capitals) | SIL OFL 1.1 |
| Oswald (Medium / variable) | Axis letters, digits, number pad | SIL OFL 1.1 |
| DejaVu Sans Bold | Preview images only | Bitstream Vera / DejaVu licence |

For lettering that changes at run time, generate Nextion fonts from the TTFs:
- **Osw24** (Oswald Medium 24) for the % labels;
- **Play24** (Playfair Display SC Bold 24) for t3 on the Index page;
- **Osw48** for the number-pad read-out.
