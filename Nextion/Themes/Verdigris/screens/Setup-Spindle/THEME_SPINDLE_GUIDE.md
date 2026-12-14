# Verdigris & Ivory theme: Spindle preferences (pageSpindle)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `spindle_base.png` → SPINDLE_BASE | ___ |
| `spindle_normal.png` → SPINDLE_NORMAL | ___ |
| `spindle_pressed.png` → SPINDLE_PRESSED | ___ |

## 2. Attributes on pageSpindle

**The page:** sta = **image**, pic = **SPINDLE_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b1 b2 b3 b4 b5 b6 b7 b0 b10** (menu plates) | crop image | SPINDLE_NORMAL | SPINDLE_PRESSED | **txt = empty** |
| **t4 t6 n0** (values) | crop image | SPINDLE_NORMAL | n/a | pco = 10433 |
| **t42 t43 t44 t45** (read-outs) | crop image | SPINDLE_NORMAL | n/a | pco = 10433 |
| **t0** (headings) | crop image | SPINDLE_NORMAL | n/a | **txt = empty** |
| **t14 t5 t18 t39 t40 t41** (labels) | crop image | SPINDLE_NORMAL | n/a | **txt = empty** |
| **t10 t2 t51** (panels and dividers) | crop image | SPINDLE_NORMAL | n/a | none |
| **r12 r13** (radios / checkboxes) | *leave* |  |  | Already white; sits on its enamel plate |

## 3. Code changes on pageSpindle

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Radios and checkboxes sit cleanly on their white enamel plates.
- [ ] Things the page hides (b0) leave clean patina or enamel when hidden.
