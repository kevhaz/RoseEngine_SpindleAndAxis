// ELFOS Cut Monitor - ESP32 (Heltec Wireless Stick Lite V1, or any ESP32 board)
//
// Listens to the Teensy -> Nextion serial line on the controller board's Nextion header and shows the running
// cut on a web page: mode, progress, and Finished / Stopped. Optionally sends a phone notification through
// ntfy (https://ntfy.sh) when a cut finishes or an E-stop / limit stops it.
//
// On the Nextion header the monitor only LISTENS: no TX pin is configured there, so it can't disturb the screen.
// It also has a two-way link on J20 (the Teensy's Serial1), used for one thing: saving a Program file from the
// builder page to the Teensy's microSD card, when you press Send. That needs the ELFOS firmware with
// ElfosFileRx.h; the Teensy only accepts files while it's idle.
//
// Arduino IDE: Boards Manager "esp32" by Espressif; board "Heltec Wireless Stick Lite", Tools > CPU Frequency 80 MHz.
// On the V1 (26 MHz crystal) other CPU speeds give garbage on the Serial Monitor and no Wi-Fi.
// Copy secrets_example.h to secrets.h and fill in your Wi-Fi details first.

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include "NextionTap.h"
#if __has_include("secrets.h")
#include "secrets.h"     // WIFI_SSID, WIFI_PASSWORD, NTFY_TOPIC ("" = no notifications)
#else
#warning "No secrets.h: using secrets_example.h, so the monitor starts its own ELFOS-Monitor network"
#include "secrets_example.h"
#endif
#ifndef OTA_PASSWORD      // older secrets.h files: updating over Wi-Fi stays off until a password is added
#define OTA_PASSWORD ""
#endif
#ifndef WIFI_SSID_2       // older secrets.h files have only one network
#define WIFI_SSID_2 ""
#define WIFI_PASSWORD_2 ""
#endif
#include "page.h"        // the web page (HTML in a string)
#include "builder_page.h" // the Program Builder, gzipped (made by web/build.py)
#include "display_page.h" // the workshop display, gzipped (made by web/build.py)
#include "ElfosLink.h"    // the J20 file link to the Teensy
#include "NetPicker.h"    // which Wi-Fi network to use
#include "update_page.h"  // the "Update monitor" page
#include <Update.h>

// ---- pins (Heltec Wireless Stick Lite V1) ----
// GPIO13 is free on the V1 (the LoRa radio uses 5, 14, 18, 19, 26, 27) and is not a start-up strapping pin.
const int PIN_TAP_RX = 13;     // <- Teensy TX on the Nextion header (via the Y lead)
const int PIN_LED = 25;        // white LED on the Heltec board: flickers as commands arrive
const uint32_t TAP_BAUD = 921600;   // ELFOS runs the Nextion link at 921600
// J20 file link: GPIO32 and 33 are free on the V1 and aren't strapping pins. Which one is TX depends on how the
// J20 lead is wired; the sketch tries both and remembers the one that works (each has a 1 k resistor, so the
// wrong way round is harmless).
const int PIN_LINK_A = 32, PIN_LINK_B = 33;

HardwareSerial Tap(1);
HardwareSerial LinkPort(2);
ElfosLink teensyLink(LinkPort);
int linkWay = 0;   // 0 = not found yet, 1 = TX on A, 2 = TX on B
elfos::Tap tap;
WebServer server(80);

// Send a phone notification through ntfy. Returns what happened, in words, for the Serial Monitor and the
// test button ("sent" when ntfy accepted it).
static String notify(const char *title, const char *msg, const char *tags) {
  String result;
  if (strlen(NTFY_TOPIC) == 0) result = "no NTFY_TOPIC in secrets.h";
  else if (WiFi.status() != WL_CONNECTED) result = "not on a Wi-Fi network with internet (only the monitor's own network)";
  else {
    WiFiClientSecure tls;
    tls.setInsecure();   // ntfy.sh over HTTPS without pinning its certificate; the message is not sensitive
    HTTPClient http;
    http.setTimeout(8000);
    String url = String("https://ntfy.sh/") + NTFY_TOPIC;
    if (!http.begin(tls, url)) result = "couldn't start the connection to ntfy.sh";
    else {
      http.addHeader("Title", title);
      http.addHeader("Tags", tags);
      int code = http.POST((uint8_t *)msg, strlen(msg));
      if (code == 200) result = "sent";
      else if (code > 0) result = "ntfy.sh answered " + String(code);
      else result = "couldn't reach ntfy.sh (" + http.errorToString(code) + ")";
      http.end();
    }
  }
  Serial.printf("Notification \"%s\": %s\n", title, result.c_str());
  return result;
}

