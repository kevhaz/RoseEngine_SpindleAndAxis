# ELFOS Cut Monitor (ESP32)

Watch a long cut from your phone. A small ESP32 board listens to the screen updates the Teensy sends to the Nextion
and shows them on a web page: the mode (Rose, Index, Greek Key and so on), a progress bar, and **Running /
Finished / Stopped**. It can also buzz your phone when a cut finishes or an E-stop or limit switch stops it.

**Watching is listen-only.** On the Nextion's cable the ESP32 has no transmit pin connected, so it can't disturb the
screen, and **monitoring needs no ELFOS firmware change.**

**Optional: send Program files straight to the SD card.** With a second lead to the controller's **J20** header and
the ELFOS firmware that includes `ElfosFileRx.h`, the Program Builder's **Send to rose engine** button saves a file
on the Teensy's microSD card over Wi-Fi. See [Sending files to the rose engine](#sending-files-to-the-rose-engine).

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

Without the J20 link, you download the file and copy it to the microSD card. With it, **Send to rose engine** saves
it on the card directly.

## Workshop display

`/display` is a full-screen page for a screen by the lathe:
- big-type progress and the time left, with the time the cut should finish;
- a chime when it finishes;
- a flashing red alarm on an E-stop or limit switch.

Open it in any browser, or set up an old single-board computer to show it on an HDMI screen at power-on. See
`tinker/README.md` for the ASUS Tinker Board.

## Sending files to the rose engine

This is the one thing the monitor sends to the controller, and only when you press **Send to rose engine** in the
builder. It needs three things:

1. **Firmware:** ELFOS built with `Teensy/ElfosFileRx.h`. That's on the `sd-file-receive` branch, offered to Ed as a
   pull request. It only listens on Serial1 when the Nextion isn't on Serial1, and it only accepts a file while the
   Teensy is idle, never during a cut.
2. **Wiring:** a 4-wire lead from **J20** to the daughter board's **H3**, with R2, R3 and links W3 to W5 fitted
   (`hardware/BUILD.md`). For a loose-wired test:

   | J20 (Serial 1) | Heltec Wireless Stick Lite V1 |
   |---|---|
   | **Rx** (into the Teensy) | **1 kΩ** to **GPIO32** |
   | **Tx** (out of the Teensy) | **1 kΩ** to **GPIO33** |
   | **GND** | **GND** |
   | V | not connected |

   If J20's Tx and Rx turn out to be the other way round, nothing is harmed: the monitor tries both ways and uses
   the one that answers.

   **With J20 wired but the old firmware still on the Teensy,** Send simply reports that the rose engine didn't
   answer. The monitor only sends a short "are you there?" made of bytes the old firmware ignores. It sends nothing
   else until it gets an answer. At worst, the Teensy's screen updates go to J20 until you next touch the screen.
3. **This sketch,** flashed to the Heltec.

How it works:
- The builder asks the monitor whether the file already exists, and asks you before replacing it.
- It then sends the file. The Teensy checks it with a CRC-32, writes it to a temporary file, reads it back, and only
  then renames it into place. A failed transfer never leaves a half-written file.
- The file then appears in the Program page's file list.

Things it refuses:
- files over 48 KB;
- names that aren't 8.3;
- `.INI` files, so your settings can't be overwritten from Wi-Fi;
- anything while a cut is running.

**Checking it on the bench:** see *Testing the file link* in `hardware/BUILD.md`.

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
through, holds the Heltec, and brings in J20 for sending files. `hardware/stripboard.png` shows the layout.

## Software

