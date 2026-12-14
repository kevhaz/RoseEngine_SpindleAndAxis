// End-to-end test of the J20 file link: the ESP32 side (ElfosLink.h) talking to the Teensy side
// (Teensy/ElfosFileRx.h) over a simulated serial wire, with an in-memory SD card.
// Build and run:  g++ -std=c++17 -O1 -pthread -Itest/link_mock -IESP32_Monitor test/link_test.cpp -o /tmp/lt && /tmp/lt
#include <atomic>
#include <deque>
#include <mutex>
#include <cassert>
#include <iostream>
#include "Arduino.h"
#include "SD.h"
MockSD gSD;
SDClass SD;
#include "../../../Teensy/ElfosFileRx.h"
#include "ElfosLink.h"

// ---- a serial wire: one queue each way, with optional faults --------------------------------------------------
struct Queue {
  std::deque<uint8_t> q;
  std::mutex m;
  std::atomic<long> corruptAt{-1}, dropFrom{-1};
  long count = 0;
  void push(uint8_t b) {
    std::lock_guard<std::mutex> g(m);
    long i = count++;
    if (dropFrom >= 0 && i >= dropFrom) return;
    if (i == corruptAt) b ^= 0x20;
    q.push_back(b);
  }
};
struct End : Stream {
  Queue& in; Queue& out;
  End(Queue& i, Queue& o) : in(i), out(o) {}
  int available() override { std::lock_guard<std::mutex> g(in.m); return (int)in.q.size(); }
  int read() override { std::lock_guard<std::mutex> g(in.m); if (in.q.empty()) return -1; int b = in.q.front(); in.q.pop_front(); return b; }
  int peek() override { std::lock_guard<std::mutex> g(in.m); return in.q.empty() ? -1 : in.q.front(); }
  size_t write(uint8_t b) override { out.push(b); return 1; }
};

Queue toTeensy, toEsp;
End teensyPort(toTeensy, toEsp), espPort(toEsp, toTeensy);
std::atomic<bool> running{true}, cutting{false};

void teensyLoop() {   // stands in for loop(): poll Serial1 unless a cut is running
  while (running) {
    if (!cutting) ElfosFileRx::poll(teensyPort);
    std::this_thread::sleep_for(std::chrono::microseconds(200));
  }
}

int fails = 0, n = 0;
#define CHECK(cond, what) do { n++; if (cond) std::cout << "ok " << n << " - " << what << "\n"; else { fails++; std::cout << "FAIL " << n << " - " << what << "   [err: " << err.c_str() << "]\n"; } } while (0)

std::string fileText(const char* name) {
  std::lock_guard<std::recursive_mutex> g(gSD.m);
  auto k = MockSD::key(name);
  if (!gSD.files.count(k)) return "<missing>";
  auto& v = gSD.files[k];
  return std::string(v.begin(), v.end());
}
void resetFaults() { toTeensy.corruptAt = -1; toTeensy.dropFrom = -1; toTeensy.count = 0; toEsp.corruptAt = -1; toEsp.dropFrom = -1; toEsp.count = 0; }

