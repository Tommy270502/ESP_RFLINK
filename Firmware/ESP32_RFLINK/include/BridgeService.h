#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>

class BridgeService {
public:
  void begin();
  void handleRfPacket(const uint8_t* data, size_t len);
  // Sends an event as one JSON line to USB, WebSocket and BLE; the bridge switches
  // rf_to_wifi and rf_to_ble apply to events of both radios.
  void publishEvent(const JsonDocument& doc);
  void setRfToWifiEnabled(bool enabled);
  void setRfToBleEnabled(bool enabled);
  bool rfToWifiEnabled() const;
  bool rfToBleEnabled() const;
  void fillStatus(JsonObject data) const;
};

extern BridgeService bridgeService;
