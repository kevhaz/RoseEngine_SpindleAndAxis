# Verdigris & Ivory theme: More (preferences) (pageMore)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `more_base.png` → MORE_BASE | ___ |
| `more_normal.png` → MORE_NORMAL | ___ |
| `more_pressed.png` → MORE_PRESSED | ___ |
| `thumb_22x39.png` → THUMB_22X39 | ___ |

## 2. Attributes on pageMore

**The page:** sta = **image**, pic = **MORE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b7 b6 b5 b4 bt2 bt3 b0 b8 b9 b10** (menu plates) | crop image | MORE_NORMAL | MORE_PRESSED | **txt = empty** |
| **n0 n1 n2 n3 n4** (values) | crop image | MORE_NORMAL | n/a | pco = 10433 |
| **t8** (read-outs) | crop image | MORE_NORMAL | n/a | pco = 10433 |
| **t3** (headings) | crop image | MORE_NORMAL | n/a | **txt = empty** |
| **t9 t0 t14 t6 t7 t11 t1 t5** (labels) | crop image | MORE_NORMAL | n/a | **txt = empty** |
| **t2 t10 t51 t4** (panels and dividers) | crop image | MORE_NORMAL | n/a | none |
| **h0** (sliders) | crop image | MORE_NORMAL | n/a | psta = image, cursor picture = THUMB_22X39, wid 22, hig 39 |
| **c1 c3 c5 c7 c9 c11** (radios / checkboxes to whiten) | *radio* |  |  | **bco = 65535** (white), so it sits cleanly on its enamel plate |
| **c0 c2 c4 c6 c8 c10** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageMore

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (bt2, n1, n2, n3, n4) leave clean patina or enamel when hidden.