// The "Send a test notification" link on the monitor page.
static void handleTestNotify() {
  String r = notify("ELFOS: test", "Test notification from the rose engine monitor", "bell");
  server.send(200, "text/plain", r == "sent" ? String("Sent. It should appear on your phone within a few seconds.")
                                             : "Not sent: " + r + ".");
}

static void handleStatus() {
  const elfos::Status &s = tap.st;
  uint32_t now = millis();
  char json[512];
  snprintf(json, sizeof(json),
           "{\"mode\":\"%s\",\"page\":\"%s\",\"state\":\"%s\",\"progress\":%d,"
           "\"sinceProgress\":%lu,\"sinceCommand\":%lu,\"commands\":%lu,\"alarm\":\"%s\","
           "\"wrongWire\":%s,\"uptime\":%lu,\"rssi\":%d,\"elapsed\":%lu,\"eta\":%ld}",
           elfos::modeName(s.page), s.page, elfos::stateName(s.state), s.progress,
           s.lastProgressMs ? (unsigned long)((now - s.lastProgressMs) / 1000) : 0UL,
           s.lastCommandMs ? (unsigned long)((now - s.lastCommandMs) / 1000) : 0UL,
           (unsigned long)s.commands, s.alarmText, tap.wrongWire() ? "true" : "false",
           (unsigned long)(now / 1000), WiFi.RSSI(), (unsigned long)tap.elapsedSeconds(now), tap.etaSeconds(now));
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", json);
}

// ---- J20 file link -------------------------------------------------------------------------------------------
// Nothing is sent on J20 until someone asks (the Teensy decides at power-up whether a Nextion is on Serial1, and
// must not hear anything during that moment).
static void linkPins(int way) {
  LinkPort.end();
  if (way == 1) LinkPort.begin(TAP_BAUD, SERIAL_8N1, PIN_LINK_B, PIN_LINK_A);   // rx, tx
  else LinkPort.begin(TAP_BAUD, SERIAL_8N1, PIN_LINK_A, PIN_LINK_B);
  LinkPort.setTimeout(10);
}

static bool linkReady(String &err) {
  if (linkWay) {
    if (teensyLink.ping(err)) return true;
  }
  for (int way = 1; way <= 2; way++) {
    linkPins(way);
    if (teensyLink.ping(err)) {
      linkWay = way;
      Serial.printf("J20 link found (TX on GPIO%d)\n", way == 1 ? PIN_LINK_A : PIN_LINK_B);
      return true;
    }
  }
  linkWay = 0;
  return false;
}

static void sendJson(int code, const String &json) {
  server.sendHeader("Cache-Control", "no-store");
  server.send(code, "application/json", json);
}

static String jsonErr(const String &e) {
  String safe = e;
  safe.replace("\\", "/");
  safe.replace("\"", "'");
  return String("{\"ok\":false,\"error\":\"") + safe + "\"}";
}

static bool refuseIfRunning() {
  if (tap.st.state == elfos::RunState::Running) {
    sendJson(409, jsonErr("busy"));
    return true;
  }
  return false;
}

static void handleLink() {
  if (refuseIfRunning()) return;
  String err;
  if (!linkReady(err)) return sendJson(503, jsonErr(err));
  sendJson(200, "{\"ok\":true}");
}

static void handleExists() {
  if (refuseIfRunning()) return;
  String name = server.arg("name"), err;
  long size = 0;
  if (!linkReady(err)) return sendJson(503, jsonErr(err));
  int r = teensyLink.exists(name.c_str(), size, err);
  if (r < 0) return sendJson(502, jsonErr(err));
  sendJson(200, String("{\"ok\":true,\"exists\":") + (r ? "true" : "false") + ",\"size\":" + size + "}");
}

