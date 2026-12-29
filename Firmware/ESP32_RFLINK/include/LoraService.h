#pragma once
#include <Arduino.h>
#include <ArduinoJson.h>

struct LoraConfig {
  float frequencyMhz = 868.1f;
  float bandwidthKhz = 125.0f;
  uint8_t spreadingFactor = 7;
  uint8_t codingRate = 5;      // 5..8 means 4/5..4/8
  int8_t powerDbm = 14;
  uint8_t syncWord = 0x12;     // private networks
  bool listening = true;
};

struct LoraStats {
  uint32_t rx = 0;
  uint32_t tx = 0;
  uint32_t txFail = 0;
  uint32_t rxCrcError = 0;
  uint32_t txAirtimeMs = 0;
  float lastRssiDbm = 0;
  float lastSnrDb = 0;
};

enum class LoraSendResult { Started, Busy, NotReady, Failed };

// Long range radio of the V2 board (Ra-01SH module, SX1262). On boards without
// it every call is safe and available() stays false.
class LoraService {
public:
  bool begin();
  void poll();
  bool available() const;
  static const char* validate(const LoraConfig& cfg);  // nullptr when valid
  bool apply(const LoraConfig& cfg);
  bool setListening(bool enabled);
  // Starts sending and returns at once; a "lora_tx" event reports the end.
  LoraSendResult send(const uint8_t* data, size_t len);
  uint32_t airtimeMs(size_t len) const;
  void fillConfig(JsonObject data) const;
  void fillStats(JsonObject data) const;
};

extern LoraConfig loraCfg;
extern LoraStats loraStats;
extern LoraService loraService;
