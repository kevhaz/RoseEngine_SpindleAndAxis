# Verdigris & Ivory theme: Sync page (pageSync)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

**The design:**
- **Top bar:** Sync opens the second-level menu, so the top bar shows Home, **Sync**, Recip, Rose, Greek Key, Program
  and More, with icons matching the Home page's bottom row.
- **Axis selector:** the Z / X / M3 / M4 selector sits on a white enamel strip, as on Main.
- **Helix Type:** Left and Right are on their own enamel plate, with a brass helix wound round an ivory shaft above
  them.
- **Direction:** CCW and CW are brass plates with curved-arrow icons. Ed's red text still marks the chosen one.
- **Units:** Revolutions / Degrees is a pair of small plates; the chosen one lights green.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `sync_base.png` → SYNC_BASE | ___ |
| `sync_normal.png` → SYNC_NORMAL | ___ |
| `sync_pressed.png` → SYNC_PRESSED | ___ |

Reuse THUMB, PROG_EMPTY and PROG_FULL from the other pages.

## 2. Attributes on pageSync

**The page:** sta = **image**, pic = **SYNC_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b104 b105 b200 b201 b202 b2** (top bar) | crop image | SYNC_NORMAL | SYNC_PRESSED | **txt = empty** |
| **bt0 bt2 bt3** (big buttons) | crop image | SYNC_NORMAL | SYNC_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **bt1** (Stop) | crop image | SYNC_NORMAL | SYNC_PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (Enable) | crop image | SYNC_NORMAL | SYNC_PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (Synchro) | crop image | SYNC_NORMAL | SYNC_PRESSED | **txt = empty** |
| **bt5 bt4** (Revolutions / Degrees) | crop image | **SYNC_PRESSED** | **SYNC_NORMAL** | **txt = empty.** The pictures are swapped on purpose, because Ed lights the chosen one at val 0. |
| **b6 b5** (CCW / CW) | crop image | SYNC_NORMAL | SYNC_PRESSED | **Keep txt, font and pco.** The red text marks the chosen direction. |
| **bPlus_0 bMinus_0 bPlus_1 bMinus_1** | crop image | SYNC_NORMAL | SYNC_PRESSED | pco = 10433, pco2 = 10433 |
| **n51 n52 n53 n54** | crop image | SYNC_NORMAL | n/a | pco = 10433 |
| **t2** (Synchro %) | crop image | SYNC_NORMAL | n/a | pco = 10433 |
| **n0** (count, read-only) | crop image | SYNC_NORMAL | n/a | pco = 10433 |
| **t13 t14 t40** (values) | crop image | SYNC_NORMAL | n/a | pco = 10433 |
| **t9** ("M3 Radius" / "M4 Radius") | crop image | SYNC_NORMAL | n/a | pco = **63153** (engraved gold). **Keep txt**: the code sets it. Font: Play24 if you made it. |
| **t19 t10 t4 t400** (Z / X / M3 / M4) | crop image | SYNC_NORMAL | n/a | **txt = empty** |
| **t0 t22 t21 t12** ("Helix Type:", Left, Right, "Distance") | crop image | SYNC_NORMAL | n/a | **txt = empty** |
| **t20 t1** (top bar, divider line) | crop image | SYNC_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | SYNC_NORMAL | n/a | psta = image, cursor picture = THUMB, wid 80, hig 22 |
| **jProgress** | **image** | n/a | n/a | bpic = PROG_EMPTY, ppic = PROG_FULL |
| **rLeftHand rRightHand** | *radio* | | | **bco = 65535** (white), so they sit cleanly on the new enamel plate |
| **r1 r2 r3 r4** | *leave as they are* | | | White on the enamel strip |
| **x0** | *leave* | | | Always hidden by the page |

## 3. Code changes on pageSync

| Where | Change | To |
|---|---|---|
| **bt1**, Touch Release | `bt0.bco=52356`, `bt2.bco=52356`, `bt3.bco=52356` | `bt0.pco=10433`, `bt2.pco=10433`, `bt3.pco=10433` |
| | `bt1.bco=52356` | `bt1.pco=65468` |
| **bt8**, Touch Release | `n51.bco=65501` | `n51.pco=10433` |
| **Page Preinitialize** | `t2.bco=64918` | `t2.pco=43008` |
| | `t2.bco=65395` | `t2.pco=10433` |

**Delete the 4 `bt8.bco=…` lines** in bt8's Touch Release event (`bt8.bco=55715` twice, `bt8.bco=52356` twice).
bt8 is a picture button now, so it has no bco and the compiler rejects them. Its pressed picture already shows when
Synchro is on. `r3.bco=…` stays: r3's rust square still shows when Synchro locks M3.

**The "%" labels:** 15 `xstr` lines paint a beige box.
- If a line has `63253,1,1,1`, change it to `SYNC_NORMAL,1,1,0`.
- If it has `63253,1,3,1`, change it to `SYNC_NORMAL,1,3,0`.

Leave the lines ending `,1,1,3` or `,1,3,3`: they're already transparent.

| Component | Event | Lines to change |
|---|---|---|
| Page pageSync | Preinitialize | 2 |
| Slider h0 | Touch Release | 2 |
| Slider h1 | Touch Release | 3 |
| Radio r1, r2, r3, r4 | Touch Release | 2 each |

## 4. Teensy firmware

The firmware sets `pageSync.b5.pco=0` / `b6.pco=0` to clear the direction marking. That still works on the brass
plates.

**E-stop and limit warnings:** build the Teensy firmware with `ESTOP_TEXT_COLOUR` switched on (in `5Rose_C_Defines.h`; it's already on in the `esp32-monitor` build). The big buttons' text then turns red during an E-stop or limit warning, since a picture button can't show a red background, and pressing Stop sets it back.

## 5. Check in Debug

- [ ] Sync is lit, and the second-level menu icons show.
- [ ] Z / X / M3 / M4: radios sit cleanly on the enamel strip. Choosing M3 or M4 radial shows "M3 Radius" in gold
      with its value.
- [ ] Left / Right radios sit cleanly on their plate.
- [ ] CCW / CW: the chosen one's text turns red.
- [ ] Revolutions / Degrees: the chosen one is green, the other brass.
- [ ] M3 axial: Synchro and its % disappear, leaving patina.
- [ ] Both sliders: brass lever, ± and % label work.
