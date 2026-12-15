# Verdigris & Ivory theme: Greek Key (pageGrk)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `greek_base.png` → GREEK_BASE | ___ |
| `greek_normal.png` → GREEK_NORMAL | ___ |
| `greek_pressed.png` → GREEK_PRESSED | ___ |

THUMB, PROG_EMPTY, PROG_FULL are already in the project from the other pages. Reuse their IDs.

## 2. Attributes on pageGrk

**The page:** sta = **image**, pic = **GREEK_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b104 b105 b202 b201 b200 b110 b2** (navigation plates) | crop image | GREEK_NORMAL | GREEK_PRESSED | **txt = empty** |
| **bt3 bt0 bt2** (big buttons) | crop image | GREEK_NORMAL | GREEK_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (big buttons) | crop image | GREEK_NORMAL | GREEK_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (enable) | crop image | GREEK_NORMAL | GREEK_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (toggles) | crop image | GREEK_NORMAL | GREEK_PRESSED | **txt = empty** |
| **bPlus_1 bMinus_1 bPlus_0 bMinus_0** (buttons) | crop image | GREEK_NORMAL | GREEK_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **n53 n51 n54 n52 t7 n1 t40 n0 t2** (values) | crop image | GREEK_NORMAL | n/a | pco = 10433 |
| **t200** (read-outs) | crop image | GREEK_NORMAL | n/a | pco = 10433 |
| **t24 t0 t1 t3 t8 t15 t21 t22 t5 t4 t6 t90 t16 t10 t12 t18** (labels) | crop image | GREEK_NORMAL | n/a | **txt = empty** |
| **t9** (labels set by the code) | crop image | GREEK_NORMAL | n/a | pco = **63153**. Keep txt and font (the code sets it). |
| **t11 t13** (panels and dividers) | crop image | GREEK_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | GREEK_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** (progress bar) | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r1 r2 r4a r4b r2a r2b r3a r3b r10 r11 r3 r4** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |
| **b204** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageGrk

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `bt0.bco=6391` | `bt0.pco=10433` | bt1 Touch Release |
| `bt1.bco=6391` | `bt1.pco=65468` | bt1 Touch Release |
| `bt2.bco=6391` | `bt2.pco=10433` | bt1 Touch Release |
| `bt3.bco=6391` | `bt3.pco=10433` | bt1 Touch Release |
| `bt8.bco=6391` | **delete the line** (its label is in the picture, and a picture button has no bco) | bt8 Touch Release (2 lines) |
| `bt8.bco=55715` | **delete the line** (its label is in the picture, and a picture button has no bco) | bt8 Touch Release (2 lines) |
| `n51.bco=65501` | `n51.pco=10433` | bt8 Touch Release |
| `t2.bco=64918` | `t2.pco=43008` | pageGrk Preinitialize |
| `t2.bco=65395` | `t2.pco=10433` | pageGrk Preinitialize |

**No `xstr` changes:** the pictures have a window drawn exactly where each of this page's `xstr` lines paints its box, in the same colour.

## 4. Teensy firmware

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b204, bt8, t2, t40, t9) leave clean patina or enamel when hidden.
