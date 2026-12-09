# Verdigris & Ivory theme: Index page (pageIndex)

**Save As a new name first.** For Ed's `RE314.HMI` (ELFOS v314), which already has the ± buttons, so this guide
is only about the look.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `index_base.png` → INDEX_BASE | ___ |
| `index_normal.png` → INDEX_NORMAL | ___ |
| `index_pressed.png` → INDEX_PRESSED | ___ |
| `prog_empty.png` → PROG_EMPTY (605 × 10) | ___ |
| `prog_full.png` → PROG_FULL (605 × 10) | ___ |

The slider lever is the **THUMB** picture you imported for Main.

## 2. Attributes on pageIndex

**The page:** sta = **image**, pic = **INDEX_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b100 b101 b102 b103 b203 b2** (top bar) | crop image | INDEX_NORMAL | INDEX_PRESSED | **txt = empty** |
| **bt0 bt2 bt3** (big buttons) | crop image | INDEX_NORMAL | INDEX_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (Stop) | crop image | INDEX_NORMAL | INDEX_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (Enable) | crop image | INDEX_NORMAL | INDEX_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (Synchro) | crop image | INDEX_NORMAL | INDEX_PRESSED | **txt = empty** |
| **bPlus_0 bMinus_0 bPlus_1 bMinus_1** | crop image | INDEX_NORMAL | INDEX_PRESSED | pco = 10433, pco2 = 10433 |
| **t2** (Synchro %) | crop image | INDEX_NORMAL | n/a | pco = 10433 |
| **n51 n52 n53 n54** | crop image | INDEX_NORMAL | n/a | pco = 10433 |
| **n1 t7 n0** (Index, Divisions, Next Index read-outs) | crop image | INDEX_NORMAL | n/a | pco = 10433 |
| **tFileName** | crop image | INDEX_NORMAL | n/a | pco = 10433 |
| **t3** (Divisions / Degrees) | crop image | INDEX_NORMAL | n/a | pco = **63153** (engraved gold). Keep txt; the code changes it. |
| **t16 t17 t18 t9 t12 t4 t10 t13 t14 t11 t20 t6 t8 t15 t5** (labels) | crop image | INDEX_NORMAL | n/a | **txt = empty** |
| **t0 t1** (top bar, divider) | crop image | INDEX_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | INDEX_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **r0 r3 r4 r11–r15 r20 r21 r31 r32** | *leave as they are* | | | white (65535) on the white enamel plates |
| **x7** | *leave* | | | always hidden |

## 3. Code changes on pageIndex

Background colours used as signals become text colours.

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release | `bt0.bco=19367`, `bt2.bco=19367`, `bt3.bco=19367` | `bt0.pco=10433`, `bt2.pco=10433`, `bt3.pco=10433` |
| | `bt1.bco=19367` | `bt1.pco=65468` |
| **Page Preinitialize** (1), **h1** (1), **bt8** (1) | `n51.bco=63488` | `n51.pco=63488` |
| **Page Preinitialize** (2), **h1** (2), **bt8** (3) | `n51.bco=65501` | `n51.pco=10433` |
| **Page Preinitialize**, **r0** (1 each) | `t2.bco=64918` | `t2.pco=43008` |
| | `t2.bco=65395` | `t2.pco=10433` |
| **Page Preinitialize** (5), **r11 r12 r13 r14 r15** (1 each), **r32** (1) | `t7.bco=54970` | `t7.pco=33808` (grey = read-only, from a file) |
| **Page Preinitialize** (5), **r11 r12 r13 r14 r15** (1 each), **r31** (1) | `t7.bco=65395` | `t7.pco=10433` |

`r3.bco=…` stays as it is. It colours the M3 radio's square when Synchro locks it.

**The "%" labels:** 12 `xstr` lines paint a beige box. Replace `63253,1,1,1` with `INDEX_NORMAL,1,1,0` (your picture
ID) in each. If you made the Osw24 font, also change the 5th number (`6`) to its ID, as on Main.

| Component | Event | `xstr` lines |
|---|---|---|
| Page pageIndex | Preinitialize | 3 |
| Page pageIndex | Postinitialize | 1 |
| Slider h1 | Touch Release | 3 |
| Slider h0 | Touch Release | 2 |
| Radio r0, r3, r4 | Touch Release | 1 each |

## 4. Teensy firmware

During an E-stop or limit warning the Teensy greys the big buttons by changing their background colour (`bco`).
A picture-backed button can't show a background colour, so with Ed's v314 firmware everything works except that
grey-out. The fix (tint the arrow glyph instead: `btN.pco=55715`) is a small firmware change, to be offered to Ed as
its own pull request.

## 5. Check in Debug

- [ ] Index is lit, and the top-bar icons show.
- [ ] **Spindle** selected: the left slider, its ± and dials show; the right side is patina. **M3/M4**: the other way.
- [ ] M3 set to linear: the M3 label and radio disappear, and the enamel stays clean.
- [ ] **Fixed**: no file name; **File**: "File" and the file name appear, and Divisions turns grey.
- [ ] Div / Deg switches the label between "Divisions" and "Degrees".
- [ ] The progress bar fills with brass as the index runs.
- [ ] Enable plates go from oxblood "Disabled" to green "Enabled"; the pressed big button shows the green well.
