// ElfosFileRx.h - receive Program files for the microSD card over a serial port.
//
// Lets the ELFOS Wi-Fi monitor (an ESP32 on the J20 "Serial 1" header) save a file the Program Builder made
// straight to the Teensy's microSD card, so the card doesn't have to be moved.
//
// How it fits into ELFOS
//  - It's only active once the Nextion has been heard on another port (serial1MayBeNextion goes false: at power-up,
//    or the first time the Nextion sends anything). Until then, and always with a Nextion on Serial1, nothing here
//    runs and the firmware behaves exactly as before, including finding a slow-starting Nextion on Serial1 later.
//  - loop() calls ElfosFileRx::poll(Serial1) first. It reads only from Serial1 and replies only on Serial1, so it
//    never changes serialId (the port the firmware talks to the Nextion on).
//  - It only runs from loop(), so a file can't be written while a cut is running: bytes that arrive during a cut
//    wait in Serial1's buffer until the cut ends.
//  - Every request starts with the bytes 01 1E 1F, then an operation code (10, 11 or 12, all hex). Any other byte
//    on Serial1 is discarded, so line noise can't be taken for a Nextion command.
//  - Those bytes are all control characters that ELFOS's command switch ignores (it acts on 41-46 and 58-254). So a
//    ping sent to a Teensy WITHOUT this code does nothing, and the sender only sends file names or contents after
//    a ping has been answered.
//
// Protocol (replies are text lines ending in '\n'; the sender sends a request and waits for one reply line)
//   01 1E 1F 10 '\n'                          -> "ELF:READY 1"               ping (1 = protocol version)
//   01 1E 1F 11 name '\n'                     -> "ELF:YES size" | "ELF:NO"   does the file exist?
//   01 1E 1F 12 name \t size \t crc32hex '\n' -> "ELF:GO", then exactly `size` raw bytes,
//                                               then "ELF:DONE size"
//   Any failure                              -> "ELF:ERR reason"
// The file is written to a temporary file, read back and checked against the CRC-32 (the same as zip's), and only
// then renamed over the old file, so a failed transfer never leaves a half-written Program file.
#pragma once
#include <Arduino.h>
#include <SD.h>
#include <strings.h>   // strcasecmp

