// Host test for NextionTap.h: g++ -std=c++17 -I../ESP32_Monitor host_test.cpp -o host_test && ./host_test
#include <cstdio>
#include <string>
#include <vector>
#include "NextionTap.h"
using namespace elfos;
static int fails = 0;
#define CHECK(c) do { if (!(c)) { printf("FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)

static void send(Tap &t, const std::string &cmd, uint32_t &now, int ffs = 3) {
  for (char c : cmd) t.feed((uint8_t)c, now);
  for (int i = 0; i < ffs; i++) t.feed(0xFF, now);
  now += 50;
}

int main() {
  uint32_t now = 1000;
  {  // a Rose cut that runs to completion, with other screen traffic mixed in
    Tap t;
    send(t, "pageRose.bt10.txt=\"Enabled\"", now);
    for (int p = 0; p <= 100; p += 7) {
      send(t, "pageRose.jProgress.val=" + std::to_string(p), now);
      if (p == 7) { CHECK(t.st.state == RunState::Running); CHECK(t.st.evStarted); t.st.evStarted = false; }
    }
    CHECK(t.st.state == RunState::Running);   // 98 is the last multiple of 7
    send(t, "pageRose.jProgress.val=100", now);
    CHECK(t.st.state == RunState::Finished);
    CHECK(t.st.evFinished);
    CHECK(strcmp(t.st.page, "pageRose") == 0);
    CHECK(strcmp(modeName(t.st.page), "Rose") == 0);
    CHECK(t.st.progress == 100);
    CHECK(!t.wrongWire());
  }
  {  // a Move run that ends when the Teensy releases Go before 100 %, and float-formatted progress
    Tap t;
    send(t, "pageMove.jProgress.val=12.00", now);
    send(t, "pageMove.jProgress.val=55", now);
    CHECK(t.st.progress == 55 && t.st.state == RunState::Running);
    send(t, "pageMove.bt0.val=0", now);
    CHECK(t.st.state == RunState::Finished && t.st.evFinished);
  }
  {  // E-stop while running: the warning colour raises an alarm once; a new run clears it
    Tap t;
    send(t, "pageMulti.jProgress.val=40", now);
    send(t, "pageMulti.bt0.bco=55715", now);
    send(t, "pageMulti.bt2.bco=55715", now);
    CHECK(t.st.state == RunState::Alarm && t.st.evAlarm);
    t.st.evAlarm = false;
    send(t, "pageMulti.bt3.bco=55715", now);
    CHECK(!t.st.evAlarm);                       // only one notification per stop
    send(t, "pageMulti.jProgress.val=0", now);
    CHECK(t.st.state == RunState::Running && t.st.alarmText[0] == 0);
  }
  {  // wired to the wrong signal: the Nextion's own single-byte commands, each ending in one 0xFF
    Tap t;
    for (int i = 0; i < 10; i++) { t.feed('B', now); t.feed(0xFF, now); }
    t.feed('B', now);
    CHECK(t.wrongWire());
    CHECK(t.st.commands == 0);
  }
  {  // garbage and an over-long frame do not break decoding of the next command
    Tap t;
    std::string junk(300, 'x');
    send(t, junk, now);
    send(t, "pageIndex.jProgress.val=30", now);
    CHECK(t.st.overflows >= 1);
    CHECK(t.st.progress == 30 && strcmp(t.st.page, "pageIndex") == 0);
  }
  {  // a stalled run returns to Idle after two minutes without progress
    Tap t;
    send(t, "pageSync.jProgress.val=20", now);
    t.tick(now + 60000);
    CHECK(t.st.state == RunState::Running);
    t.tick(now + 130000);
    CHECK(t.st.state == RunState::Idle);
  }
  {  // time remaining: a steady 1% every 6 s
    Tap t;
    uint32_t t0 = 500000;
    auto at = [&](int p, uint32_t ms) { uint32_t n = ms; send(t, "pageRose.jProgress.val=" + std::to_string(p), n); };
    at(0, t0);
    CHECK(t.etaSeconds(t0 + 100) == -1);                 // nothing to go on yet
    at(1, t0 + 6000);
    CHECK(t.etaSeconds(t0 + 6000) == -1);                // 1% and 6 s: still too little
    for (int p = 2; p <= 30; p++) at(p, t0 + p * 6000);
    long eta = t.etaSeconds(t0 + 30 * 6000);
    CHECK(eta >= 415 && eta <= 425);                     // 70% left at 6 s each = 420 s
    eta = t.etaSeconds(t0 + 30 * 6000 + 4000);           // 4 s since the last step: 4 s less to go
    CHECK(eta >= 411 && eta <= 421);
    CHECK(t.elapsedSeconds(t0 + 30 * 6000) == 180);
    for (int p = 31; p <= 100; p++) at(p, t0 + p * 6000);
    CHECK(t.st.state == RunState::Finished);
    CHECK(t.etaSeconds(t0 + 700000) == -1);              // finished: no estimate
    CHECK(t.elapsedSeconds(t0 + 999000) == 600);         // elapsed stops at the finish
  }
  {  // time remaining: progress starts again from 0 for a second pass
    Tap t;
    uint32_t base = 900000;
    auto at = [&](int p, uint32_t ms) { uint32_t n = ms; send(t, "pageRose.jProgress.val=" + std::to_string(p), n); };
    for (int p = 0; p <= 90; p += 10) at(p, base + p * 1000);
    at(0, base + 200000);                                // second pass, after a long pause
    for (int p = 10; p <= 50; p += 10) at(p, base + 200000 + p * 2000);
    long eta = t.etaSeconds(base + 200000 + 100000);     // this pass: 2 s per %, 50% left
    CHECK(eta >= 95 && eta <= 105);
  }
  {  // stopped by an E-stop: elapsed freezes, no estimate
    Tap t;
    uint32_t n = 2000000;
    send(t, "pageMulti.jProgress.val=10", n);
    uint32_t m = 2030000;
    send(t, "pageMulti.jProgress.val=40", m);
    uint32_t k = 2040000;
    send(t, "pageMulti.bt0.bco=55715", k);
    CHECK(t.st.state == RunState::Alarm && t.etaSeconds(2100000) == -1 && t.elapsedSeconds(2500000) == 40);
  }
  printf(fails ? "%d FAILED\n" : "All tests passed\n", fails);
  return fails != 0;
}
