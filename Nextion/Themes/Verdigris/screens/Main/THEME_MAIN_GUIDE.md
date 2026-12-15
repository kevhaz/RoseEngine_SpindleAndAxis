# Verdigris & Ivory theme: pageMain

For Ed's `RE314.HMI` (ELFOS v314), which has the ± slider buttons. Only **pageMain** changes.

**Before you start: File > Save As a new name.** If anything goes wrong, you still have Ed's original.

## What's in the folder

| File | What it is |
|---|---|
| `main_base.png` | Page background: the static artwork, shown wherever a component is hidden (M4, Synchro) |
| `main_normal.png` | Every button, dial and slot in its normal (unpressed / off) look |
| `main_pressed.png` | The same, pressed / on: lit green wells, enable plates green, Synchro lit |
| `slider_thumb.png` | The brass slider lever, 80 × 22 (shared with the other pages) |
| `preview_main.png` | What the finished screen should look like, idle (top) and running (bottom) |

The pictures are already converted to the Nextion's 16-bit colours, so the editor's conversion won't alter or band them.

How it works: each button, dial and label is set to **crop image**, which means it shows its own rectangle of one of
the full-screen pictures. Text the Nextion draws itself (numbers, %, Enabled/Disabled, Ed's arrow glyphs) still
appears on top.

## 1. Import the pictures

1. In the **Picture** panel (bottom left), click **+**.
2. Add `main_base.png`, `main_normal.png`, `main_pressed.png` and `slider_thumb.png`, **in that order**.
3. Write down the ID number the editor shows next to each one:

| Picture | ID |
|---|---|
| BASE | ___ |
| NORMAL | ___ |
| PRESSED | ___ |
| THUMB | ___ |

(If the list was empty before, they will be 0, 1, 2, 3.)

## 2. Set the attributes

Open **pageMain**. Click each component (or Ctrl-click several of the same kind) and set the values in the
Attribute panel. **sta** is a drop-down: choose *crop image* or *image* by name.

Colour numbers used below:

- **10433** is the dark ink;
- **65468** is the light ivory text;
- **43008** is dark red.

**The page** (click an empty area): sta = **image**, pic = **BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b100 b101 b102 b103 b203 b2** (top bar) | crop image | NORMAL | PRESSED | **txt = empty**: the icons and labels are in the picture |
| **bt0 bt2 bt3 bt4 bt5 bt6** (big buttons) | crop image | NORMAL | PRESSED | pco = 10433, pco2 = 10433. Keep txt and font as they are. |
| **bt1 bt7** (Stop) | crop image | NORMAL | PRESSED | pco = 65468, pco2 = 65468. Keep txt and font. |
| **bt10 bt11** (Enable) | crop image | NORMAL | PRESSED | pco = 65468, pco2 = 65468. Keep txt. |
| **bt8** (Synchro) | crop image | NORMAL | PRESSED | **txt = empty** |
| **bPlus_0 bMinus_0 bPlus_1 bMinus_1** (±) | crop image | NORMAL | PRESSED | pco = 10433, pco2 = 10433 |
| **t2** (Synchro %) | crop image | NORMAL | n/a | pco = 10433 |
| **n51 n52 n53 n54** (max speed / accel) | crop image | NORMAL | n/a | pco = 10433 |
| **t0 t11** (Spindle / Axis) | crop image | NORMAL | n/a | **txt = empty** |
| **t6 t7 t8 t15** (Z / X / M3 / M4 labels) | crop image | NORMAL | n/a | **txt = empty** |
| **t20** (top bar) and **t1** (divider line) | crop image | NORMAL | n/a | none |
| **r1 r2 r3 r4** (radios) | *leave as they are* | | | They stay white (65535) on the white enamel plate. |
| **n0** (new in RE314: a white number box at 111,135 whose code is all commented out) | **delete it** | | | Otherwise it shows as a white box over the artwork. |

On dual-state buttons (bt…), some editor versions name the picture fields **picc0 / picc1** instead of
picc / picc2. Either way, the first is the normal state and the second the pressed state.

**Sliders h0 and h1:**

| Attribute | Value |
|---|---|
| sta | crop image |
| picc | NORMAL |
| psta (the cursor fill) | image |
| cursor picture (the picture field that appears when psta = image) | THUMB |
| wid / hig | 80 / 22 |

## 3. Code changes (pageMain only)

A picture-backed component has no background colour (bco): the compiler rejects any line that sets or reads one.
So wherever Ed changes a background colour as a signal, it becomes a text colour (pco) instead. Use **Ctrl+F** to find each one.

**a) E-stop reset: the Touch Release Events of bt1 and of bt7.** Each has a block of `btN.bco=1048` lines.

