# ELFOS Cut Monitor (ESP32)

Watch a long cut from your phone. A small ESP32 board listens to the screen updates the Teensy sends to the Nextion
and shows them on a web page: the mode (Rose, Index, Greek Key and so on), a progress bar, and **Running /
Finished / Stopped**. It can also buzz your phone when a cut finishes or an E-stop or limit switch stops it.

**It's listen-only.** The ESP32 has no transmit pin connected, so it can't send anything to the Teensy or the
Nextion. **No ELFOS firmware change is needed.**

Written for the **Heltec Wireless Stick Lite V1** (HTIT-WSL, micro-USB). Any ESP32 board works if you change the
pin numbers at the top of the sketch.

## What it shows

| Shown | Comes from |
|---|---|
| Mode | The page the Teensy is updating (`pageRose.…`, `pageIndex.…`) |
| Progress % | `jProgress.val`, which ELFOS sends during Multi, Index, Move, Sync, Recip, Greek Key, Program and Rose cuts |
| Finished | Progress reaching 100 %, or the Teensy releasing the Go button (`bt0.val=0`) |
| Stopped | The E-stop / limit warning colour (55715) |

Main and One run continuously with no progress bar, so the monitor shows their mode but not a percentage.

## Program Builder

The monitor also serves the **Program Builder** at `/builder`, with a link at the bottom of the monitor page. It's
a page for drawing Greek keys and building Program files, with a live preview and the firmware's rules checked for
you. It's also a standalone file, `web/builder.html`, that works in any browser without the monitor. See
`web/README.md`.

The monitor stays listen-only. The builder makes a file you download and copy to the microSD card; nothing is sent
to the controller.

## Wiring

The Nextion plugs into the controller board's **J21 "SERIAL 2/3"** header, a 4-pin header near the Teensy's USB
end. Its pins are marked **Tx, Rx, GND** and the 5 V / 3.3 V supply set by the jumper beside it. The monitor
needs just two of those wires. A short Y-lead is the tidy way to share them: one 4-pin socket onto J21, one plug for
the Nextion's cable, and two tails for the ESP32.

| From J21 | To Heltec Wireless Stick Lite V1 |
|---|---|
| **Tx** (Teensy → Nextion) | **GPIO13** |
| **GND** | **GND** |

**Power the ESP32 from its own USB lead (any phone charger) to start with.** The 7" Nextion already draws a good
part of the board's 5 V supply. If you later want it powered from the header, measure that supply first.

**If you pick the wrong signal pin, nothing is harmed:** the page will say it's hearing the touchscreen's side of
the cable. Move the wire to the other signal pin.

## Daughter board

For a permanent install, `hardware/BUILD.md` has a stripboard daughter board. It passes the Nextion's cable
through, holds the Heltec, and brings J20 on board for later. `hardware/stripboard.png` shows the layout.

## Software

1. **Install the board support.** In the Arduino IDE, Boards Manager: install **esp32 by Espressif Systems**. Select
   the board **Heltec Wireless Stick Lite** and the Heltec's USB serial port, then set **Tools → CPU Frequency** to
   **80 MHz**. On the V1 board, other CPU speeds gave garbage in the Serial Monitor and no Wi-Fi; 80 MHz fixed both.
   (Heltec's V1 boards have a 26 MHz crystal rather than the usual 40 MHz, which is probably why.) 80 MHz is plenty
   for the monitor and uses less power.
2. **Add your Wi-Fi details.** Copy `secrets_example.h` to `secrets.h` in the sketch folder and put in your
   workshop Wi-Fi name and password. `secrets.h` is kept out of git.
3. **Upload** `ESP32_Monitor.ino`. The Serial Monitor (115200) prints the address.
4. **Open the page.** On your phone, open **http://elfos-monitor.local/**, or the IP address the Serial Monitor
   showed (some Android phones need the IP). Add it to your home screen for one-tap access.

If the board can't join your Wi-Fi, it starts its own network: **ELFOS-Monitor**, password **rosette1**. Join that
and open **http://192.168.4.1/**.

## Phone notifications (optional)

1. Install the free **ntfy** app (iPhone or Android) and subscribe to a topic with a hard-to-guess name, e.g.
   `kev-rose-7f3q`. Anyone who knows the name can read it.
2. Put the same name in `NTFY_TOPIC` in `secrets.h` and upload again.

You'll then get "Rose cut finished" or "Rose stopped at 63 %: E-stop or limit switch" on your phone, even when
you're away from the workshop Wi-Fi. This needs the workshop Wi-Fi to reach the internet.

## Testing

`test/host_test.cpp` tests the decoder on a PC against recorded-style ELFOS traffic:
- a full Rose cut;
- a Move run ended early;
- an E-stop mid-run and the restart after it;
- the wrong wire;
- garbage and over-long data;
- a stalled run.

```
cd test
g++ -std=c++17 -I../ESP32_Monitor host_test.cpp -o host_test && ./host_test
```
