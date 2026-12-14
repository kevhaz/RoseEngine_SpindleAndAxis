# Cut-monitor daughter board (stripboard)

A Heltec Wireless Stick Lite V1 on a stripboard daughter board. The board sits in the Nextion's cable:
- the controller's **J21** connects to **H1** with a short lead;
- the Nextion's own cable plugs into **H2**;
- copper strips carry all four Nextion wires straight through;
- the Heltec taps the Teensy's **Tx** line and takes 5 V and GND.

**H3** brings the controller's **J20 (Serial 1)** port onto the board. That's the two-way link that lets the Program
Builder save files straight to the Teensy's microSD card. It runs through **R2** and **R3** to the Heltec's
**GPIO32** and **GPIO33**; the monitor only ever talks on it when you press **Send to rose engine**. The Nextion
side stays listen-only. If you don't want file sending, leave out R2, R3 and W3 to W5; nothing else changes.

![Layout](stripboard.png)

`stripboard.py` draws this layout and checks it electrically. It confirms that:
- every intended connection is made;
- no two circuits are joined;
- every unused Heltec pin stands alone.

Run it after any change.

## Parts

| Ref | Part | Notes |
|---|---|---|
| — | Stripboard, 30 holes × 31 strips (0.1") | Cut from a bigger board; strips run left–right |
| H1, H2, H3 | 4-pin straight male header, 2.54 mm | |
| — | 2 female socket strips, 2.54 mm, as long as the Heltec's headers | For the Heltec, so it lifts out for programming. The layout allows up to 17 pins a side, starting at strip N |
| JP1 | 2-pin male header + jumper cap | Fitted: 5 V from the controller. Removed: Heltec runs from its USB lead only |
| D1 | 1N5819 Schottky diode | Stops the Heltec's USB back-feeding the controller and Nextion |
| C1 | 470 µF 10 V electrolytic (2.5 mm pitch) | Covers the ESP32's Wi-Fi current peaks |
| R1 | 1 kΩ ¼ W resistor | Protects both ends of the Tx tap |
| R2, R3 | 1 kΩ ¼ W resistor | The J20 file link, one per direction |
| W1 to W5 | Insulated hook-up wire | Links on the component side. W3 and W4 run under the Heltec, so keep them flat |
| — | 4-wire lead, 4-pin socket each end (~10–15 cm) | J21 → H1. Same pin order at both ends |
| — | A second 4-wire lead, the same | J20 → H3 |
| — | M3 pillar + screws | Optional, at the controller's top-right mounting hole |

## Building it

1. **Cut the tracks first (22 cuts):**
   - strips N to AD at column 20, which separates the Heltec's two rows;
   - strips H to K at column 6, so J20's strips stop just past H3;
   - strip AB at column 25, which frees it for the Tx tap.

   Check every cut with a meter.
2. **Fit the low parts first:** R1, R2, R3, D1 (band towards strip N), then links W1 to W5.
   - R2 runs from column 5, strip I to strip M; R3 from column 1, strip H to strip L.
   - W3 runs from column 21, strip M to strip W. W4 runs from column 22, strip L to strip X. Lay both flat: the Heltec
     sits over them.
   - W5 runs from column 2, strip J to strip D.
3. **Fit the headers and sockets:** H1, H2, H3, JP1, and the two Heltec socket strips at columns 16 and 24, rows N to
   AD.
4. **Fit C1:** + on strip N, − on strip P.
5. **Drill the M3 hole** at column 12, strip I if you're using a pillar, and clear the copper around it.

## Before you plug the Heltec in

The Heltec pin order is taken from Heltec's V1 pin table: down the right-hand row from the USB end it reads 5V,
3V3, GND, 16, 4, 0, 2, 15, 27, 32, 33, **13**, 12, RST. **Check it against the labels printed on your board:**
- **5V must land on strip N,**
- **GND on strip P,**
- **32 on strip W,**
- **33 on strip X,**
- **13 on strip Y.**

If your board's labels differ, don't solder yet. Tell me what they show and I'll move the parts to suit.

**Power checks, with the Heltec out, JP1 fitted, and the controller powered through the lead:**
- strip N should read about 4.7 V (5 V less the diode);
- strip P should read 0 V;
- strip Y should read about 3.3 V (the Tx line idles high through R1), and never 5 V.

**With the J20 lead fitted as well:**
- strips H and I (J20's Tx and Rx) should both read about 3.3 V, and never 5 V. The Teensy's transmit line idles
  high, and its receive pin has a pull-up.
- strips L and M should read the same through R3 and R2.
- With the controller off, check continuity from strip M to the socket pin for **32**, and from strip L to **33**.

## Hooking up

- **J21 → H1:** keep the order. J21's square pad is the supply pin (**V**), and it goes to H1's **V** (strip E).
- **Nextion cable → H2,** the same way round it was on J21.
- **J20 → H3:** keep the order. J20's square pad is the supply pin (**V**), and it goes to H3's **V** (strip K),
  which isn't connected to anything. If Tx and Rx are swapped relative to the labels, the monitor notices and
  swaps its pins itself.
- **If the monitor's page says it's hearing the touchscreen's side of the cable,** your J21 lead's Tx and Rx are the
  other way round from the labels. The simple fix is to move W1's top end from strip B to strip C.

## Testing the file link

Do this once, with no workpiece and no cutter fitted.

1. **Flash the Teensy** with ELFOS from the `sd-file-receive` branch. Check the touchscreen works exactly as before:
   change a page, jog a motor.
2. **Flash the Heltec** with `ESP32_Monitor`, and open the monitor page on your phone.
3. **Send a test file.** Open the **Program Builder** (link at the bottom of the monitor page), choose **New… →
   Square wave**, and press **Send to rose engine**. It should say it saved **SQUARE.TXT**. The Arduino Serial Monitor
   (115200) also shows `J20 link found` and `Saved SQUARE.TXT`.
4. **Check it arrived.** On the Nextion's **Program** page, open the file list: SQUARE.TXT should be there. Run it in
   the air and watch the preview match.
5. **Replace it.** Press Send again: the builder should ask before replacing the file.
6. **Busy check.** Start a long run from any page (a Rose with several revolutions), then press Send. The builder
   should say a cut is running, and the run should carry on undisturbed. After it finishes, Send works again.
7. **Touchscreen check.** After all that, use the touchscreen for a minute. Every page should respond and update
   normally. That shows the link never takes over the Nextion's port.

If step 3 says the rose engine didn't answer:
- check the J20 lead (H3's V on J20's square pad);
- check strips H/I read about 3.3 V;
- check the Teensy really has the new firmware.

