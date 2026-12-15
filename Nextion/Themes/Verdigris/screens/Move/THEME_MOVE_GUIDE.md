# Verdigris & Ivory theme: Move page (pageMove)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

**The design:**
- **Axis plates:** each axis (Z, X, M3, M4) has its own white enamel plate, with its two preset radios, 1 and 2.
- **Title and decoration:** an engraved "Measured Move" title above a cross-slide with a handwheel, graduated collar
  and lead screw.
- **Left column:** Move has no left slider, so a brass rule stands in the empty column.
- **Right side:** two small rosettes fill the space where Ed's hidden "Total" box sits.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `move_base.png` → MOVE_BASE | ___ |
| `move_normal.png` → MOVE_NORMAL | ___ |
| `move_pressed.png` → MOVE_PRESSED | ___ |

THUMB, PROG_EMPTY and PROG_FULL are already in the project from the other pages. Reuse their IDs.

## 2. Attributes on pageMove

**The page:** sta = **image**, pic = **MOVE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b100 b101 b102 b103 b203 b2** (top bar) | crop image | MOVE_NORMAL | MOVE_PRESSED | **txt = empty** |
| **bt0 bt2 bt3** (big buttons) | crop image | MOVE_NORMAL | MOVE_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (Stop) | crop image | MOVE_NORMAL | MOVE_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt11** (Enable) | crop image | MOVE_NORMAL | MOVE_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bPlus_0 bMinus_0** | crop image | MOVE_NORMAL | MOVE_PRESSED | pco = 10433, pco2 = 10433 |
| **n53 n54** | crop image | MOVE_NORMAL | n/a | pco = 10433 |
| **t7 n0** (Distance and Count values) | crop image | MOVE_NORMAL | n/a | pco = 10433 |
| **t5 t3** ("Distance", "Count") | crop image | MOVE_NORMAL | n/a | pco = **63153** (engraved gold). **Keep txt**: the code rewrites t5. Font: Play24 if you made it. |
| **t1 t22 t4 t11** (Z / X / M3 / M4) | crop image | MOVE_NORMAL | n/a | **txt = empty** |
| **t13 t18 t14 t16 t15 t17 t8 t9** (the small 1 / 2 numbers) | crop image | MOVE_NORMAL | n/a | **txt = empty** |
| **t12 t19 t20** (purple dividers between the axes) | crop image | MOVE_NORMAL | n/a | **txt = empty** |
| **t10 t2** (top bar, divider line) | crop image | MOVE_NORMAL | n/a | none |
| **h0** (slider) | crop image | MOVE_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r1 r11 r2 r12 r3 r13 r4 r14** | *leave as they are* | | | White (65535) on the enamel plates |
| **t0 t6** ("Total") | *leave* | | | Always hidden by the page |

## 3. Code changes on pageMove

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release | `bt0.bco=22551`, `bt2.bco=22551`, `bt3.bco=22551` | `bt0.pco=10433`, `bt2.pco=10433`, `bt3.pco=10433` |
| | `bt1.bco=22551` | `bt1.pco=65468` |

**The "%" label:** 12 `xstr` lines paint a beige box. In each, replace `63253,1,1,1` with `MOVE_NORMAL,1,1,0`, using
your picture ID.

| Component | Event | `xstr` lines |
|---|---|---|
| Page pageMove | Preinitialize | 2 |
| Slider h0 | Touch Release | 2 |
| Radio r1, r11, r2, r12, r3, r13, r4, r14 | Touch Release | 1 each |

## 4. Teensy firmware

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Move is lit, and the top-bar icons show.
- [ ] Each axis plate shows its letter, and its two radios with 1 and 2 beside them. Choosing a preset loads its
      Distance and speed.
- [ ] With M3 or M4 absent, its letter, numbers and radios disappear, leaving a clean enamel plate.
- [ ] "Distance" and "Count" show in gold; the values show on ivory.
- [ ] The slider shows the brass lever; ± and the % label work.
- [ ] Enable goes from oxblood "Disabled" to green "Enabled"; Go shows the green well.
