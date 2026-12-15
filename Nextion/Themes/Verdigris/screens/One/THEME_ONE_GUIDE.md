# Verdigris & Ivory theme: One page (pageOne)

**Save As a new name first.**

For Ed's `RE314.HMI` (ELFOS v314). It already hides each ± pair with its slider, so no code is needed for that.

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
| **bPlus_0 bMinus_0 bPlus_1 bMinus_1** | crop image | ONE_NORMAL | ONE_PRESSED | pco = 10433, pco2 = 10433 |
| **t2** (Synchro %) | crop image | ONE_NORMAL | n/a | pco = 10433 |
| **n51 n52 n53 n54** | crop image | ONE_NORMAL | n/a | pco = 10433 |
| **t3 t0 t1 t200 t4** (Spindle / Z / X / M3 / M4) | crop image | ONE_NORMAL | n/a | **txt = empty** |
| **t20** (top bar) | crop image | ONE_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | ONE_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **r0 r1 r2 r3 r4** | *leave as they are* | | | white (65535) on the white enamel plates |

## 3. Code changes on pageOne

Same idea as Main: background colours used as signals become text colours.

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release Event (reset after E-stop / limit) | `bt0.bco=11825`, `bt2.bco=11825`, `bt3.bco=11825` | `bt0.pco=10433`, `bt2.pco=10433`, `bt3.pco=10433` |
| | `bt1.bco=11825` | `bt1.pco=65468` |
| **bt8**, Touch Release (the only active line; Ed commented the rest out in RE314) | `n51.bco=65501` | `n51.pco=10433` |
| **Page Preinitialize**, **r0** (Touch Release) | `t2.bco=64918` (2 lines) | `t2.pco=43008` |
| | `t2.bco=65395` (2 lines) | `t2.pco=10433` |

**Delete the 5 `bt8.bco=11825` lines** (one in the Touch Release event of each radio, r0 to r4). bt8 is a picture
button now, so it has no bco and the compiler rejects them; its label is in the picture anyway. `r3.bco=…` stays:
radios keep their colours.

**The "%" labels:** every `xstr` on pageOne paints a beige box (11 lines: Page Pre/Postinitialize, sliders h0/h1, radios
r0–r4). In each, replace `63253,1,1,1` with `ONE_NORMAL,1,1,0`, using your picture ID. If you made the Osw24 font,
also change the font, the 5th number (`6`), to the Osw24 ID, as on Main.

## 4. Teensy firmware

During an E-stop or limit warning the Teensy greys the big buttons by changing their background colour (`bco`).
A picture-backed button can't show a background colour, so with Ed's v314 firmware everything works except that
grey-out. The fix (tint the arrow glyph instead: `btN.pco=55715`) is a small firmware change, to be offered to Ed as
its own pull request.

## 5. Check in Debug

- [ ] One is lit, and the top-bar icons show.
- [ ] **Spindle** selected: the left slider, its ± and its dials show, and the right side is empty patina.
      **Z/X/M3/M4** selected: the other way round.
- [ ] The radio circles sit cleanly on the white enamel.
- [ ] Each Enable plate turns from oxblood "Disabled" to green "Enabled".
- [ ] The % label shows on the ivory slot with no beige box.
- [ ] Synchro on: lit plate; a negative synchro value shows the % in dark red.
