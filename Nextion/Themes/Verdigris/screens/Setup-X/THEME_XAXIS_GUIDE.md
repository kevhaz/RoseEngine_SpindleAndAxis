# Verdigris & Ivory theme: X axis preferences (pageX)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `xaxis_base.png` → XAXIS_BASE | ___ |
| `xaxis_normal.png` → XAXIS_NORMAL | ___ |
| `xaxis_pressed.png` → XAXIS_PRESSED | ___ |

## 2. Attributes on pageX

**The page:** sta = **image**, pic = **XAXIS_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b4 b5 b6 b7 b0 b10** (menu plates) | crop image | XAXIS_NORMAL | XAXIS_PRESSED | **txt = empty** |
| **t9 t10 n0** (values) | crop image | XAXIS_NORMAL | n/a | pco = 10433 |
| **t60 t61 t62 t63 t11** (read-outs) | crop image | XAXIS_NORMAL | n/a | pco = 10433 |
| **t0** (headings) | crop image | XAXIS_NORMAL | n/a | **txt = empty** |
| **t7 t50 t4 t33 t34 t24 t2 t3 t30 t6 t8** (labels) | crop image | XAXIS_NORMAL | n/a | **txt = empty** |
| **t1 t5 t51** (panels and dividers) | crop image | XAXIS_NORMAL | n/a | none |
| **c2 c3** (radios / checkboxes to whiten) | *radio* |  |  | **bco = 65535** (white), so it sits cleanly on its enamel plate |
| **c0 c1 r8 r9 r0 r1** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageX

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b0, t11) leave clean patina or enamel when hidden.
