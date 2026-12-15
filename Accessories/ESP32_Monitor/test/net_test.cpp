// Tests for NetPicker.h (which Wi-Fi network the monitor uses).
// Build and run:  g++ -std=c++17 -IESP32_Monitor test/net_test.cpp -o net_test && ./net_test
#include <cstdio>
#include "NetPicker.h"

static int fails = 0, n = 0;
#define CHECK(c, what) do { n++; if (c) printf("ok %d - %s\n", n, what); else { fails++; printf("FAIL %d - %s (line %d)\n", n, what, __LINE__); } } while (0)
using Do = NetPicker::Do;
using St = NetPicker::State;

int main() {
  {  // first network answers
    NetPicker p(2);
    CHECK(p.tick(0, false, 0) == Do::Try && p.index() == 0, "starts with network 1");
    CHECK(p.tick(5000, false, 0) == Do::Nothing, "waits while it connects");
    CHECK(p.tick(6000, true, 0) == Do::Nothing && p.current() == St::Online, "online on network 1");
  }
  {  // first absent, second answers
    NetPicker p(2);
    p.tick(0, false, 0);
    CHECK(p.tick(12000, false, 0) == Do::Try && p.index() == 1, "after 12 s, tries network 2");
    CHECK(p.tick(15000, true, 0) == Do::Nothing && p.current() == St::Online, "online on network 2");
  }
  {  // neither answers: own network, then the router comes up later
    NetPicker p(2);
    p.tick(0, false, 0);
    p.tick(12000, false, 0);
    CHECK(p.tick(24000, false, 0) == Do::StartAP && p.current() == St::OwnNetwork, "both fail: starts its own network");
    CHECK(p.tick(100000, false, 0) == Do::Nothing, "stays on its own network for 2 minutes");
    CHECK(p.tick(144000, false, 1) == Do::Nothing, "doesn't look while a phone is connected to it");
    CHECK(p.tick(150000, false, 0) == Do::Try && p.index() == 0, "phone gone: tries network 1 again");
    CHECK(p.tick(162000, false, 0) == Do::Try && p.index() == 1, "then network 2");
    CHECK(p.tick(174000, false, 0) == Do::Nothing && p.current() == St::OwnNetwork && p.ownNetworkUp(),
          "still none: back to its own network (already running)");
    CHECK(p.tick(294000, false, 0) == Do::Try && p.index() == 0, "two minutes later, looks again");
    CHECK(p.tick(300000, true, 0) == Do::StopAP && p.current() == St::Online && !p.ownNetworkUp(),
          "router is up: joins it and stops its own network");
  }
  {  // connection drops while online
    NetPicker p(2);
    p.tick(0, false, 0);
    p.tick(1000, true, 0);
    CHECK(p.tick(50000, false, 0) == Do::Nothing, "a drop: waits for the ESP32's own reconnect");
    CHECK(p.tick(70000, true, 0) == Do::Nothing && p.current() == St::Online, "came back by itself within 30 s");
    p.tick(100000, false, 0);
    CHECK(p.tick(130000, false, 0) == Do::Try && p.index() == 0, "gone over 30 s: tries the list again");
  }
  {  // only one network set up
    NetPicker p(1);
    p.tick(0, false, 0);
    CHECK(p.tick(12000, false, 0) == Do::StartAP, "one network, absent: own network after 12 s");
  }
  {  // no networks set up at all
    NetPicker p(0);
    CHECK(p.tick(0, false, 0) == Do::StartAP, "no networks: own network straight away");
    CHECK(p.tick(999999, false, 0) == Do::Nothing, "and never looks for any");
  }
  {  // millis() wrapping round after 49 days
    NetPicker p(2);
    uint32_t t = 0xFFFFF000u;
    p.tick(t, false, 0);
    CHECK(p.tick(t + 12000, false, 0) == Do::Try && p.index() == 1, "timing survives millis() wrapping");
  }
  printf(fails ? "%d FAILED\n" : "All tests passed\n", fails);
  return fails ? 1 : 0;
}