| Change | To |
|---|---|
| `bt0.bco=1048` … `bt6.bco=1048` (except bt1) | `bt0.pco=10433` … `bt6.pco=10433` |
| `bt1.bco=1048` and `bt7.bco=1048` | `bt1.pco=65468` and `bt7.pco=65468` |

bt7's event has `bt7.bco=1048` twice; change both. That's 17 lines altogether.

**b) The red "M3 over its max speed" warning on n51:** nothing to do. In RE314 Ed has commented these lines out.

**c) The Synchro % tint: Page Preinitialize Event.**

| Change | To |
|---|---|
| `t2.bco=64918` | `t2.pco=43008` |
| `t2.bco=65395` | `t2.pco=10433` |

**d) Two "%" labels in bt8's Touch Release Event**, which still paint a beige box:

```
xstr 23,298,60,24,6,0,63253,1,1,1,vaSpeedTemp.txt
xstr 728,298,60,24,6,0,63253,1,1,1,vaSpeedTemp.txt
```
In each line, replace `63253,1,1,1` with `NORMAL,1,1,0`, using your NORMAL picture ID. For example, if NORMAL is 1:
```
xstr 23,298,60,24,6,0,1,1,1,0,vaSpeedTemp.txt
```
The final 0 means "crop image", so the label's background is cut from the ivory slot.

Leave all the other `xstr` lines alone; they already draw with a transparent background.

## 4. Teensy firmware

During an E-stop or limit warning the Teensy greys the big buttons by changing their background colour (`bco`).
A picture-backed button can't show a background colour, so with Ed's v314 firmware everything works except that
grey-out. The fix (tint the arrow glyph instead: `btN.pco=55715`) is a small firmware change, to be offered to Ed as
its own pull request.

## 5. Compile and check in Debug

- [ ] The top bar shows the icons, Main is lit, and nothing is drawn twice (txt emptied).
- [ ] The spindle/axis buttons show Ed's arrows in dark ink, and Stop shows its glyph in light ivory on red.
- [ ] Press and hold a top-bar button: its plate darkens.
- [ ] The sliders show the brass lever, and the % label updates when you drag or use ±.
- [ ] Z/X/M3/M4: the radio circles sit cleanly on the white plate, with no visible squares.
- [ ] Synchro on: the plate lights. Set a negative synchro value: the % turns dark red.
- [ ] 4-motor setup: M4 and its radio disappear cleanly.

Then **File > TFT file output**, copy it to the microSD card, and load it as before.

## Known quirks

- The "%" labels are a little right of centre. Ed's `xstr` lines still use the RE313c positions (x = 23 and
  728) for what is now an 80 px column. Changing 23 → 10 and 728 → 730 in every `xstr` on the page centres them;
  worth suggesting to Ed rather than changing here.

- The "%" label sits in the middle of the slider, as in Ed's design, so the lever partly covers it around 50%.
  Moving the label is a separate change if it bothers you.
- Text the Nextion draws (numbers, Enabled/Disabled, the arrows) uses Ed's existing fonts. A matching serif font
  can be generated in the editor (Tools > Font Generator) later if you want those to match the engraved labels too.
