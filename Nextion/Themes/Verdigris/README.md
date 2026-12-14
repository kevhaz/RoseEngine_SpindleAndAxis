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
| Main | pageMain | `screens/Main` | THEME_MAIN_GUIDE.md | Also deletes Ed's unused debug box n0 |
| One | pageOne | `screens/One` | THEME_ONE_GUIDE.md | Rosette + Holtzapffel D-profile rosette |
| Index | pageIndex | `screens/Index` | THEME_INDEX_GUIDE.md | Includes progress-bar pictures |
| Number pad | pageNumberPad | `screens/NumberPad` | THEME_NUMPAD_GUIDE.md | New layout, adds a Delete key (`bDel`) |
| Move | pageMove | `screens/Move` | THEME_MOVE_GUIDE.md | Cross-slide and brass-rule artwork |
| Sync | pageSync | `screens/Sync` | THEME_SYNC_GUIDE.md | Second-level menu bar (Sync / Recip / Rose / Greek Key / Program) |
| MultiSync | pageMulti | `screens/MultiSync` | THEME_MULTI_GUIDE.md | Ledger rows; % label windows, so no `xstr` edits |
| More, Recip, Rose, Greek Key, Program, set-up pages | | | | Not started |

**Made for Ed's RE314.HMI (ELFOS v314).** The pictures match its layout, including his ± buttons
(`bPlus_N` / `bMinus_N`, 80 × 27) and the 80 px slider columns. Two things to raise with Ed:

- **E-stop grey-out on themed pages:** the firmware greys the big buttons with `bco`, which a picture-backed button
  can't show. Tinting the glyph (`pco`) instead is a small firmware change, best offered as its own pull request.
- **% labels:** the `xstr` lines still use the 95 px column positions (x = 23 and 728), so in the 80 px column the
  labels sit 13 px right of centre. Changing them to x = 10 and 730 centres them, with or without the theme.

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
- **One script per page:** each other page has its own `gen_<page>.py`. `page_kit.py` holds the pieces the newer
  pages share (top bar, navigation plates, big buttons, slider columns, enamel plates, rosettes).
- **Component rectangles:** these sit at the top of each script, copied from the HMI.

```
cd tools
pip install -r requirements.txt      # also needs the Cairo library (macOS: brew install cairo)
./build_all.sh                       # writes every picture into ../screens and ../common
```

Pictures are dithered to exact RGB565 colours, so they show without banding on the Nextion. The radio-button squares
are kept pure white, and the Home porthole pure black.

The patina's mottling uses a fixed random seed, so every picture of a page has identical grain and crops match the
page background exactly.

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
