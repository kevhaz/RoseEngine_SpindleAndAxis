# Verdigris & Ivory theme: Reciprocate (pageRec)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `recip_base.png` → RECIP_BASE | ___ |
| `recip_normal.png` → RECIP_NORMAL | ___ |
| `recip_pressed.png` → RECIP_PRESSED | ___ |

THUMB, PROG_EMPTY, PROG_FULL are already in the project from the other pages. Reuse their IDs.

## 2. Attributes on pageRec

**The page:** sta = **image**, pic = **RECIP_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b201 b200 b202 b104 b110 b105 b2** (navigation plates) | crop image | RECIP_NORMAL | RECIP_PRESSED | **txt = empty** |
| **bt0 bt3 bt2** (big buttons) | crop image | RECIP_NORMAL | RECIP_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (big buttons) | crop image | RECIP_NORMAL | RECIP_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (enable) | crop image | RECIP_NORMAL | RECIP_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (toggles) | crop image | RECIP_NORMAL | RECIP_PRESSED | **txt = empty** |
| **b9 b8 b13 b14 bPlus_1 bMinus_1 bMinus_0 bPlus_0** (buttons) | crop image | RECIP_NORMAL | RECIP_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **t2 n3 t4 t5 t40 n53 n51 n52 n54 t21 t15 n2 n4** (values) | crop image | RECIP_NORMAL | n/a | pco = 10433 |
| **n0 n1** (read-outs) | crop image | RECIP_NORMAL | n/a | pco = 10433 |
| **t10 t400 t11 t8 t100 t3 t38 t44 t0 t13 t22 t7 t20 t16 t14 t17 t18** (labels) | crop image | RECIP_NORMAL | n/a | **txt = empty** |
| **t12 t90 t9** (labels set by the code) | crop image | RECIP_NORMAL | n/a | pco = **63153**. Keep txt and font (the code sets it). |
| **t6 t1** (panels and dividers) | crop image | RECIP_NORMAL | n/a | none |
| **h1 h0** (sliders) | crop image | RECIP_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** (progress bar) | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r1 r2 r7 r8 r3 r101 r102 r103 r4 c0 r104** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |
| **p0 p1** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageRec

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `bt0.bco=12946` | `bt0.pco=10433` | bt1 Touch Release |
| `bt1.bco=12946` | `bt1.pco=65468` | bt1 Touch Release |
| `bt2.bco=12946` | `bt2.pco=10433` | bt1 Touch Release |
| `bt3.bco=12946` | `bt3.pco=10433` | bt1 Touch Release |
| `n4.bco=64918` | `n4.pco=43008` | pageRec Preinitialize |
| `n4.bco=65395` | `n4.pco=10433` | pageRec Preinitialize |
| `n51.bco=65501` | `n51.pco=10433` | bt8 Touch Release |
| `t15.bco=64918` | `t15.pco=43008` | pageRec Preinitialize |
| `t15.bco=65395` | `t15.pco=10433` | pageRec Preinitialize |
| `t2.bco=64918` | `t2.pco=43008` | pageRec Preinitialize |
| `t2.bco=65395` | `t2.pco=10433` | pageRec Preinitialize |
| `t21.bco=64918` | `t21.pco=43008` | pageRec Preinitialize |
| `t21.bco=65395` | `t21.pco=10433` | pageRec Preinitialize |

**No `xstr` changes:** the pictures have a window drawn exactly where each of this page's `xstr` lines paints its box, in the same colour.

## 4. Teensy firmware

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (bt8, c0, n2, n4, t16, t17, t18, t2, t40, t9) leave clean patina or enamel when hidden.
