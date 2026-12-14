// ElfosLink.h - the ESP32's side of the file link to the Teensy (J20 / Serial1). See Teensy/ElfosFileRx.h for the
// protocol. Every request starts with 01 1E 1F and an operation code; the Teensy answers with one "ELF:..." line.
// Anything else the Teensy prints on Serial1 (it sends some status text to every port) is ignored.
// Only the ping is sent blind; it's made of control bytes that ELFOS firmware without the receiver ignores. File
// names and contents are only sent after a ping has been answered.
#pragma once
#include <Arduino.h>

class ElfosLink {
 public:
  explicit ElfosLink(Stream& port) : s(port) {}

  // Is the Teensy there and idle? It only answers from its main loop, so no answer can also mean a cut is running.
  // Tries a few times: an earlier request that waited out a cut can hold the Teensy for up to ~0.2 s.
  bool ping(String& err, uint32_t timeoutMs = 350, int tries = 3) {
    String r;
    for (int i = 0; i < tries; i++) {
      if (request(0x10, "", r, timeoutMs) && r.startsWith("READY")) return true;
    }
    err = r;
    return false;
  }

  // 1 = exists (size set), 0 = doesn't, -1 = error (err set)
  int exists(const char* name, long& size, String& err) {
    if (!ping(err)) return -1;
    String r;
    if (!request(0x11, name, r, 1500)) { err = r; return -1; }
    if (r.startsWith("YES")) { size = r.substring(4).toInt(); return 1; }
    if (r == "NO") return 0;
    err = r;
    return -1;
  }

  bool send(const char* name, const uint8_t* data, size_t n, String& err) {
    if (!ping(err)) return false;   // only start a transfer when the Teensy is known to be listening
    char header[48];
    snprintf(header, sizeof header, "%s\t%u\t%08lx", name, (unsigned)n, (unsigned long)crc32(data, n));
    String r;
    if (!request(0x12, header, r, 1500)) { err = r; return false; }
    if (r != "GO") { err = r; return false; }
    // Send in small pieces so the ESP32's own transmit buffer never makes us wait long in one call.
    for (size_t at = 0; at < n; at += 128) {
      size_t k = n - at < 128 ? n - at : 128;
      s.write(data + at, k);
    }
    // Writing, reading back and renaming on the SD card takes a moment.
    if (!waitReply(r, 3000 + n / 20)) { err = "no answer after sending"; return false; }
    if (r.startsWith("DONE")) return true;
    err = r;
    return false;
  }

  static uint32_t crc32(const uint8_t* d, size_t n) {
    uint32_t c = 0xFFFFFFFFu;
    while (n--) {
      c ^= *d++;
      for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
    }
    return ~c;
  }

 private:
  Stream& s;

  void flushInput() { while (s.available()) s.read(); }

  bool request(uint8_t op, const char* arg, String& reply, uint32_t timeoutMs) {
    flushInput();   // drop any late answer to an earlier request
    const uint8_t head[4] = {0x01, 0x1E, 0x1F, op};
    s.write(head, 4);
    s.print(arg);
    s.print("\n");
    if (!waitReply(reply, timeoutMs)) { reply = "no answer"; return false; }
    return true;
  }

  // Waits for a line starting "ELF:" and returns what follows it.
  bool waitReply(String& out, uint32_t timeoutMs) {
    String line;
    uint32_t t0 = millis();
    while (millis() - t0 < timeoutMs) {
      while (s.available()) {
        char c = (char)s.read();
        if (c == '\n') {
          // The reply can follow other text the Teensy printed without a line end, so look anywhere in the line.
          int at = line.lastIndexOf("ELF:");
          if (at >= 0) { out = line.substring(at + 4); return true; }
          line = "";
        } else if (c != '\r' && line.length() < 200) {
          line += c;
        }
      }
      delay(1);
    }
    return false;
  }
};
