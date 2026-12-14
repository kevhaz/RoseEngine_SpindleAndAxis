// NextionTap.h - decodes the Teensy -> Nextion command stream that ELFOS sends to its touchscreen.
//
// The monitor only listens: it is wired to the line that carries the Teensy's output to the Nextion, so it can
// never send anything to the machine. Every Nextion command ends with three 0xFF bytes, e.g.
//     pageRose.jProgress.val=37 FF FF FF
//     pageMulti.bt1301.txt="Disabled" FF FF FF
//     pageMain.bt0.bco=55715 FF FF FF          (E-stop / limit warning colour)
//
// No Arduino dependencies, so the same code is unit-tested on a PC (test/host_test.cpp).
#pragma once
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

namespace elfos {

enum class RunState : uint8_t { Idle, Running, Finished, Alarm };

struct Status {
  char page[24] = "";           // page the last command was aimed at, e.g. "pageRose"
  int progress = -1;            // 0..100 from jProgress, -1 = none yet
  RunState state = RunState::Idle;
  uint32_t lastProgressMs = 0;  // when progress last changed
  uint32_t lastCommandMs = 0;   // when any command was last decoded
  uint32_t commands = 0;        // complete commands decoded
  uint32_t strayFF = 0;         // single 0xFF terminators: the Nextion->Teensy direction (wrong wire)
  uint32_t overflows = 0;       // over-long frames discarded
  char alarmText[48] = "";      // what raised the alarm
  // Event flags, set when something worth a notification happens; the sketch clears them after reporting.
  bool evFinished = false;
  bool evAlarm = false;
  bool evStarted = false;
};

const char *modeName(const char *page);
const char *stateName(RunState s);

class Tap {
 public:
  static const int kMax = 120;

  Status st;

  // Feed one received byte; nowMs is the current time in milliseconds.
  void feed(uint8_t b, uint32_t nowMs) {
    if (b == 0xFF) {
      ff_++;
      if (ff_ == 3) {
        if (len_ > 0) {
          buf_[len_] = 0;
          onCommand(buf_, nowMs);
        }
        len_ = 0;
        ff_ = 0;
      }
      return;
    }
    if (ff_ > 0) {
      // A frame ended with only one or two 0xFFs before new data: on this wire that only happens on the
      // Nextion->Teensy line, whose single-byte commands end with one 0xFF.
      if (ff_ == 1) st.strayFF++;
      len_ = 0;
      ff_ = 0;
    }
    if (len_ < kMax) {
      buf_[len_++] = (char)b;
    } else {
      st.overflows++;
      len_ = 0;
    }
  }

  // Call regularly: a run with no progress for a while is treated as idle again (machine stopped by hand).
  void tick(uint32_t nowMs) {
    if (st.state == RunState::Running && nowMs - st.lastProgressMs > 120000UL) st.state = RunState::Idle;
  }

  // True when the wire looks swapped: plenty of single-FF frames and no real commands.
  bool wrongWire() const { return st.commands == 0 && st.strayFF >= 3; }

 private:
  char buf_[kMax + 1];
  int len_ = 0;
  int ff_ = 0;

  static bool startsWith(const char *s, const char *p) { return strncmp(s, p, strlen(p)) == 0; }

  void setPage(const char *p, size_t n) {
    if (n >= sizeof(st.page)) n = sizeof(st.page) - 1;
    if (strncmp(st.page, p, n) != 0 || st.page[n] != 0) {
      memcpy(st.page, p, n);
      st.page[n] = 0;
    }
  }

  void onCommand(const char *cmd, uint32_t nowMs) {
    st.commands++;
    st.lastCommandMs = nowMs;
    // "page pageRose": the Teensy switching the screen
    if (startsWith(cmd, "page ")) {
      setPage(cmd + 5, strlen(cmd + 5));
      return;
    }
    const char *eq = strchr(cmd, '=');
    if (!eq) return;
    // Split "pageX.obj.attr" or "obj.attr"
    const char *dot1 = strchr(cmd, '.');
    if (!dot1 || dot1 > eq) return;
    const char *dot2 = strchr(dot1 + 1, '.');
    const char *obj = cmd;
    if (dot2 && dot2 < eq && startsWith(cmd, "page")) {
      setPage(cmd, (size_t)(dot1 - cmd));
      obj = dot1 + 1;
    }
    const char *val = eq + 1;

    // Progress: <page>.jProgress.val=NN
    if (startsWith(obj, "jProgress.val=")) {
      int p = atoi(val);
      if (p < 0) p = -p;
      if (p > 100) p = 100;
      if (p != st.progress) st.lastProgressMs = nowMs;
      if (st.state != RunState::Running && p < 100) {   // a new run (or the same one resumed after a stop)
        st.state = RunState::Running;
        st.evStarted = true;
        st.alarmText[0] = 0;
      }
      st.progress = p;
      if (p >= 100 && st.state == RunState::Running) {
        st.state = RunState::Finished;
        st.evFinished = true;
      }
      return;
    }
    // Warning colour 55715 on a button background or text: ELFOS's E-stop / limit signal
    if (strstr(obj, ".bco=55715") || strstr(obj, ".pco=55715")) {
      if (st.state != RunState::Alarm) {
        st.state = RunState::Alarm;
        st.evAlarm = true;
        strncpy(st.alarmText, "E-stop or limit switch", sizeof(st.alarmText) - 1);
      }
      return;
    }
    // Go button released by the Teensy (bt0.val=0) after a run: the cut has ended
    if (startsWith(obj, "bt0.val=0") && st.state == RunState::Running) {
      st.state = RunState::Finished;
      st.evFinished = true;
      return;
    }
  }
};

inline const char *stateName(RunState s) {
  switch (s) {
    case RunState::Running: return "Running";
    case RunState::Finished: return "Finished";
    case RunState::Alarm: return "Stopped";
    default: return "Idle";
  }
}

inline const char *modeName(const char *page) {
  static const struct { const char *page, *name; } m[] = {
      {"pageMain", "Main"},        {"pageOne", "Single Axis"}, {"pageIndex", "Index"},
      {"pageMove", "Move"},        {"pageMulti", "MultiSync"}, {"pageSync", "Sync (helix)"},
      {"pageRec", "Reciprocate"},  {"pageGrk", "Greek Key"},   {"pageProgram", "Program"},
      {"pageRose", "Rose"},        {"pageGeo", "Geometric"},   {"pageSplash", "Home"}};
  for (auto &e : m)
    if (strcmp(page, e.page) == 0) return e.name;
  return page[0] ? page : "-";
}

}  // namespace elfos
