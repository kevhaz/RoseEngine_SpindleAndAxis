# Verdigris & Ivory theme: Z axis preferences (pageZ)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `zaxis_base.png` → ZAXIS_BASE | ___ |
| `zaxis_normal.png` → ZAXIS_NORMAL | ___ |
| `zaxis_pressed.png` → ZAXIS_PRESSED | ___ |

## 2. Attributes on pageZ

**The page:** sta = **image**, pic = **ZAXIS_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b4 b5 b6 b7 b0 b10** (menu plates) | crop image | ZAXIS_NORMAL | ZAXIS_PRESSED | **txt = empty** |
| **t37 t38 n0** (values) | crop image | ZAXIS_NORMAL | n/a | pco = 10433 |
| **t46 t47 t48 t49 t11** (read-outs) | crop image | ZAXIS_NORMAL | n/a | pco = 10433 |
| **t1** (headings) | crop image | ZAXIS_NORMAL | n/a | **txt = empty** |
| **t4 t32 t24 t2 t3 t30 t31 t0 t6** (labels) | crop image | ZAXIS_NORMAL | n/a | **txt = empty** |
| **t10 t5 t51** (panels and dividers) | crop image | ZAXIS_NORMAL | n/a | none |
| **r6 r7 r0 r1** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageZ

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b0, t11) leave clean patina or enamel when hidden.
