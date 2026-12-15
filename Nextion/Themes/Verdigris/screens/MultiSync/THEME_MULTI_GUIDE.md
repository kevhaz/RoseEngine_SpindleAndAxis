# Verdigris & Ivory theme: MultiSync page (pageMulti)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

**The design:**
- **The ledger:** the five rows (Z, X, M3, M4, Spindle) sit in a brass-framed ledger with engraved column headings.
- **The cells:**
  - each axis button is a brass plate that turns green when selected;
  - Target, MaxSpd and % are ivory dials;
  - Enable is the usual oxblood/green plate.
- **Row highlight:** the row the sliders control glows gold round its cells. That's Ed's highlight bar (t2 to t6),
  now cut from the pressed picture.
- **Synchronized** is a wide plate with a long well that lights green.
- **"Run Single Axis?" box:** it stays a plain box, recoloured ivory and brass.

**Fewer edits than usual:** Ed's 62 `xstr` lines for the "%" labels need **no change**. The slots have a matching
window drawn exactly where those lines paint their box.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `multi_base.png` → MULTI_BASE | ___ |
| `multi_normal.png` → MULTI_NORMAL | ___ |
| `multi_pressed.png` → MULTI_PRESSED | ___ |

Reuse THUMB, PROG_EMPTY and PROG_FULL from the other pages.

## 2. Attributes on pageMulti

**The page:** sta = **image**, pic = **MULTI_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b100 b101 b102 b103 b203 b2** (top bar) | crop image | MULTI_NORMAL | MULTI_PRESSED | **txt = empty** |
| **t15** (top-bar background) | crop image | MULTI_NORMAL | n/a | none |
| **bt0** (Go) | crop image | MULTI_NORMAL | MULTI_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (Stop) | crop image | MULTI_NORMAL | MULTI_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt2** (Synchronized) | crop image | MULTI_NORMAL | MULTI_PRESSED | **txt = empty** |
| **bt1001 bt1002 bt1003 bt1004 bt1000** (row axis buttons) | crop image | MULTI_NORMAL | MULTI_PRESSED | **txt = empty** |
| **bt1201 bt1202 bt1203 bt1204 bt1200** (Dir) | crop image | MULTI_NORMAL | MULTI_PRESSED | Keep txt and font (the arrow glyph changes). pco = 10433, pco2 = 10433. (A crop-image button has no bco/bco2: see the code changes) |
| **n10 n11 n12 n13 n14** (Waves) | **leave solid** | | | pco = 10433 |
| **bt1101 bt1102 bt1103 bt1104 bt1100** (Target) | crop image | MULTI_NORMAL | **MULTI_NORMAL** | pco = 10433, pco2 = 10433. Keep txt. |
| **bt1301 bt1302 bt1303 bt1304 bt1300** (Enable) | crop image | MULTI_NORMAL | MULTI_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **n1401 n1402 n1403 n1404 n1400** (MaxSpd) | crop image | MULTI_NORMAL | n/a | pco = 10433 |
| **n1 n2 n3 n4 n0a** (%) | crop image | MULTI_NORMAL | n/a | pco = 10433 |
| **t1 t66 t400 t8 t11 t0** (column headings) | crop image | MULTI_NORMAL | n/a | **txt = empty** |
| **t7** ("P" heading, Ed's symbol font) | crop image | MULTI_NORMAL | n/a | pco = **63153** (engraved gold). Keep txt and font. |
| **t2 t3 t4 t5 t6** (row highlight bars) | crop image | **MULTI_PRESSED** | n/a | none. They light the row gold. |
| **n51 n52 n53 n54** | crop image | MULTI_NORMAL | n/a | pco = 10433 |
| **bPlus_0 bMinus_0 bPlus_1 bMinus_1** | crop image | MULTI_NORMAL | MULTI_PRESSED | pco = 10433, pco2 = 10433 |
| **h0 h1** (sliders) | crop image | MULTI_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **tRunSingle** ("Run Single Axis?" box) | **leave solid** | | | bco = **63387** (ivory), pco = 10433 |
| **bYes bNo** | **leave solid** | | | bco = **58761** (brass), bco2 = **41926**, pco = 10433, pco2 = 65468 |
| **c0 c1 c2 c3 c4** (checkboxes) | *leave as they are* | | | White squares; the brass bezels are in the picture |
| **m1 m2 m3 m4** (hotspots) | *leave* | | | |
| **t9 t10 t12 t13 t14 t16 t17 r101 r102 r103 c5 b204** | *leave* | | | Ed hides these as the page opens (unused Recip "Style" controls and a Geo button) |

**Why the Waves-box lines change:** Ed colours each Waves box to match its Dir button's state by copying the
button's colours (`n10.bco=bt1201.bco` / `bt1201.bco2`). Once a Dir button is a crop-image button it has no bco or
bco2, so the compiler rejects those lines. Write the colours as numbers instead: ivory (63387) and pale sage
(53015). The Waves box then turns sage when the direction is reversed, matching the theme.

## 3. Code changes on pageMulti

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release | `bt0.bco=11825` | `bt0.pco=10433` |
| | `bt1.bco=11825` | `bt1.pco=65468` |

**Waves-box colours: 40 lines,** 20 in the page's **Preinitialize** event and 4 in the Touch Release event of each
Dir button (bt1200 to bt1204):

| Replace | With |
|---|---|
| `bt1200.bco2` `bt1201.bco2` `bt1202.bco2` `bt1203.bco2` `bt1204.bco2` | `53015` |
| `bt1200.bco` `bt1201.bco` `bt1202.bco` `bt1203.bco` `bt1204.bco` | `63387` |

Do the **bco2** ones first: `bco` is the start of `bco2`, so replacing `bco` first leaves `630872`. For example,
`n10.bco=bt1201.bco2` becomes `n10.bco=53015`, and `n10.bco=bt1201.bco` becomes `n10.bco=63387`.

**Delete these 6 lines** in bt1's Touch Release event: `bt2.bco=11825`, `bt1000.bco=50712`, `bt1001.bco=50712`,
`bt1002.bco=50712`, `bt1003.bco=50712` and `bt1004.bco=50712`.
Those buttons are pictures now, with their labels in the picture, so they have no bco and the compiler rejects the
lines. Nothing is lost.

**No `xstr` changes** on this page (see above).

## 4. Teensy firmware

Two things for the firmware list:
- **E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.
- **Bug in Ed's v314 (not caused by the theme), now fixed in Ed's master (pull request #23):** in `5Rose_C_Methods.ino`, the code that resets the enable buttons
  after a multi-axis run uses `pageMulti.bt1404` for M4. There's no such component; it should be `bt1304`. As written,
  M4's Enable button doesn't drop back to "Disabled" and the Nextion receives an invalid-component command. That's
  worth a one-line pull request to Ed.

## 5. Check in Debug

- [ ] MultiSync is lit, and the top-bar icons show.
- [ ] Tapping a row's Target, Waves, Dir, Enable or MaxSpd moves the gold highlight to that row, and the sliders
      follow it.
- [ ] The axis buttons turn green when selected; tapping one asks "Run Single Axis?" in the ivory box.
- [ ] Dir toggles its arrow, and that row's Waves box turns pale sage / back to ivory.
- [ ] The % labels sit in their windows on the slots.
- [ ] With no M4, the M4 row is empty except its brass checkbox bezel.
- [ ] Synchronized lights green when pressed.