static void handleSend() {
  if (refuseIfRunning()) return;
  String name = server.arg("name"), err;
  const String &body = server.arg("plain");
  if (!body.length()) return sendJson(400, jsonErr("empty"));
  if (!linkReady(err)) return sendJson(503, jsonErr(err));
  if (!teensyLink.send(name.c_str(), (const uint8_t *)body.c_str(), body.length(), err)) return sendJson(502, jsonErr(err));
  Serial.printf("Saved %s (%u bytes) to the SD card\n", name.c_str(), body.length());
  sendJson(200, String("{\"ok\":true,\"size\":") + body.length() + "}");
}

// The Program Builder: one gzipped page. Every browser in use understands gzip. The ETag lets a phone that
// already has this version skip the download.
static void sendGz(const uint8_t *gz, size_t len, const char *etag) {
  if (server.header("If-None-Match") == etag) {
    server.send(304);
    return;
  }
  server.sendHeader("Content-Encoding", "gzip");
  server.sendHeader("ETag", etag);
  server.sendHeader("Cache-Control", "no-cache");   // always check the ETag, so a re-flash shows at once
  server.send_P(200, "text/html", (const char*)gz, len);
}
void handleBuilder() { sendGz(BUILDER_GZ, BUILDER_GZ_LEN, BUILDER_ETAG); }
void handleDisplay() { sendGz(DISPLAY_GZ, DISPLAY_GZ_LEN, DISPLAY_ETAG); }

// ---- Updating the monitor over Wi-Fi -------------------------------------------------------------------------
// /update asks for the password (user name "elfos", password OTA_PASSWORD from secrets.h), then takes the .bin file
// from Arduino's "Export Compiled Binary". It is written to the spare half of the flash; only when the whole file
// has arrived and checks out does the ESP32 switch to it and restart. Anything less leaves the old version running.
static const char *OTA_USER = "elfos";
static const char *BUILD_STAMP = __DATE__ " " __TIME__;
static bool otaAllowed = false;    // this upload passed the password check
static String otaError;
static uint32_t restartAt = 0;     // millis() when to restart after a good update (0 = not pending)

static bool otaAuth() {
  if (strlen(OTA_PASSWORD) == 0) {
    server.send(403, "text/plain",
                "Updating over Wi-Fi is off: add #define OTA_PASSWORD \"...\" to secrets.h and upload once by USB.");
    return false;
  }
  if (!server.authenticate(OTA_USER, OTA_PASSWORD)) {
    server.requestAuthentication(BASIC_AUTH, "ELFOS monitor update");
    return false;
  }
  return true;
}

static void handleUpdatePage() {
  if (!otaAuth()) return;
  String html = UPDATE_HTML;
  html.replace("%BUILD%", BUILD_STAMP);
  server.send(200, "text/html", html);
}

// Called for each piece of the uploaded file, before handleUpdateDone.
static void handleUpdateUpload() {
  HTTPUpload &up = server.upload();
  if (up.status == UPLOAD_FILE_START) {
    otaError = "";
    otaAllowed = strlen(OTA_PASSWORD) && server.authenticate(OTA_USER, OTA_PASSWORD);
    if (!otaAllowed) { otaError = "wrong password"; return; }
    Serial.printf("Update: receiving %s\n", up.filename.c_str());
    if (!Update.begin(UPDATE_SIZE_UNKNOWN, U_FLASH)) otaError = Update.errorString();
  } else if (!otaAllowed || otaError.length()) {
    if (up.status == UPLOAD_FILE_ABORTED || up.status == UPLOAD_FILE_END) Update.abort();
    return;
  } else if (up.status == UPLOAD_FILE_WRITE) {
    if (Update.write(up.buf, up.currentSize) != up.currentSize) { otaError = Update.errorString(); Update.abort(); }
  } else if (up.status == UPLOAD_FILE_END) {
    if (!Update.end(true)) otaError = Update.errorString();
    else Serial.printf("Update: %u bytes written, restarting\n", up.totalSize);
  } else if (up.status == UPLOAD_FILE_ABORTED) {
    Update.abort();
    otaError = "upload interrupted";
  }
}

