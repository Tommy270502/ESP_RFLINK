#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>

class WebService {
public:
  void begin();
  void poll();
  void broadcastRfPacket(const uint8_t* data, size_t len);
  void broadcastJson(const JsonDocument& doc);
  void broadcastStatus();

private:
  void setupRoutes();
};

extern WebService webService;
