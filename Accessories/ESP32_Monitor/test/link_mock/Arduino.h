// Minimal host stand-ins for the Arduino API used by ElfosLink.h and ElfosFileRx.h (tests only).
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <strings.h>
#include <stdio.h>
#include <stdlib.h>
#include <string>
#include <chrono>
#include <thread>

inline uint32_t millis() {
  using namespace std::chrono;
  static const auto t0 = steady_clock::now();
  return (uint32_t)duration_cast<milliseconds>(steady_clock::now() - t0).count();
}
inline void delay(uint32_t ms) { std::this_thread::sleep_for(std::chrono::milliseconds(ms)); }

class String {
 public:
  std::string s;
  String() {}
  String(const char* c) : s(c ? c : "") {}
  String(const std::string& x) : s(x) {}
  bool startsWith(const char* p) const { return s.rfind(p, 0) == 0; }
  String substring(unsigned a) const { return a >= s.size() ? String() : String(s.substr(a)); }
  long toInt() const { return atol(s.c_str()); }
  int lastIndexOf(const char* p) const { auto i = s.rfind(p); return i == std::string::npos ? -1 : (int)i; }
  unsigned length() const { return s.size(); }
  bool operator==(const char* o) const { return s == o; }
  bool operator!=(const char* o) const { return s != o; }
  String& operator+=(char c) { s += c; return *this; }
  const char* c_str() const { return s.c_str(); }
};

class Stream {
 public:
  virtual ~Stream() {}
  virtual int available() = 0;
  virtual int read() = 0;
  virtual int peek() = 0;
  virtual size_t write(uint8_t b) = 0;
  size_t write(const uint8_t* d, size_t n) { for (size_t i = 0; i < n; i++) write(d[i]); return n; }
  size_t print(const char* t) { size_t n = strlen(t); write((const uint8_t*)t, n); return n; }
  size_t print(char c) { return write((uint8_t)c); }
};