static void handleUpdateDone() {
  bool allowed = otaAllowed;
  otaAllowed = false;   // each upload is checked afresh
  if (!allowed) {
    server.requestAuthentication(BASIC_AUTH, "ELFOS monitor update");
    return;
  }
  if (otaError.length() || !Update.isFinished()) {
    Serial.printf("Update failed: %s\n", otaError.length() ? otaError.c_str() : "incomplete file");
    server.send(500, "text/plain", otaError.length() ? otaError : String("incomplete file"));
    return;
  }
  server.sendHeader("Connection", "close");
  server.send(200, "text/plain", "ok");
  restartAt = millis() + 1500;   // give the reply time to reach the browser
}

// ---- Wi-Fi ---------------------------------------------------------------------------------------------------
struct WifiNet { const char *ssid, *pass; };
static const WifiNet ALL_NETS[] = {{WIFI_SSID, WIFI_PASSWORD}, {WIFI_SSID_2, WIFI_PASSWORD_2}};
static WifiNet nets[2];
static int netCount = 0;
static NetPicker *picker = nullptr;
static bool wasOnline = false;

// Why the last attempt failed, in words, for the Serial Monitor.
static const char *dropReason(int r) {
  switch (r) {
    case 2: return "authentication expired";
    case 15: return "4-way handshake timeout: usually a wrong password";
    case 200: return "beacon timeout: signal too weak";
    case 201: return "network not found on 2.4 GHz (out of range, hidden, or 5 GHz only)";
    case 202: return "authentication failed: wrong password or unsupported security (e.g. WPA3 only)";
    case 203: return "association failed";
    case 204: return "handshake timeout: usually a wrong password";
    case 205: return "connection failed";
    default: return "see the ESP32 wifi_err_reason_t list";
  }
}

// List the networks the ESP32 itself can hear, so a missing or weak one shows up straight away.
static void listNetworks() {
  WiFi.mode(WIFI_STA);
  int n = WiFi.scanNetworks();
  Serial.printf("Wi-Fi networks this board can hear (%d):\n", n < 0 ? 0 : n);
  for (int i = 0; i < n; i++)
    Serial.printf("  %-32s  signal %4d dBm  channel %2d%s\n", WiFi.SSID(i).c_str(), WiFi.RSSI(i), WiFi.channel(i),
                  WiFi.encryptionType(i) == WIFI_AUTH_WPA3_PSK ? "  (WPA3 only: not supported)" : "");
  WiFi.scanDelete();
}

static void restartMdns() {
  MDNS.end();
  MDNS.begin("elfos-monitor");
}

