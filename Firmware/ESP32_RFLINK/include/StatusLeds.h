#pragma once
#include <Arduino.h>

// Status light plus short blinks for radio traffic. On V1 the TX light doubles as
// the status light, so traffic does not blink there.
class StatusLeds {
public:
  void begin();
  void poll();
  void ready(bool on);
  void rx();
  void tx();

private:
  uint32_t rxOffAt = 0;
  uint32_t txOffAt = 0;
};

extern StatusLeds statusLeds;