1. **Install the board support.** In the Arduino IDE, Boards Manager: install **esp32 by Espressif Systems**. Select
   the board **Heltec Wireless Stick Lite** and the Heltec's USB serial port, then set **Tools → CPU Frequency** to
   **80 MHz**. On the V1 board, other CPU speeds gave garbage in the Serial Monitor and no Wi-Fi; 80 MHz fixed both.
   (Heltec's V1 boards have a 26 MHz crystal rather than the usual 40 MHz, which is probably why.) 80 MHz is plenty
   for the monitor and uses less power.
2. **Add your Wi-Fi details.** Copy `secrets_example.h` to `secrets.h` in the sketch folder and fill in up to two
   networks: `WIFI_SSID` / `WIFI_PASSWORD` is tried first, then `WIFI_SSID_2` / `WIFI_PASSWORD_2` (leave those two
   as `""` if you only have one). Put the network where the rose engine lives first. `secrets.h` is kept out of git.
3. **Upload** `ESP32_Monitor.ino`. The Serial Monitor (115200) prints the address.
4. **Open the page.** On your phone, open **http://elfos-monitor.local/**, or the IP address the Serial Monitor
   showed (some Android phones need the IP). Add it to your home screen for one-tap access.

If neither network answers (12 seconds each), the board starts its own network: **ELFOS-Monitor**, password
**rosette1**. Join that and open **http://192.168.4.1/**. It keeps looking for your networks every 2 minutes while no
phone is connected to it, so a router that's slow to start after a power cut is still found. If a connection drops
for more than 30 seconds, it works through the list again. The Serial Monitor shows each step (`Wi-Fi: trying …`).

## Updating over Wi-Fi

Once the monitor is shut in its box, you can update it without a USB lead.

1. **Once, by USB:** add a password to `secrets.h`, `#define OTA_PASSWORD "something-only-you-know"`, and upload as
   usual. Without a password, updating over Wi-Fi stays switched off.
2. **Each time after that:** in the Arduino IDE choose **Sketch → Export Compiled Binary**. It puts
   **ESP32_Monitor.ino.bin** in the sketch's **build** folder (ignore the `bootloader`, `partitions` and `merged`
   files).
3. On the monitor page, tap **Update the monitor** at the bottom. Log in with user name **elfos** and your
   password, pick the `.bin` file and press **Install**. The monitor restarts in about 15 seconds. The top of the
   update page shows the date and time the running version was compiled, so you can see the new one took.

The new version goes into the spare half of the ESP32's flash and is only switched to once the whole file has
arrived and checks out, so a dropped connection just leaves the old version running. Only the monitor restarts;
the rose engine isn't affected. This needs the board's normal partition layout, which keeps room for two copies of
the program: when you compile, the IDE should say the maximum is **1310720 bytes**, and the sketch must fit in it.

## Phone notifications (optional)

1. Install the free **ntfy** app (iPhone or Android) and subscribe to a topic with a hard-to-guess name, e.g.
   `kev-rose-7f3q`. Anyone who knows the name can read it.
2. Put the same name in `NTFY_TOPIC` in `secrets.h` and upload again.

You'll then get "Rose cut finished" or "Rose stopped at 63 %: E-stop or limit switch" on your phone, even when
you're away from the workshop Wi-Fi. This needs the workshop Wi-Fi to reach the internet.

Notifications are only sent for runs the monitor can follow with a progress bar, when one finishes or is stopped
by the E-stop or a limit switch. To check the set-up without cutting anything, tap **Send a test notification**
at the bottom of the monitor page. If it fails, the page says why (no topic, no internet, ntfy.sh unreachable).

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

`test/link_test.cpp` tests the J20 file link end to end. It runs the firmware's receiver (`Teensy/ElfosFileRx.h`)
against the monitor's sender (`ElfosLink.h`) over a simulated serial line with an in-memory SD card. It checks:
- normal sends, replacing a file, and a 45 KB file;
- refused names and sizes (including `.INI` files);
- a corrupted byte and a transfer cut short (nothing is written);
- line noise and Teensy status text on the line;
- that a ping is made only of bytes older ELFOS firmware ignores;
- no answer while a cut runs, and recovery afterwards;
- a missing card and a failed rename.

```
g++ -std=c++17 -pthread -Itest/link_mock -IESP32_Monitor test/link_test.cpp -o link_test && ./link_test
```

`test/net_test.cpp` checks the Wi-Fi choices (`NetPicker.h`): first network, second network, its own network, finding
a router that comes up later, waiting while a phone is connected, recovering from a drop, and the timer rolling over:

```
g++ -std=c++17 -IESP32_Monitor test/net_test.cpp -o net_test && ./net_test
```

