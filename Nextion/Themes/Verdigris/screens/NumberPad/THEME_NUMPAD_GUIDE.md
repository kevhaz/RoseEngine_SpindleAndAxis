# Verdigris & Ivory theme: Number pad (pageNumberPad), new layout

**Save As a new name first.** This page needs **no Teensy changes**: the firmware never touches it.

The new layout:
- a wide read-out across the top, with a **Delete** key to its right;
- the 3 × 4 keypad;
- **Cancel** and **OK** stacked on the right.

Tapping the read-out still deletes the last character, exactly as before. The new Delete key simply does the same thing.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `numpad_base.png` → NUMPAD_BASE | ___ |
| `numpad_normal.png` → NUMPAD_NORMAL | ___ |
| `numpad_pressed.png` → NUMPAD_PRESSED | ___ |

## 2. Make a big font for the read-out (optional, recommended)

**Tools > Font Generator:**
- Font: **Oswald Medium** (install `Oswald-Medium.ttf` from ELFOS-Fonts.zip first)
- Height: **48**
- Encoding: **iso-8859-1**
- Name: **Osw48**

Generate it and add it to the project. If you'd rather not, Ed's key font (font 12) also works in the read-out.

## 3. Move and resize the existing components

Type these into each component's **x, y, w, h** attributes.

| Component | What | x | y | w | h |
|---|---|---|---|---|---|
| **t0** | read-out | 40 | 20 | 560 | 80 |
| **b1** | 1 | 40 | 115 | 170 | 80 |
| **b2** | 2 | 225 | 115 | 170 | 80 |
| **b3** | 3 | 410 | 115 | 170 | 80 |
| **b4** | 4 | 40 | 205 | 170 | 80 |
| **b5** | 5 | 225 | 205 | 170 | 80 |
| **b6** | 6 | 410 | 205 | 170 | 80 |
| **b7** | 7 | 40 | 295 | 170 | 80 |
| **b8** | 8 | 225 | 295 | 170 | 80 |
| **b9** | 9 | 410 | 295 | 170 | 80 |
| **b13** | − (minus) | 40 | 385 | 170 | 80 |
| **b0** | 0 | 225 | 385 | 170 | 80 |
| **b12** | . (point) | 410 | 385 | 170 | 80 |
| **b10** | Cancel (Ed's "Esc") | 615 | 115 | 145 | 170 |
| **b11** | OK | 615 | 295 | 145 | 170 |

Leave **n0** and **n1** where they are. They're Ed's hidden debug numbers and the page hides them as it opens.

## 4. Add the Delete key

1. **Toolbox > Button.** Set **objname** = **bDel**, and x = **615**, y = **20**, w = **145**, h = **80**.
2. In its **Touch Release Event**, type one line:
   ```
   click t0,0
   ```
   That "presses" the read-out, so Delete runs Ed's own delete code (`t0.txt=t0.txt-1`). The two can never behave
   differently.

## 5. Attributes

**The page:** sta = **image**, pic = **NUMPAD_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b0–b9, b12, b13, b10, b11, bDel** | crop image | NUMPAD_NORMAL | NUMPAD_PRESSED | **txt = empty**. The labels are in the pictures. |
| **t0** | crop image | NUMPAD_NORMAL | n/a | pco = **10433**, font = **Osw48** (or 12), xcen = Center, ycen = Center. **Keep txt empty.** |

The code is unchanged. The minus and point keys still hide themselves when a value can't be negative or fractional,
and an empty brass socket shows in their place.

## 6. Check in Debug

- [ ] The keys show their pressed state and type digits into the read-out.
- [ ] **Delete** removes the last character; tapping the read-out still does too.
- [ ] **Cancel** returns without changing anything; **OK** saves, as before.
- [ ] Open the pad from a page that needs a whole number: the − and . keys become empty sockets.
- [ ] Long values (up to 10 characters) fit in the read-out.
