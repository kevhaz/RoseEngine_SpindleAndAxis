# Verdigris & Ivory theme: Begin & End (B&E) (pageBE)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `be_base.png` → BE_BASE | ___ |
| `be_normal.png` → BE_NORMAL | ___ |
| `be_pressed.png` → BE_PRESSED | ___ |
| `thumb_95x22.png` → THUMB_95X22 | ___ |

## 2. Attributes on pageBE

**The page:** sta = **image**, pic = **BE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b110 b104 b105 b100 b101 b102 b103 b3 b2** (navigation plates) | crop image | BE_NORMAL | BE_PRESSED | **txt = empty** |
| **bt2 bt1 bt3 bt0** (toggles) | crop image | BE_NORMAL | BE_PRESSED | pco = 10433, pco2 = 10433. Keep txt and font. |
| **n51 n53 n52 n54** (values) | crop image | BE_NORMAL | n/a | pco = 10433 |
| **t2 t4 t1 t3** (read-outs) | crop image | BE_NORMAL | n/a | pco = 10433 |
| **t12 t11 t10 t9 t0 t5 t8 t13 t14 t15** (labels) | crop image | BE_NORMAL | n/a | **txt = empty** |
| **t6 t7** (panels and dividers) | crop image | BE_NORMAL | n/a | none |
| **h0 h1** (sliders) | crop image | BE_NORMAL | n/a | psta = image, cursor picture = THUMB_95X22, wid 95, hig 22 |
| **r1 r2 r3 r4** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |
| **b210 b203 b202 b201 b200** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageBE

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `bt0.bco=34913` | leave (a picture button ignores bco) | bt1 Touch Release |
| `bt2.bco=34913` | leave (a picture button ignores bco) | bt1 Touch Release |
| `bt3.bco=34913` | leave (a picture button ignores bco) | bt1 Touch Release |

**No `xstr` changes:** the pictures have a window drawn exactly where each of this page's `xstr` lines paints its box, in the same colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b200, b201, b202, b203, b210, bt0, bt1, bt2, bt3, h0, h1, n51…) leave clean patina or enamel when hidden.
