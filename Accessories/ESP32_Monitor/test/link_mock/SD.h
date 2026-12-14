// In-memory SD card for tests, with the Teensyduino SD calls ElfosFileRx.h uses.
#pragma once
#include "Arduino.h"
#include <map>
#include <vector>
#include <mutex>
#define FILE_READ 0
#define FILE_WRITE 1

struct MockSD {
  std::map<std::string, std::vector<uint8_t>> files;
  bool present = true;
  bool failRename = false;
  std::recursive_mutex m;
  static std::string key(const char* n) { std::string k(n); for (auto& c : k) c = toupper(c); return k; }   // FAT ignores case
};
extern MockSD gSD;

class File {
 public:
  File() {}
  File(const std::string& k, int mode) : key(k), mode(mode), ok(true) {}
  explicit operator bool() const { return ok; }
  size_t write(const uint8_t* d, size_t n) { std::lock_guard<std::recursive_mutex> g(gSD.m); auto& v = gSD.files[key]; v.insert(v.end(), d, d + n); return n; }
  size_t read(uint8_t* d, size_t n) {
    std::lock_guard<std::recursive_mutex> g(gSD.m);
    auto& v = gSD.files[key]; size_t k = pos + n > v.size() ? v.size() - pos : n;
    memcpy(d, v.data() + pos, k); pos += k; return k;
  }
  unsigned long size() { std::lock_guard<std::recursive_mutex> g(gSD.m); return gSD.files[key].size(); }
  void close() { ok = false; }
 private:
  std::string key; int mode = 0; bool ok = false; size_t pos = 0;
};

struct SDClass {
  bool exists(const char* n) { std::lock_guard<std::recursive_mutex> g(gSD.m); return gSD.present && gSD.files.count(MockSD::key(n)); }
  File open(const char* n, int mode) {
    std::lock_guard<std::recursive_mutex> g(gSD.m);
    if (!gSD.present) return File();
    auto k = MockSD::key(n);
    if (mode == FILE_READ && !gSD.files.count(k)) return File();
    if (mode == FILE_WRITE) gSD.files[k];   // create (append mode, like Teensyduino)
    return File(k, mode);
  }
  bool remove(const char* n) { std::lock_guard<std::recursive_mutex> g(gSD.m); return gSD.files.erase(MockSD::key(n)) > 0; }
  bool rename(const char* a, const char* b) {
    std::lock_guard<std::recursive_mutex> g(gSD.m);
    if (gSD.failRename) return false;
    auto ka = MockSD::key(a), kb = MockSD::key(b);
    if (!gSD.files.count(ka) || gSD.files.count(kb)) return false;
    gSD.files[kb] = gSD.files[ka]; gSD.files.erase(ka); return true;
  }
};
extern SDClass SD;
