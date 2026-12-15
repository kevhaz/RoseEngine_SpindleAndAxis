# Verdigris & Ivory theme: EEPROM table (pageEEPROM)

For Ed's `RE314.HMI` (ELFOS v314). Work in your themed copy, e.g. `RE314_Verdigris.HMI`.

## 1. Import the pictures

| Picture | ID |
|---|---|
| `eeprom_base.png` → EEPROM_BASE | ___ |
| `eeprom_normal.png` → EEPROM_NORMAL | ___ |
| `eeprom_pressed.png` → EEPROM_PRESSED | ___ |

## 2. Attributes on pageEEPROM

**The page:** sta = **image**, pic = **EEPROM_BASE**.

| Components | sta | picc | picc2 | Other changes |
|---|---|---|---|---|
| **b10 b0** (menu plates) | crop image | EEPROM_NORMAL | EEPROM_PRESSED | **txt = empty** |
| **b1** (buttons) | crop image | EEPROM_NORMAL | EEPROM_PRESSED | **txt = empty** |
| **t200 t202 t204 t207 t209 t211 t407 t409 t411 t607 t609 t611 t807 t809 t811 t213 t215 t217 t417 t617 t817 t216 t218 t219** (values) | crop image | EEPROM_NORMAL | n/a | pco = 10433 |
| **t303 t300 t301 t302 t305 t306 t304 t307 t308 t309 t310 t311 t312 t506 t507 t508 t509 t510 t511 t512 t706 t707 t708 t709 t710 t711 t712 t906 t907 t908 t909 t910 t911 t912 t313 t314 t315 t317 t517 t717 t917 t316 t318 t319** (read-outs) | crop image | EEPROM_NORMAL | n/a | pco = 10433 |
| **tPageName t9** (headings) | crop image | EEPROM_NORMAL | n/a | pco = 10433. Keep txt. |
| **tNextion tTeensy t10 t11** (headings) | crop image | EEPROM_NORMAL | n/a | **txt = empty** |
| **t113 t114** (labels) | crop image | EEPROM_NORMAL | n/a | **txt = empty** |
| **t103 t203 t100 t101 t102 t105 t205 t106 t206 t104 t107 t108 t208 t109 t110 t210 t111 t112 t212 t406 t410 t412 t606 t610 t612 t806 t810 t812 t115 t117 t116 t4 t118 t119** (labels set by the code) | crop image | EEPROM_NORMAL | n/a | pco = **63153**. Keep txt and font (the code sets it). |
| **t3 t2 t0 t1 t201 t408 t608 t808 t36 t214** (panels and dividers) | crop image | EEPROM_NORMAL | n/a | none |

## 3. Code changes on pageEEPROM

Background colours used as signals become text colours.

| Change | To | Where |
|---|---|---|
| `b0.bco=9563` | **delete the line** (its label is in the picture, and a picture button has no bco) | b1 Touch Release |
| `b0.bco=63680` | **delete the line** (its label is in the picture, and a picture button has no bco) | b1 Touch Press |
| `b1.bco=9563` | **delete the line** (its label is in the picture, and a picture button has no bco) | b0 Touch Release |
| `b1.bco=63680` | **delete the line** (its label is in the picture, and a picture button has no bco) | b0 Touch Press |

## 4. Teensy firmware

No firmware changes needed for this page.

## 5. Check in Debug

- [ ] Every button shows its plate; pressing one shows the pressed plate.
- [ ] Values show on ivory, read-outs on smoked parchment; nothing has a leftover coloured box.
- [ ] Things the page hides (b0, b1, t0, t10, t106, t107, t108, t109, t11, t110, t111, t112…) leave clean patina or enamel when hidden.
