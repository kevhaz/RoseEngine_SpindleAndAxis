# Verdigris & Ivory theme: Rose (pageRose)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `rose_base.png` → ROSE_BASE | ___ |
| `rose_normal.png` → ROSE_NORMAL | ___ |
| `rose_pressed.png` → ROSE_PRESSED | ___ |

THUMB, PROG_EMPTY, PROG_FULL are already in the project from the other pages. Reuse their IDs.

## 2. Attributes on pageRose

**The page:** sta = **image**, pic = **ROSE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b201 b202 b200 b105 b104 b110 b2** (navigation plates) | crop image | ROSE_NORMAL | ROSE_PRESSED | **txt = empty** |
| **bt2 bt3 bt0** (big buttons) | crop image | ROSE_NORMAL | ROSE_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (big buttons) | crop image | ROSE_NORMAL | ROSE_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (enable) | crop image | ROSE_NORMAL | ROSE_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (toggles) | crop image | ROSE_NORMAL | ROSE_PRESSED | **txt = empty** |
| **b14 b13 b8 b9 bPlus_1 bMinus_1 bMinus_0 bPlus_0** (buttons) | crop image | ROSE_NORMAL | ROSE_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **n53 n51 n52 n54 t6 t40 t19 t2 t100 t101** (values) | crop image | ROSE_NORMAL | n/a | pco = 10433 |
| **n1 n0 t103** (read-outs) | crop image | ROSE_NORMAL | n/a | pco = 10433 |
| **t24 t4 t200 t13 t1 t5 t0 t3 t11 t21 t14 t7 t9 t8 t10** (labels) | crop image | ROSE_NORMAL | n/a | **txt = empty** |
| **t15 t12 t23 t16** (panels and dividers) | crop image | ROSE_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | ROSE_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** (progress bar) | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r101 r100 r4 r3 r2 r1** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |
| **b204** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageRose

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `bt0.bco=22551` | `bt0.pco=10433` | bt1 Touch Release |
| `bt1.bco=22551` | `bt1.pco=65468` | bt1 Touch Release |
| `bt2.bco=22551` | `bt2.pco=10433` | bt1 Touch Release |
| `bt3.bco=22551` | `bt3.pco=10433` | bt1 Touch Release |
| `bt8.bco=22551` | **delete the line** (its label is in the picture, and a picture button has no bco) | bt8 Touch Release (2 lines) |
| `bt8.bco=55715` | **delete the line** (its label is in the picture, and a picture button has no bco) | bt8 Touch Release (2 lines) |
| `n51.bco=65501` | `n51.pco=10433` | bt8 Touch Release |
| `t2.bco=64918` | `t2.pco=43008` | pageRose Preinitialize |
| `t2.bco=65395` | `t2.pco=10433` | pageRose Preinitialize |

**No `xstr` changes:** the pictures have a window drawn exactly where each of this page's `xstr` lines paints its box, in the same colour.

## 4. Teensy firmware

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b204, bt8, r100, r101, r3, r4, t0, t16, t2, t23, t24, t3…) leave clean patina or enamel when hidden.
