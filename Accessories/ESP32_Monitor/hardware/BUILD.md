# Cut-monitor daughter board (stripboard)

A Heltec Wireless Stick Lite V1 on a stripboard daughter board. The board sits in the Nextion's cable:
- the controller's **J21** connects to **H1** with a short lead;
- the Nextion's own cable plugs into **H2**;
- copper strips carry all four Nextion wires straight through;
- the Heltec taps the Teensy's **Tx** line and takes 5 V and GND.

**H3** brings the spare **J20 (Serial 1)** port onto the board for a possible future two-way link. It's deliberately
**not wired** to the Heltec, so the monitor stays listen-only.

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
| W1, W2 | Insulated hook-up wire | Long links on the component side |
| — | 4-wire lead, 4-pin socket each end (~10–15 cm) | J21 → H1. Same pin order at both ends |
| — | M3 pillar + screws | Optional, at the controller's top-right mounting hole |

## Building it

1. **Cut the tracks first (22 cuts):**
   - strips N to AD at column 20, which separates the Heltec's two rows;
   - strips H to K at column 6, so J20's strips stop just past H3;
   - strip AB at column 25, which frees it for the Tx tap.

   Check every cut with a meter.
2. **Fit the low parts first:** R1, D1 (band towards strip N), then links W1 and W2.
3. **Fit the headers and sockets:** H1, H2, H3, JP1, and the two Heltec socket strips at columns 16 and 24, rows N to
   AD.
4. **Fit C1:** + on strip N, − on strip P.
5. **Drill the M3 hole** at column 12, strip I if you're using a pillar, and clear the copper around it.

## Before you plug the Heltec in

The Heltec pin order is taken from Heltec's V1 pin table: down the right-hand row from the USB end it reads 5V,
3V3, GND, 16, 4, 0, 2, 15, 27, 32, 33, **13**, 12, RST. **Check it against the labels printed on your board:**
- **5V must land on strip N,**
- **GND on strip P,**
- **13 on strip Y.**

If your board's labels differ, don't solder yet. Tell me what they show and I'll move D1, C1, W2 and R1 to suit.

**Power checks, with the Heltec out, JP1 fitted, and the controller powered through the lead:**
- strip N should read about 4.7 V (5 V less the diode);
- strip P should read 0 V;
- strip Y should read about 3.3 V (the Tx line idles high through R1), and never 5 V.

## Hooking up

- **J21 → H1:** keep the order. J21's square pad is the supply pin (**V**), and it goes to H1's **V** (strip E).
- **Nextion cable → H2,** the same way round it was on J21.
- **Nothing on H3** for now.
- **If the monitor's page says it's hearing the touchscreen's side of the cable,** your J21 lead's Tx and Rx are the
  other way round from the labels. The simple fix is to move W1's top end from strip B to strip C.