static void wifiTick(uint32_t now) {
  bool connected = WiFi.status() == WL_CONNECTED;
  int phones = picker->ownNetworkUp() ? WiFi.softAPgetStationNum() : 0;
  switch (picker->tick(now, connected, phones)) {
    case NetPicker::Do::Try: {
      const WifiNet &w = nets[picker->index()];
      // Stop any attempt still going on the previous network first: the ESP32 refuses new settings while it is
      // connecting ("sta is connecting, cannot set config") and would carry on with the old network instead.
      // Switching the radio off is the sure way; with our own network up only the station side is stopped
      // (NetPicker only retries when no phone is on it).
      if (picker->ownNetworkUp()) {
        WiFi.disconnect(false, false);
      } else {
        WiFi.mode(WIFI_OFF);
      }
      delay(150);
      WiFi.mode(picker->ownNetworkUp() ? WIFI_AP_STA : WIFI_STA);   // keep our own network up while looking
      WiFi.setHostname("elfos-monitor");
      WiFi.begin(w.ssid, w.pass);
      Serial.printf("Wi-Fi: trying %s\n", w.ssid);
      break;
    }
    case NetPicker::Do::StartAP:
      WiFi.disconnect();
      WiFi.mode(WIFI_AP);
      WiFi.softAP("ELFOS-Monitor", "rosette1");
      Serial.println("No Wi-Fi found: made network ELFOS-Monitor (password rosette1): http://192.168.4.1/");
      restartMdns();
      break;
    case NetPicker::Do::StopAP:
      WiFi.softAPdisconnect(true);
      WiFi.mode(WIFI_STA);
      break;
    case NetPicker::Do::Nothing:
      break;
  }
  bool online = picker->current() == NetPicker::State::Online;
  if (online && !wasOnline) {
    Serial.printf("Wi-Fi connected to %s: http://%s/  or  http://elfos-monitor.local/\n", WiFi.SSID().c_str(),
                  WiFi.localIP().toString().c_str());
    restartMdns();
  }
  wasOnline = online;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  // 16 KB holds ~180 ms of the busiest possible traffic, so nothing is lost while a web page is being sent.
  Tap.setRxBufferSize(16384);
  Tap.begin(TAP_BAUD, SERIAL_8N1, PIN_TAP_RX, -1);   // -1: no TX pin, listen only

  // Wi-Fi: try each network in secrets.h in turn, else make our own (see NetPicker.h). Wait here for the first
  // answer, so the address is printed before anything else; after that wifiTick() keeps it going from loop().
  for (const WifiNet &w : ALL_NETS)
    if (strlen(w.ssid)) nets[netCount++] = w;
  picker = new NetPicker(netCount);
  WiFi.onEvent([](WiFiEvent_t, WiFiEventInfo_t info) {
    Serial.printf("Wi-Fi: dropped, reason %d (%s)\n", info.wifi_sta_disconnected.reason,
                  dropReason(info.wifi_sta_disconnected.reason));
  }, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  listNetworks();
  WiFi.mode(WIFI_STA);
  WiFi.setHostname("elfos-monitor");
  WiFi.setAutoReconnect(true);
  // With several access points of the same name (a mesh, or a shed extender), join the strongest one rather than
  // the first one heard.
  WiFi.setScanMethod(WIFI_ALL_CHANNEL_SCAN);
  WiFi.setSortMethod(WIFI_CONNECT_AP_BY_SIGNAL);
  while (picker->current() == NetPicker::State::Trying) {
    wifiTick(millis());
    delay(100);
  }

  server.on("/", [] { server.send(200, "text/html", PAGE_HTML); });
  server.on("/status", handleStatus);
  server.on("/builder", handleBuilder);
  server.on("/display", handleDisplay);
  server.on("/api/link", HTTP_GET, handleLink);
  server.on("/api/exists", HTTP_GET, handleExists);
  server.on("/api/send", HTTP_POST, handleSend);
  server.on("/update", HTTP_GET, handleUpdatePage);
  server.on("/api/testnotify", HTTP_POST, handleTestNotify);
  server.on("/update", HTTP_POST, handleUpdateDone, handleUpdateUpload);
  const char* keep[] = {"If-None-Match"};
  server.collectHeaders(keep, 1);
  server.begin();
}

void loop() {
  uint32_t now = millis();
  wifiTick(now);
  int n = 0;
  while (Tap.available() && n < 2048) {
    tap.feed((uint8_t)Tap.read(), now);
    n++;
  }
  if (n) digitalWrite(PIN_LED, !digitalRead(PIN_LED));
  tap.tick(now);

  elfos::Status &s = tap.st;
  if (s.evFinished) {
    s.evFinished = false;
    char msg[64];
    snprintf(msg, sizeof(msg), "%s cut finished", elfos::modeName(s.page));
    notify("ELFOS: finished", msg, "white_check_mark");
  }
  if (s.evAlarm) {
    s.evAlarm = false;
    char msg[96];
    snprintf(msg, sizeof(msg), "%s stopped at %d%%: %s", elfos::modeName(s.page), s.progress < 0 ? 0 : s.progress,
             s.alarmText);
    notify("ELFOS: STOPPED", msg, "rotating_light");
  }
  s.evStarted = false;

  server.handleClient();
  if (restartAt && (int32_t)(millis() - restartAt) >= 0) ESP.restart();
}
