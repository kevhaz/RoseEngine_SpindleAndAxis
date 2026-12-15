# Verdigris & Ivory theme: Program (pageProgram)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `program_base.png` → PROGRAM_BASE | ___ |
| `program_normal.png` → PROGRAM_NORMAL | ___ |
| `program_pressed.png` → PROGRAM_PRESSED | ___ |

THUMB, PROG_EMPTY, PROG_FULL are already in the project from the other pages. Reuse their IDs.

## 2. Attributes on pageProgram

**The page:** sta = **image**, pic = **PROGRAM_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b202 b201 b200 b105 b104 b110 b2** (navigation plates) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | **txt = empty** |
| **bt3 bt0 bt2** (big buttons) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (big buttons) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (enable) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (toggles) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | **txt = empty** |
| **bPlus_1 bMinus_1 bMinus_0 bPlus_0** (buttons) | crop image | PROGRAM_NORMAL | PROGRAM_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **n53 n51 tFileName t7 n54 n1 n52 t4 t40 t2** (values) | crop image | PROGRAM_NORMAL | n/a | pco = 10433 |
| **t15 t21 t22 t200** (read-outs) | crop image | PROGRAM_NORMAL | n/a | pco = 10433 |
| **t10 t5 t24 t3 t23 t16 t19 t20 t8 t90 t12 t13 t17 t11 t18 t6** (labels) | crop image | PROGRAM_NORMAL | n/a | **txt = empty** |
| **t9** (labels set by the code) | crop image | PROGRAM_NORMAL | n/a | pco = **63153**. Keep txt and font (the code sets it). |
| **t0 t1** (panels and dividers) | crop image | PROGRAM_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | PROGRAM_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** (progress bar) | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r40 r50 r2 r1 r8 r9 r3 r4** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |
| **b204** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageProgram

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `bt0.bco=1659` | `bt0.pco=10433` | bt1 Touch Release |
| `bt1.bco=1659` | `bt1.pco=65468` | bt1 Touch Release |
| `bt2.bco=1659` | `bt2.pco=10433` | bt1 Touch Release |
| `bt3.bco=1659` | `bt3.pco=10433` | bt1 Touch Release |
| `n51.bco=65501` | `n51.pco=10433` | bt8 Touch Release |
| `t2.bco=64918` | `t2.pco=43008` | pageProgram Preinitialize |
| `t2.bco=65395` | `t2.pco=10433` | pageProgram Preinitialize |
| `t7.bco=50712` | `t7.pco=33808` | pageProgram Preinitialize, r50 Touch Release (2 lines) |
| `t7.bco=65395` | `t7.pco=10433` | pageProgram Preinitialize, r40 Touch Release (2 lines) |

**No `xstr` changes:** the pictures have a window drawn exactly where each of this page's `xstr` lines paints its box, in the same colour.

## 4. Teensy firmware

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b204, bt8, t2, t40, t9) leave clean patina or enamel when hidden.
