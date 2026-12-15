# Verdigris & Ivory theme: Limits (pageLimits)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `limits_base.png` → LIMITS_BASE | ___ |
| `limits_normal.png` → LIMITS_NORMAL | ___ |
| `limits_pressed.png` → LIMITS_PRESSED | ___ |

## 2. Attributes on pageLimits

**The page:** sta = **image**, pic = **LIMITS_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b7 b6 b5 b4 b0 b10** (menu plates) | crop image | LIMITS_NORMAL | LIMITS_PRESSED | **txt = empty** |
| **n0 n1 n2 n3 n4 n5 n6 n7 n8** (values) | crop image | LIMITS_NORMAL | n/a | pco = 10433 |
| **t5 t4 t3 t2 t1 t0 t13 t6 t7** (read-outs) | crop image | LIMITS_NORMAL | n/a | pco = 10433 |
| **t42 t44 t58 t11 t17** (headings) | crop image | LIMITS_NORMAL | n/a | **txt = empty** |
| **t14 t15 t9 t46 t48 t55 t8** (labels) | crop image | LIMITS_NORMAL | n/a | **txt = empty** |
| **t10 t16 t51** (panels and dividers) | crop image | LIMITS_NORMAL | n/a | none |
| **c0 c1 c2 c3** (radios / checkboxes to whiten) | *radio* |  |  | **bco = 65535** (white), so it sits cleanly on its enamel plate |
| **r0 r1** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageLimits

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

The firmware writes these colours to this page: `bt1.bco`. The Nextion rejects a `bco` write to a picture-backed component at run time (it has no effect); the E-stop grey-out of the big buttons needs the separate glyph-tint firmware change.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b0, n7, n8, t6, t7, t8) leave clean patina or enamel when hidden.
