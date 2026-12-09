# Verdigris & Ivory theme: One page (pageOne)

**Save As a new name first.**

## 0. Fix first: ± buttons must hide with their slider (needed with or without the theme)

My earlier ± guide missed this page. pageOne shows **either** the spindle slider (h1) **or** the axis slider (h0),
depending on the radio selected, so the ± buttons have to switch with them. Wherever pageOne has `vis h1,…` or
`vis h0,…`, add the matching button lines **straight after**, using the same 0 or 1:

| After | Add |
|---|---|
| `vis h1,1` | `vis bInc1,1` and `vis bDec1,1` |
| `vis h1,0` | `vis bInc1,0` and `vis bDec1,0` |
| `vis h0,1` | `vis bInc0,1` and `vis bDec0,1` |
| `vis h0,0` | `vis bInc0,0` and `vis bDec0,0` |

There are **10** `vis h1` / `vis h0` lines in each of two places:
- **Page pageOne, Preinitialize Event:** one block for the spindle and four for the axes. That's 5 × `vis h1` and 5 × `vis h0`.
- **Radio r0, r1, r2, r3, r4, Touch Release Event:** one `vis h1` and one `vis h0` in each.

**Ctrl+F** `vis h0` and `vis h1`: you should find 10 of each, and each needs its two lines after it.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `one_base.png` → ONE_BASE | ___ |
| `one_normal.png` → ONE_NORMAL | ___ |
| `one_pressed.png` → ONE_PRESSED | ___ |

The slider lever is the **THUMB** picture you imported for Main.

## 2. Attributes on pageOne

**The page:** sta = **image**, pic = **ONE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b100 b101 b102 b103 b203 b2** (top bar) | crop image | ONE_NORMAL | ONE_PRESSED | **txt = empty** |
| **bt0 bt2 bt3** (direction, Return) | crop image | ONE_NORMAL | ONE_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (Stop) | crop image | ONE_NORMAL | ONE_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt300 bt301 bt302 bt303 bt304** (Enable) | crop image | ONE_NORMAL | ONE_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (Synchro) | crop image | ONE_NORMAL | ONE_PRESSED | **txt = empty** |
| **bInc0 bDec0 bInc1 bDec1** | crop image | ONE_NORMAL | ONE_PRESSED | pco = 10433, pco2 = 10433 |
| **t2** (Synchro %) | crop image | ONE_NORMAL | n/a | pco = 10433 |
| **n51 n52 n53 n54** | crop image | ONE_NORMAL | n/a | pco = 10433 |
| **t3 t0 t1 t200 t4** (Spindle / Z / X / M3 / M4) | crop image | ONE_NORMAL | n/a | **txt = empty** |
| **t20** (top bar) | crop image | ONE_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | ONE_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 95, hig 22 |
| **r0 r1 r2 r3 r4** | *leave as they are* | | | white (65535) on the white enamel plates |

## 3. Code changes on pageOne

Same idea as Main: background colours used as signals become text colours.

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release Event (reset after E-stop / limit) | `bt0.bco=11825`, `bt2.bco=11825`, `bt3.bco=11825` | `bt0.pco=10433`, `bt2.pco=10433`, `bt3.pco=10433` |
| | `bt1.bco=11825` | `bt1.pco=65468` |
| **Page Preinitialize**, **bt8**, **h1** (Touch Release) | `n51.bco=63488` (3 lines) | `n51.pco=63488` |
| | `n51.bco=65501` (7 lines) | `n51.pco=10433` |
| **Page Preinitialize**, **r0** (Touch Release) | `t2.bco=64918` (2 lines) | `t2.pco=43008` |
| | `t2.bco=65395` (2 lines) | `t2.pco=10433` |

`bt8.bco=11825` and `r3.bco=…` can stay. A picture button ignores bco, and the radios keep their colour.

**The "%" labels:** every `xstr` on pageOne paints a beige box (11 lines: Page Pre/Postinitialize, sliders h0/h1, radios
r0–r4). In each, replace `63253,1,1,1` with `ONE_NORMAL,1,1,0`, using your picture ID. If you made the Osw24 font,
also change the font, the 5th number (`6`), to the Osw24 ID, as on Main.

## 4. Teensy firmware

E-stop and limit warnings on this page now tint the arrow glyphs rust-red, as on Main. The updated port has a switch
for this (`THEME_PICTURE_PAGES` in `5RoseDefines.h`); it's on. Upload the port from this package.

## 5. Check in Debug

- [ ] One is lit, and the top-bar icons show.
- [ ] **Spindle** selected: the left slider, its ± and its dials show, and the right side is empty patina.
      **Z/X/M3/M4** selected: the other way round.
- [ ] The radio circles sit cleanly on the white enamel.
- [ ] Each Enable plate turns from oxblood "Disabled" to green "Enabled".
- [ ] The % label shows on the ivory slot with no beige box.
- [ ] Synchro on: lit plate; a negative synchro value shows the % in dark red.
