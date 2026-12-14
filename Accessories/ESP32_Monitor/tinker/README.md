# Workshop display on an ASUS Tinker Board

A screen by the lathe that shows the cut from across the workshop:
- the mode and a big percentage, with a progress bar;
- the **time left** and when the cut should finish;
- **Finished**, with a chime;
- **Stopped** (E-stop or a limit switch), with a flashing red screen and an alarm sound. The alarm repeats every
  minute for ten minutes.

The page itself lives on the cut monitor (`http://elfos-monitor.local/display`), so any browser can show it. The
Tinker Board just runs it full screen on an HDMI monitor or TV, starting by itself at power-on.

The screen goes grey within 5 seconds if the monitor can't be reached, so an old number is never mistaken for live
progress. It dims after half an hour with nothing happening.

## What you need

- The Tinker Board, its 5 V power supply (a good 2.5 A+ one: the board is fussy about power), and a microSD card
  (8 GB or more).
- An HDMI monitor or TV.
- A USB keyboard for the first setup only.
- The cut monitor (ESP32) working on your Wi-Fi.

## 1. Flash Armbian

1. Download **Armbian Minimal for Tinker Board, Debian 13** from armbian.com (search the board catalogue for
   "Tinker Board").
   - Use the **Debian 13 Minimal** image, **not the Ubuntu one**. Ubuntu only offers Chromium as a snap, which doesn't
     suit a kiosk.
2. Write it to the microSD card with balenaEtcher or Raspberry Pi Imager ("Use custom").
3. Put the card in the Tinker Board, connect the HDMI screen and keyboard (and Ethernet, if you can, for the first
   boot), and power it on.

## 2. First boot

Armbian asks you to:
- set a root password;
- create your own user;
- choose your time zone (Australia/Sydney), so the display's clock and "done about" times are right.

If it isn't on Ethernet, join your Wi-Fi with `sudo nmtui` → *Activate a connection*.

Give it a name you'll recognise: `sudo hostnamectl set-hostname tinker-display`.

## 3. Install the kiosk

Copy `setup-kiosk.sh` onto the board (a USB stick, or `scp` from your Mac), then:

```
sudo bash setup-kiosk.sh
sudo reboot
```

After the reboot it goes straight into the display.

**If the monitor runs its own Wi-Fi** (ELFOS-Monitor) rather than joining yours, connect the Tinker Board to that
network and give the address instead:

```
sudo bash setup-kiosk.sh http://192.168.4.1/display
```

## Living with it

- **Changing the address:** edit `/etc/elfos-display-url`, then reboot.
- **Getting to a command line:**
  - SSH in: `ssh you@tinker-display.local`;
  - or plug in a keyboard and press **Ctrl+Alt+F2** for a login prompt (**Ctrl+Alt+F1** goes back to the display).
- **Sound:** the setup sends sound to the HDMI screen if it finds it.
  - If you hear nothing, run `aplay -l` to see the sound cards.
  - Put the HDMI card's number in `/etc/asound.conf` (two lines: `defaults.pcm.card N` and
    `defaults.ctl.card N`), then reboot.
  - Many TVs need their own volume turned up.
- **Turning it off:** it's fine to just switch off the power when it's showing the display. Very occasionally an SD
  card can be damaged that way. If you'd rather avoid it, SSH in and run `sudo poweroff` first.
- **If the browser ever closes,** it restarts by itself within a few seconds.
