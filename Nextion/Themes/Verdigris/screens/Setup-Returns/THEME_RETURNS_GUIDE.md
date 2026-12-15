# Verdigris & Ivory theme: Returns (pageReturns)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `returns_base.png` → RETURNS_BASE | ___ |
| `returns_normal.png` → RETURNS_NORMAL | ___ |
| `returns_pressed.png` → RETURNS_PRESSED | ___ |

## 2. Attributes on pageReturns

**The page:** sta = **image**, pic = **RETURNS_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b7 b6 b5 b4 b0 b10** (menu plates) | crop image | RETURNS_NORMAL | RETURNS_PRESSED | **txt = empty** |
| **n0 n1 n2 n3 n6 n7 n4 n5 n8 n9** (values) | crop image | RETURNS_NORMAL | n/a | pco = 10433 |
| **t0 t1 t2 t3 t7 t8 t9 t10 t15 t16** (read-outs) | crop image | RETURNS_NORMAL | n/a | pco = 10433 |
| **t4 t57 t13 t58 t12 t6** (headings) | crop image | RETURNS_NORMAL | n/a | **txt = empty** |
| **t59 t60 t61 t62 t11 t14** (labels) | crop image | RETURNS_NORMAL | n/a | **txt = empty** |
| **t5 t51 t100** (panels and dividers) | crop image | RETURNS_NORMAL | n/a | none |

## 3. Code changes on pageReturns

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

The firmware writes these colours to this page: `bt1.bco`. The Nextion rejects a `bco` write to a picture-backed component at run time (it has no effect); the E-stop grey-out of the big buttons needs the separate glyph-tint firmware change.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Things the page hides (b0, n8, n9, t15, t16, t6) leave clean patina or enamel when hidden.
