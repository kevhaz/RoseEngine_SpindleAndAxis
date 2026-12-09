# Verdigris & Ivory theme: Home page (pageSplash)

**No code changes on this page.** Only pictures and attributes. Save As a new name first.

## Files

| File | What it is |
|---|---|
| `home_normal.png` | Page background and the buttons' normal look (Home lit) |
| `home_pressed.png` | The buttons pressed |

Ed's centre pictures (his logos p0/p1 and the rotating pictures p9–p15) are **not touched**. They sit inside the
brass porthole, whose glass is pure black, so a picture on a black background blends straight in.

## 1. Import

Picture panel **+**: add `home_normal.png` and `home_pressed.png`. Note their IDs:

| Picture | ID |
|---|---|
| HOME_NORMAL | ___ |
| HOME_PRESSED | ___ |

## 2. Attributes on pageSplash

**The page** (click an empty area): sta = **image**, pic = **HOME_NORMAL**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b0 b100 b101 b102 b103 b203 b3** (top bar: Home, Main, One, Index, Move, MultiSync, …) | crop image | HOME_NORMAL | HOME_PRESSED | **txt = empty** |
| **b104 b105 b200 b201 b202** (bottom row: Sync, Recip, Rose, Greek Key, Program) | crop image | HOME_NORMAL | HOME_PRESSED | **txt = empty** |
| **t0** (version number, bottom right) | crop image | HOME_NORMAL | n/a | pco = 65468 |

On this page the top-bar buttons are named **b0** (Home) and **b3** (…), not b110 and b2 as on Main.

Leave these as they are:
- **p0, p1, p3, p9–p15:** Ed's pictures. p3 is a full-screen photo that only shows for "Mark II" machines.
- **b204** (Geo), **t1 t2 t3 t13 t20 n0 n1 n2**: these are always hidden when the page opens.

## 3. Check in Debug

- [ ] Home is lit in the top bar, and the other buttons show their icons and darken when pressed.
- [ ] Ed's logo sits inside the porthole with no visible box around it.
- [ ] Leave the page and come back: one of the alternate pictures (p9–p15) appears, also inside the porthole.
- [ ] The version number is readable on its small dark plaque.

If a logo shows a coloured box (its own background isn't black), tell me its colour and I'll match the glass to it.