namespace ElfosFileRx {

const uint8_t SOH = 0x01;
const uint8_t MAGIC1 = 0x1E, MAGIC2 = 0x1F;
const uint8_t OP_PING = 0x10, OP_QUERY = 0x11, OP_WRITE = 0x12;
const size_t MAX_FILE = 49152;               // the largest Program file the firmware reads is ~2100 short lines
const uint32_t HEADER_TIMEOUT_MS = 250;
// The sender starts the data straight after GO and sends it without pauses. Giving up quickly matters: a request
// that waited in the buffer through a cut gets its GO after the sender has stopped waiting, and must not hold up
// the next request for long.
const uint32_t DATA_TIMEOUT_MS = 200;        // longest wait for the first byte, and between bytes
const char* const TEMP_NAME = "ELFRX.TMP";

inline uint32_t crc32(const uint8_t* d, size_t n, uint32_t c = 0) {
  c = ~c;
  while (n--) {
    c ^= *d++;
    for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
  }
  return ~c;
}

inline int readByte(Stream& s, uint32_t timeoutMs) {
  uint32_t t0 = millis();
  while (!s.available()) {
    if (millis() - t0 > timeoutMs) return -1;
  }
  return s.read();
}

// Reads up to '\n' (not stored). Returns the length, or -1 on timeout or an over-long line.
inline int readLine(Stream& s, char* buf, size_t len, uint32_t timeoutMs) {
  size_t n = 0;
  for (;;) {
    int c = readByte(s, timeoutMs);
    if (c < 0) return -1;
    if (c == '\n') { buf[n] = 0; return (int)n; }
    if (c == '\r') continue;
    if (n + 1 >= len) return -1;
    buf[n++] = (char)c;
  }
}

// Throws away whatever is waiting, until the line has been quiet for a moment.
inline void drain(Stream& s) {
  uint32_t t0 = millis();
  while (millis() - t0 < 20) {
    while (s.available()) { s.read(); t0 = millis(); }
  }
}

inline void reply(Stream& s, const char* what, const char* detail = nullptr) {
  s.print("ELF:");
  s.print(what);
  if (detail) { s.print(' '); s.print(detail); }
  s.print('\n');
}

inline void replyNum(Stream& s, const char* what, unsigned long v) {
  char b[16];
  snprintf(b, sizeof b, "%lu", v);
  reply(s, what, b);
}

// 8.3 names only, plain characters, and never a settings (.INI) file or our own temporary file.
inline bool validName(const char* n) {
  const char* ok = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-~!#$%&'(){}^@`";
  size_t base = 0, ext = 0;
  bool dot = false;
  for (const char* p = n; *p; p++) {
    if (*p == '.') { if (dot) return false; dot = true; continue; }
    if (!strchr(ok, *p)) return false;
    if (dot) ext++; else base++;
  }
  if (base < 1 || base > 8 || ext > 3 || (dot && ext == 0)) return false;
  const char* e = strchr(n, '.');
  if (e && strcasecmp(e + 1, "INI") == 0) return false;
  if (strcasecmp(n, TEMP_NAME) == 0) return false;
  return true;
}

inline void receive(Stream& s, char* header) {
  // header: name \t size \t crc
  char* name = header;
  char* t1 = strchr(header, '\t');
  char* t2 = t1 ? strchr(t1 + 1, '\t') : nullptr;
  if (!t1 || !t2) { reply(s, "ERR", "header"); return; }
  *t1 = 0; *t2 = 0;
  char* end = nullptr;
  unsigned long size = strtoul(t1 + 1, &end, 10);
  if (*end) { reply(s, "ERR", "header"); return; }
  uint32_t crc = (uint32_t)strtoul(t2 + 1, &end, 16);
  if (*end || strlen(t2 + 1) != 8) { reply(s, "ERR", "header"); return; }
  if (!validName(name)) { reply(s, "ERR", "name"); return; }
  if (size < 1 || size > MAX_FILE) { reply(s, "ERR", "size"); return; }

  uint8_t* buf = (uint8_t*)malloc(size);
  if (!buf) { reply(s, "ERR", "memory"); return; }
  reply(s, "GO");

  size_t got = 0;
  uint32_t t0 = millis();
  while (got < size) {
    if (s.available()) { buf[got++] = (uint8_t)s.read(); t0 = millis(); }
    else if (millis() - t0 > DATA_TIMEOUT_MS) break;
  }
  // Clear the line before answering, so what's left of a broken transfer isn't read as the next request.
  if (got < size) { free(buf); drain(s); reply(s, "ERR", "timeout"); return; }
  if (crc32(buf, size) != crc) { free(buf); drain(s); reply(s, "ERR", "crc"); return; }

  // Write to a temporary file, read it back, then swap it in.
  SD.remove(TEMP_NAME);
  File f = SD.open(TEMP_NAME, FILE_WRITE);
  if (!f) { free(buf); reply(s, "ERR", "sd"); return; }
  size_t w = f.write(buf, size);
  f.close();
  if (w != size) { free(buf); SD.remove(TEMP_NAME); reply(s, "ERR", "write"); return; }

  f = SD.open(TEMP_NAME, FILE_READ);
  bool same = f && (size_t)f.size() == size;
  if (same) {
    uint8_t chunk[256];
    size_t at = 0;
    while (same && at < size) {
      size_t want = size - at < sizeof chunk ? size - at : sizeof chunk;
      size_t r = f.read(chunk, want);
      if (r != want || memcmp(chunk, buf + at, want) != 0) same = false;
      at += r;
    }
  }
  if (f) f.close();
  free(buf);
  if (!same) { SD.remove(TEMP_NAME); reply(s, "ERR", "verify"); return; }

  if (SD.exists(name) && !SD.remove(name)) { SD.remove(TEMP_NAME); reply(s, "ERR", "replace"); return; }
  if (!SD.rename(TEMP_NAME, name)) { SD.remove(TEMP_NAME); reply(s, "ERR", "rename"); return; }
  replyNum(s, "DONE", size);
}

// Call at the top of loop(). Handles one message if one is waiting; discards anything that isn't one.
inline void poll(Stream& s) {
  while (s.available()) {
    if (s.peek() != SOH) { s.read(); continue; }    // not ours, and Serial1 isn't the Nextion: discard
    s.read();
    if (readByte(s, HEADER_TIMEOUT_MS) != MAGIC1 || readByte(s, HEADER_TIMEOUT_MS) != MAGIC2) {
      drain(s);   // not a request: ignore it quietly
      return;
    }
    int op = readByte(s, HEADER_TIMEOUT_MS);
    char line[64];
    if (op < 0 || readLine(s, line, sizeof line, HEADER_TIMEOUT_MS) < 0) { drain(s); reply(s, "ERR", "header"); return; }
    switch (op) {
      case OP_PING:
        reply(s, "READY", "1");
        break;
      case OP_QUERY: {
        if (!validName(line)) { reply(s, "ERR", "name"); break; }
        if (!SD.exists(line)) { reply(s, "NO"); break; }
        File f = SD.open(line, FILE_READ);
        unsigned long sz = f ? (unsigned long)f.size() : 0;
        if (f) f.close();
        replyNum(s, "YES", sz);
        break;
      }
      case OP_WRITE:
        receive(s, line);
        break;
      default:
        reply(s, "ERR", "op");
    }
    return;   // one message per loop(), so the Nextion is never kept waiting long
  }
}

}  // namespace ElfosFileRx
