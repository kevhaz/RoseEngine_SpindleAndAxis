# Verdigris & Ivory theme: Motor 3 preferences (pageMotor_3)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `motor3_base.png` → MOTOR3_BASE | ___ |
| `motor3_normal.png` → MOTOR3_NORMAL | ___ |
| `motor3_pressed.png` → MOTOR3_PRESSED | ___ |

## 2. Attributes on pageMotor_3

**The page:** sta = **image**, pic = **MOTOR3_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b4 b5 b6 b7 b0 b10** (menu plates) | crop image | MOTOR3_NORMAL | MOTOR3_PRESSED | **txt = empty** |
| **t37 t13 t15 n0** (values) | crop image | MOTOR3_NORMAL | n/a | pco = 10433 |
| **t64 t56 t57 t58 t59 t11** (read-outs) | crop image | MOTOR3_NORMAL | n/a | pco = 10433 |
| **t4** (headings) | crop image | MOTOR3_NORMAL | n/a | **txt = empty** |
| **t36 t14 t5 t18 t24 t35 t39 t1 t2 t7 t8 t9** (labels) | crop image | MOTOR3_NORMAL | n/a | **txt = empty** |
| **t10 t6 t3 t0 t51** (panels and dividers) | crop image | MOTOR3_NORMAL | n/a | none |
| **c0 c1** (radios / checkboxes to whiten) | *radio* |  |  | **bco = 65535** (white), so it sits cleanly on its enamel plate |
| **r10 r11 r3 r2 r0 r1** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageMotor_3

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b0, t11) leave clean patina or enamel when hidden.