int main() {
  std::thread t(teensyLoop);
  ElfosLink link(espPort);
  String err;
  const char* prog = ";Pattern 2a\nWS3\nWA2\nA2\nS-2\nA-1\nS1\nA-1\nS-2\nE\n";
  auto send = [&](const char* name, const std::string& body) { err = String(); return link.send(name, (const uint8_t*)body.data(), body.size(), err); };

  CHECK(link.ping(err), "ping gets READY");

  long size = -1;
  CHECK(link.exists("KEY2A.TXT", size, err) == 0, "file doesn't exist yet");
  CHECK(send("KEY2A.TXT", prog), "send a Program file");
  CHECK(fileText("KEY2A.TXT") == prog, "file on the card matches exactly");
  CHECK(link.exists("key2a.txt", size, err) == 1 && size == (long)strlen(prog), "exists reports its size (any case)");
  CHECK(fileText(ElfosFileRx::TEMP_NAME) == "<missing>", "no temporary file left behind");

  std::string v2 = std::string(prog) + ";v2\n";
  CHECK(send("KEY2A.TXT", v2) && fileText("KEY2A.TXT") == v2, "send again replaces the file");

  // a big file near the limit
  std::string big;
  while (big.size() < 45000) big += "H0.5V-0.25\n";
  auto t0 = millis();
  CHECK(send("BIG.TXT", big) && fileText("BIG.TXT") == big, "45 KB file arrives intact");
  std::cout << "     (took " << (millis() - t0) << " ms on the simulated wire)\n";
  std::string tooBig(ElfosFileRx::MAX_FILE + 1, 'x');
  CHECK(!send("HUGE.TXT", tooBig) && err == "ERR size", "over the size limit is refused");

  // names
  CHECK(!send("SETTINGS.INI", "x") && err == "ERR name", "can't overwrite a settings .INI file");
  CHECK(!send("TOOLONGNAME.TXT", "x") && err == "ERR name", "non-8.3 name refused");
  CHECK(!send("A/B.TXT", "x") && err == "ERR name", "path separators refused");
  CHECK(!send("ELFRX.TMP", "x") && err == "ERR name", "can't target the temporary file");

  // faults on the wire
  resetFaults(); toTeensy.corruptAt = 40;   // a byte inside the data
  CHECK(!send("BAD.TXT", prog) && err == "ERR crc" && fileText("BAD.TXT") == "<missing>", "corrupted data is rejected, nothing written");
  resetFaults(); toTeensy.dropFrom = 45;    // the line dies part way through
  CHECK(!send("CUT.TXT", prog) && err == "ERR timeout" && fileText("CUT.TXT") == "<missing>", "a transfer cut short times out, nothing written");
  resetFaults();
  delay(50);
  CHECK(link.ping(err), "link recovers after faults");

  // noise and chatter
  teensyPort.print("bauds=921600\xff\xff\xff");             // Teensy status text with no line end
  CHECK(link.ping(err), "reply found after Teensy chatter");
  for (uint8_t b : {0x23, 0x45, 0xFF, 0x00}) toTeensy.push(b);   // stray bytes towards the Teensy
  delay(10);
  CHECK(send("NOISE.TXT", prog) && fileText("NOISE.TXT") == prog, "stray bytes are discarded, next transfer works");

  // a Teensy with OLD firmware (no receiver): everything a ping puts on the wire must be a byte ELFOS's command
  // switch ignores (it acts on 41-46 and 58-254), so a ping can't trigger anything.
  cutting = true;   // stop the simulated Teensy reading, so we can inspect the bytes
  delay(5);
  { std::lock_guard<std::mutex> g(toTeensy.m); toTeensy.q.clear(); }
  link.ping(err, 30, 2);
  bool harmless = true; size_t pingBytes = 0;
  {
    std::lock_guard<std::mutex> g(toTeensy.m);
    for (uint8_t b : toTeensy.q) { pingBytes++; if (!(b <= 40 || (b >= 47 && b <= 57))) harmless = false; }
    toTeensy.q.clear();
  }
  CHECK(harmless && pingBytes == 10, "a ping is only bytes old firmware ignores");
  cutting = false;
  delay(20);

  // a cut is running: the Teensy doesn't answer until it's back in loop()
  cutting = true;
  CHECK(!link.ping(err, 300, 1) && err == "no answer", "no answer while a cut runs");
  CHECK(!send("LATE.TXT", prog) && fileText("LATE.TXT") == "<missing>", "nothing written while a cut runs");
  cutting = false;
  delay(100);   // the queued requests are handled now; their late replies must not confuse the next one
  CHECK(link.ping(err), "ping works after the cut");
  CHECK(send("AFTER.TXT", prog) && fileText("AFTER.TXT") == prog, "send works after the cut");

  // SD problems
  gSD.present = false;
  CHECK(!send("NOSD.TXT", prog) && err == "ERR sd", "no card: clear error");
  gSD.present = true;
  gSD.failRename = true;
  CHECK(!send("KEY2A.TXT", "new") && err == "ERR rename" && fileText(ElfosFileRx::TEMP_NAME) == "<missing>", "rename failure cleans up its temporary file");
  gSD.failRename = false;

  running = false;
  t.join();
  std::cout << (fails ? "FAILED: " : "All ") << (fails ? fails : n) << (fails ? " of " + std::to_string(n) : std::string(" tests passed.")) << "\n";
  return fails ? 1 : 0;
}
