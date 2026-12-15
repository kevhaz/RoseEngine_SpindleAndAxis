// NetPicker.h - decides which Wi-Fi network the monitor should be on. No Wi-Fi calls in here (the sketch does
// those), so the decisions can be tested on a computer (test/net_test.cpp).
//
//  - At start-up it tries each network in the list in turn (12 s each).
//  - If none answers, the monitor makes its own network (ELFOS-Monitor). While it's on its own network it tries
//    the list again every 2 minutes, but only when no phone is connected to it (trying moves the radio, which
//    would drop that phone). So a router that's slow to boot after a power cut is still found.
//  - If the connection drops for more than 30 s, it works through the list again from the top.
#pragma once
#include <stdint.h>

class NetPicker {
 public:
  enum class Do { Nothing, Try, StartAP, StopAP };
  enum class State { Trying, Online, OwnNetwork };

  static const uint32_t TRY_MS = 12000;        // how long to wait for each network
  static const uint32_t RETRY_MS = 120000;     // own network: how often to look for the real ones again
  static const uint32_t DROPPED_MS = 30000;    // online: how long a drop lasts before trying the list again

  explicit NetPicker(int networks) : count(networks) {}

  // Call often. Returns what the sketch should do now; for Do::Try, index() says which network.
  Do tick(uint32_t now, bool connected, int apClients) {
    switch (state) {
      case State::Trying:
        if (connected) {
          state = State::Online;
          lostSince = 0;
          if (apUp) { apUp = false; return Do::StopAP; }
          return Do::Nothing;
        }
        if (!started || now - since >= TRY_MS) {
          int next = started ? idx + 1 : 0;
          started = true;
          if (next < count) { idx = next; since = now; return Do::Try; }
          // Tried them all.
          state = State::OwnNetwork;
          since = now;
          started = false;
          if (!apUp) { apUp = true; return Do::StartAP; }
          return Do::Nothing;
        }
        return Do::Nothing;

      case State::Online:
        if (connected) { lostSince = 0; return Do::Nothing; }
        if (!lostSince) lostSince = now ? now : 1;
        if (now - lostSince >= DROPPED_MS) { restart(now); return tick(now, false, apClients); }
        return Do::Nothing;     // give the ESP32's own reconnect a chance first

      case State::OwnNetwork:
        if (count > 0 && apClients == 0 && now - since >= RETRY_MS) { restart(now); return tick(now, false, apClients); }
        return Do::Nothing;
    }
    return Do::Nothing;
  }

  int index() const { return idx; }
  State current() const { return state; }
  bool ownNetworkUp() const { return apUp; }

 private:
  int count;
  State state = State::Trying;
  bool started = false;
  bool apUp = false;
  int idx = 0;
  uint32_t since = 0;
  uint32_t lostSince = 0;

  void restart(uint32_t now) {
    state = State::Trying;
    started = false;
    since = now;
  }
};
