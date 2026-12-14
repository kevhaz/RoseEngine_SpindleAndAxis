# Verdigris & Ivory theme: Settings file (Ini) (pageIni)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `ini_base.png` → INI_BASE | ___ |
| `ini_normal.png` → INI_NORMAL | ___ |
| `ini_pressed.png` → INI_PRESSED | ___ |

## 2. Attributes on pageIni

**The page:** sta = **image**, pic = **INI_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b8 b13 b3 b1 b2 b4 b5 b9** (navigation plates) | crop image | INI_NORMAL | INI_PRESSED | **txt = empty** |
| **bt0 bt1** (toggles) | crop image | INI_NORMAL | INI_PRESSED | **txt = empty** |
| **b10 b11 b12 b6 b7 b14 b15 b16 b17 b18 b19 b20** (buttons) | crop image | INI_NORMAL | INI_PRESSED | **txt = empty** |
| **tFileName** (values) | crop image | INI_NORMAL | n/a | pco = 10433 |
| **t11 t12 t13** (read-outs) | crop image | INI_NORMAL | n/a | pco = 10433 |
| **t0 t5 t6 t7** (labels) | crop image | INI_NORMAL | n/a | **txt = empty** |
| **t2** (panels and dividers) | crop image | INI_NORMAL | n/a | none |
| **g0 t1 t3** | *leave* | | | Pictures, and parts the page keeps hidden, keep their own look |

## 3. Code changes on pageIni

None: nothing on this page changes a themed component's background colour.

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Things the page hides (g0, t1, t2, t3) leave clean patina or enamel when hidden.
