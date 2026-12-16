// Copy this file to secrets.h (same folder) and fill in your details. secrets.h is not committed to git.
#pragma once
// The monitor tries the first network, then the second (leave the second as "" if you only have one). If neither
// answers it makes its own network, ELFOS-Monitor, and keeps looking for yours every 2 minutes.
#define WIFI_SSID "your-shed-wifi"
#define WIFI_PASSWORD "your-shed-password"
#define WIFI_SSID_2 "your-house-wifi"
#define WIFI_PASSWORD_2 "your-house-password"
// ntfy topic for phone notifications: install the free ntfy app, subscribe to a hard-to-guess topic name
// (anyone who knows the name can read it), and put the same name here. Leave "" for no notifications.
#define NTFY_TOPIC ""
// Password for updating the monitor over Wi-Fi (the "Update the monitor" link on its page; user name "elfos").
// Leave "" to keep updating over Wi-Fi switched off.
#define OTA_PASSWORD ""
