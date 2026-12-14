#!/bin/bash
# setup-kiosk.sh - turn an ASUS Tinker Board running Armbian (Debian 13, Minimal) into the ELFOS workshop display.
#
# After this, the board boots straight into a full-screen browser showing the cut monitor's /display page on the
# HDMI screen. No desktop, no login prompt, no mouse pointer.
#
# Run once, as root:   sudo bash setup-kiosk.sh [display-address]
# The address defaults to http://elfos-monitor.local/display. If the monitor runs its own Wi-Fi network instead of
# joining yours, use http://192.168.4.1/display.
#
# To change the address later: edit /etc/elfos-display-url and reboot.
# To get a normal login back: press Ctrl+Alt+F2 for a text console (log in with your own user), or SSH in.
set -euo pipefail

URL="${1:-http://elfos-monitor.local/display}"
KIOSK_USER=kiosk

if [ "$(id -u)" != 0 ]; then
  echo "Please run with sudo:  sudo bash $0 [address]" >&2
  exit 1
fi

echo "==> Installing the kiosk software (this takes a few minutes)"
apt-get update
apt-get install -y --no-install-recommends \
  cage chromium chromium-sandbox \
  libgl1-mesa-dri libegl1 fonts-dejavu-core \
  avahi-daemon libnss-mdns \
  alsa-utils

echo "==> Creating the '$KIOSK_USER' user that runs the display"
if ! id "$KIOSK_USER" >/dev/null 2>&1; then
  useradd --create-home --shell /bin/bash "$KIOSK_USER"
  passwd --lock "$KIOSK_USER" >/dev/null   # no password: it can only be used by the auto-login below
fi
for g in video audio input render; do
  getent group "$g" >/dev/null && usermod -aG "$g" "$KIOSK_USER"
done

echo "$URL" > /etc/elfos-display-url

echo "==> Writing the kiosk launcher"
cat > /usr/local/bin/elfos-kiosk <<'EOF'
#!/bin/sh
# Starts the browser full screen on the HDMI output, and restarts it if it ever closes.
URL="$(cat /etc/elfos-display-url 2>/dev/null || echo http://elfos-monitor.local/display)"
while true; do
  cage -s -- chromium \
    --kiosk "$URL" \
    --ozone-platform=wayland \
    --noerrdialogs --disable-infobars --no-first-run \
    --disable-session-crashed-bubble --disable-features=Translate \
    --password-store=basic \
    --autoplay-policy=no-user-gesture-required \
    --check-for-update-interval=31536000 \
    --disk-cache-dir=/tmp/elfos-kiosk-cache
  sleep 3
done
EOF
chmod 755 /usr/local/bin/elfos-kiosk

# Start the kiosk when the kiosk user is logged in on the first console (and only there, so SSH logins are normal).
PROFILE="/home/$KIOSK_USER/.bash_profile"
cat > "$PROFILE" <<'EOF'
if [ "$(tty)" = "/dev/tty1" ]; then
  exec /usr/local/bin/elfos-kiosk
fi
EOF
chown "$KIOSK_USER:$KIOSK_USER" "$PROFILE"

echo "==> Logging the kiosk user in automatically on the HDMI console"
mkdir -p /etc/systemd/system/getty@tty1.service.d
cat > /etc/systemd/system/getty@tty1.service.d/autologin.conf <<EOF
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin $KIOSK_USER --noclear %I \$TERM
EOF

echo "==> Sending sound to the HDMI screen (for the finish chime and the stop alarm)"
HDMI_CARD="$(aplay -l 2>/dev/null | awk -F'[ :]' '/^card [0-9]+:/ && tolower($0) ~ /hdmi/ {print $2; exit}')"
if [ -n "$HDMI_CARD" ]; then
  cat > /etc/asound.conf <<EOF
defaults.pcm.card $HDMI_CARD
defaults.ctl.card $HDMI_CARD
EOF
  echo "    HDMI sound is card $HDMI_CARD"
else
  echo "    No HDMI sound card found yet. The display works without it; see the README to set it up later."
fi

echo "==> Keeping the screen on"
if [ -f /boot/armbianEnv.txt ]; then
  if grep -q '^extraargs=' /boot/armbianEnv.txt; then
    grep -q 'consoleblank=0' /boot/armbianEnv.txt || sed -i 's/^extraargs=\(.*\)$/extraargs=\1 consoleblank=0/' /boot/armbianEnv.txt
  else
    echo 'extraargs=consoleblank=0' >> /boot/armbianEnv.txt
  fi
fi

systemctl daemon-reload
systemctl enable avahi-daemon >/dev/null 2>&1 || true

echo
echo "Done. The display will show: $URL"
echo "Reboot to start it:  sudo reboot"
