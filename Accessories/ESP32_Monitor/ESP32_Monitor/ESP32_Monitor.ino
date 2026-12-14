// ELFOS Cut Monitor - ESP32 (Heltec Wireless Stick Lite V1, or any ESP32 board)
//
// Listens to the Teensy -> Nextion serial line on the controller board's Nextion header and shows the running
// cut on a web page: mode, progress, and Finished / Stopped. Optionally sends a phone notification through
// ntfy (https://ntfy.sh) when a cut finishes or an E-stop / limit stops it.
//
// The monitor is RECEIVE-ONLY: no TX pin is configured, so it cannot send anything to the Teensy or the Nextion.
//
// Arduino IDE: Boards Manager "esp32" by Espressif; board "Heltec Wireless Stick Lite". Not "ESP32 Dev Module":
// the Heltec V1 has a 26 MHz crystal, and with the wrong board serial output is garbage and Wi-Fi fails.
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
#include "page.h"        // the web page (HTML in a string)
#include "builder_page.h" // the Program Builder, gzipped (made by web/build.py)

// ---- pins (Heltec Wireless Stick Lite V1) ----
// GPIO13 is free on the V1 (the LoRa radio uses 5, 14, 18, 19, 26, 27) and is not a start-up strapping pin.
const int PIN_TAP_RX = 13;     // <- Teensy TX on the Nextion header (via the Y lead)
const int PIN_LED = 25;        // white LED on the Heltec board: flickers as commands arrive
const uint32_t TAP_BAUD = 921600;   // ELFOS runs the Nextion link at 921600

HardwareSerial Tap(1);
elfos::Tap tap;
WebServer server(80);

static void notify(const char *title, const char *msg, const char *tags) {
  if (strlen(NTFY_TOPIC) == 0 || WiFi.status() != WL_CONNECTED) return;
  WiFiClientSecure tls;
  tls.setInsecure();   // ntfy.sh over HTTPS without pinning its certificate; the message is not sensitive
  HTTPClient http;
  String url = String("https://ntfy.sh/") + NTFY_TOPIC;
  if (!http.begin(tls, url)) return;
  http.addHeader("Title", title);
  http.addHeader("Tags", tags);
  http.POST((uint8_t *)msg, strlen(msg));
  http.end();
}

static void handleStatus() {
  const elfos::Status &s = tap.st;
  uint32_t now = millis();
  char json[420];
  snprintf(json, sizeof(json),
           "{\"mode\":\"%s\",\"page\":\"%s\",\"state\":\"%s\",\"progress\":%d,"
           "\"sinceProgress\":%lu,\"sinceCommand\":%lu,\"commands\":%lu,\"alarm\":\"%s\","
           "\"wrongWire\":%s,\"uptime\":%lu,\"rssi\":%d}",
           elfos::modeName(s.page), s.page, elfos::stateName(s.state), s.progress,
           s.lastProgressMs ? (unsigned long)((now - s.lastProgressMs) / 1000) : 0UL,
           s.lastCommandMs ? (unsigned long)((now - s.lastCommandMs) / 1000) : 0UL,
           (unsigned long)s.commands, s.alarmText, tap.wrongWire() ? "true" : "false",
           (unsigned long)(now / 1000), WiFi.RSSI());
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", json);
}

// The Program Builder: one gzipped page. Every browser in use understands gzip. The ETag lets a phone that
// already has this version skip the download.
void handleBuilder() {
  if (server.header("If-None-Match") == BUILDER_ETAG) {
    server.send(304);
    return;
  }
  server.sendHeader("Content-Encoding", "gzip");
  server.sendHeader("ETag", BUILDER_ETAG);
  server.sendHeader("Cache-Control", "no-cache");   // always check the ETag, so a re-flash shows at once
  server.send_P(200, "text/html", (const char*)BUILDER_GZ, BUILDER_GZ_LEN);
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  // 16 KB holds ~180 ms of the busiest possible traffic, so nothing is lost while a web page is being sent.
  Tap.setRxBufferSize(16384);
  Tap.begin(TAP_BAUD, SERIAL_8N1, PIN_TAP_RX, -1);   // -1: no TX pin, listen only

  WiFi.mode(WIFI_STA);
  WiFi.setHostname("elfos-monitor");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) delay(250);
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("Wi-Fi connected: http://%s/  or  http://elfos-monitor.local/\n", WiFi.localIP().toString().c_str());
  } else {
    // No workshop Wi-Fi: make our own network so a phone can still join it and see the page at 192.168.4.1
    WiFi.mode(WIFI_AP);
    WiFi.softAP("ELFOS-Monitor", "rosette1");
    Serial.println("Access point ELFOS-Monitor (password rosette1): http://192.168.4.1/");
  }
  MDNS.begin("elfos-monitor");

  server.on("/", [] { server.send(200, "text/html", PAGE_HTML); });
  server.on("/status", handleStatus);
  server.on("/builder", handleBuilder);
  const char* keep[] = {"If-None-Match"};
  server.collectHeaders(keep, 1);
  server.begin();
}

void loop() {
  uint32_t now = millis();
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
}
