#include "LoraService.h"
#include "AppState.h"
#include "BridgeService.h"
#include "Config.h"
#include "StatusLeds.h"
#include "Utils.h"

LoraConfig loraCfg;
LoraStats loraStats;
LoraService loraService;

const char* LoraService::validate(const LoraConfig& cfg) {
  if (!(cfg.frequencyMhz >= 803.0f && cfg.frequencyMhz <= 930.0f)) return "frequency_mhz must be 803..930";
  if (cfg.bandwidthKhz != 125.0f && cfg.bandwidthKhz != 250.0f && cfg.bandwidthKhz != 500.0f) return "bandwidth_khz must be 125, 250, or 500";
  if (cfg.spreadingFactor < 7 || cfg.spreadingFactor > 12) return "spreading_factor must be 7..12";
  if (cfg.codingRate < 5 || cfg.codingRate > 8) return "coding_rate must be 5..8";
  if (cfg.powerDbm < -9 || cfg.powerDbm > 22) return "power_dbm must be -9..22";
  return nullptr;
}

// LoRa symbol count from the Semtech SX1261/2 datasheet, section 6.1.4
// (explicit header, CRC on, 8 preamble symbols).
uint32_t LoraService::airtimeMs(size_t len) const {
  const float symbolMs = static_cast<float>(1UL << loraCfg.spreadingFactor) / loraCfg.bandwidthKhz;
  const bool lowRate = symbolMs >= 16.0f;
  const int sf = loraCfg.spreadingFactor;
  const int bits = 8 * static_cast<int>(len) + 16 - 4 * sf + 8 + 20;
  const int perBlock = 4 * (lowRate ? sf - 2 : sf);
  const int blocks = bits > 0 ? (bits + perBlock - 1) / perBlock : 0;
  return static_cast<uint32_t>(ceilf(symbolMs * (8 + 4.25f + 8 + blocks * loraCfg.codingRate)));
}

void LoraService::fillConfig(JsonObject data) const {
  data["available"] = available();
  data["supported"] = BOARD_HAS_LORA != 0;
  data["frequency_mhz"] = loraCfg.frequencyMhz;
  data["bandwidth_khz"] = loraCfg.bandwidthKhz;
  data["spreading_factor"] = loraCfg.spreadingFactor;
  data["coding_rate"] = loraCfg.codingRate;
  data["power_dbm"] = loraCfg.powerDbm;
  data["sync_word"] = loraCfg.syncWord;
  data["listening"] = available() && loraCfg.listening;
  data["payload_max"] = Config::LORA_PAYLOAD_MAX;
}

void LoraService::fillStats(JsonObject data) const {
  data["rx"] = loraStats.rx;
  data["tx"] = loraStats.tx;
  data["tx_fail"] = loraStats.txFail;
  data["rx_crc_error"] = loraStats.rxCrcError;
  data["tx_airtime_ms"] = loraStats.txAirtimeMs;
  if (loraStats.rx > 0) {
    data["last_rssi_dbm"] = loraStats.lastRssiDbm;
    data["last_snr_db"] = loraStats.lastSnrDb;
  }
}

#if BOARD_HAS_LORA
#include <RadioLib.h>
#include <SPI.h>

static SPIClass loraSpi(HSPI);
static SX1262 lora = new Module(Board::PIN_LORA_NSS, Board::PIN_LORA_DIO1, Board::PIN_LORA_RST, Board::PIN_LORA_BUSY, loraSpi);
static bool ready = false;
static bool sending = false;
static uint32_t sendStartedMs = 0;
static uint32_t sendAirtimeMs = 0;
static size_t sendLen = 0;
static volatile bool irqFired = false;

// In steps of 1 kHz, so that 868.1 as a float gives exactly 868100000.
static uint32_t hertz(float mhz) { return static_cast<uint32_t>(lroundf(mhz * 1000.0f)) * 1000UL; }

static void IRAM_ATTR onDio1() { irqFired = true; }

static bool receiveOrStandby() {
  irqFired = false;
  const int state = loraCfg.listening ? lora.startReceive() : lora.standby();
  return state == RADIOLIB_ERR_NONE;
}

static void finishSend(bool ok) {
  lora.finishTransmit();
  sending = false;
  if (ok) {
    loraStats.tx++;
    loraStats.txAirtimeMs += sendAirtimeMs;
  } else {
    loraStats.txFail++;
    eventLog.add("lora", "tx timeout");
  }
  receiveOrStandby();

  JsonDocument doc;
  doc["type"] = "lora_tx";
  JsonObject data = doc["data"].to<JsonObject>();
  data["ok"] = ok;
  data["len"] = sendLen;
  data["airtime_ms"] = sendAirtimeMs;
  data["uptime_ms"] = millis();
  bridgeService.publishEvent(doc);
}

bool LoraService::available() const { return ready; }

bool LoraService::begin() {
  loraSpi.begin(Board::PIN_LORA_SCK, Board::PIN_LORA_MISO, Board::PIN_LORA_MOSI, Board::PIN_LORA_NSS);
  // The Ra-01SH clocks the SX1262 from a plain crystal, not from a TCXO.
  lora.tcxoVoltage = RadioLibTCXOVoltage_t::VoltageNone;
  ConfigLoRa_t cfg;
  cfg.frequency = hertz(loraCfg.frequencyMhz);
  cfg.bandwidth = static_cast<uint32_t>(loraCfg.bandwidthKhz * 1000.0f);
  cfg.spreadingFactor = loraCfg.spreadingFactor;
  cfg.codingRate = loraCfg.codingRate;
  cfg.syncWord = loraCfg.syncWord;
  cfg.power = loraCfg.powerDbm;
  int state = lora.begin(cfg);
  // Inside the module DIO2 drives the antenna switch.
  if (state == RADIOLIB_ERR_NONE) state = lora.setDio2AsRfSwitch(true);
  // RadioLib starts with 60 mA, too little for +22 dBm; 140 mA is the SX1262 default.
  if (state == RADIOLIB_ERR_NONE) state = lora.setCurrentLimit(140.0f);
  if (state != RADIOLIB_ERR_NONE) {
    char detail[32];
    snprintf(detail, sizeof(detail), "init failed %d", state);
    eventLog.add("lora", detail);
    return false;
  }
  lora.setDio1Action(onDio1);
  ready = true;
  return receiveOrStandby();
}

bool LoraService::apply(const LoraConfig& cfg) {
  if (!ready || sending || validate(cfg) != nullptr) return false;
  const LoraConfig previous = loraCfg;
  auto load = [](const LoraConfig& c) {
    return lora.standby() == RADIOLIB_ERR_NONE && lora.setFrequency(hertz(c.frequencyMhz)) == RADIOLIB_ERR_NONE &&
           lora.setBandwidth(static_cast<uint32_t>(c.bandwidthKhz * 1000.0f)) == RADIOLIB_ERR_NONE && lora.setSpreadingFactor(c.spreadingFactor) == RADIOLIB_ERR_NONE &&
           lora.setCodingRate(c.codingRate) == RADIOLIB_ERR_NONE && lora.setSyncWord(c.syncWord) == RADIOLIB_ERR_NONE &&
           lora.setOutputPower(c.powerDbm) == RADIOLIB_ERR_NONE;
  };
  const bool ok = load(cfg);
  if (ok) loraCfg = cfg;
  else load(previous);
  return receiveOrStandby() && ok;
}

bool LoraService::setListening(bool enabled) {
  if (!ready) return false;
  loraCfg.listening = enabled;
  return sending || receiveOrStandby();
}

LoraSendResult LoraService::send(const uint8_t* data, size_t len) {
  if (!ready) return LoraSendResult::NotReady;
  if (sending) return LoraSendResult::Busy;
  if (len == 0 || len > Config::LORA_PAYLOAD_MAX) return LoraSendResult::Failed;
  // A packet that arrived but is not read yet would be lost: fetch it first.
  if (irqFired) poll();

  irqFired = false;
  if (lora.startTransmit(data, len) != RADIOLIB_ERR_NONE) {
    loraStats.txFail++;
    receiveOrStandby();
    return LoraSendResult::Failed;
  }
  sending = true;
  sendLen = len;
  sendStartedMs = millis();
  sendAirtimeMs = airtimeMs(len);
  statusLeds.tx();
  return LoraSendResult::Started;
}

void LoraService::poll() {
  if (!ready) return;

  if (sending) {
    if (irqFired) {
      irqFired = false;
      finishSend(true);
    } else if (millis() - sendStartedMs > sendAirtimeMs * 2 + 200) {
      finishSend(false);
    }
    return;
  }

  if (!irqFired) return;
  irqFired = false;
  if (!loraCfg.listening) return;

  uint8_t payload[255];
  const size_t len = lora.getPacketLength();
  const int state = len <= sizeof(payload) ? lora.readData(payload, len) : RADIOLIB_ERR_PACKET_TOO_LONG;
  const float rssi = lora.getRSSI();
  const float snr = lora.getSNR();
  receiveOrStandby();

  if (state == RADIOLIB_ERR_CRC_MISMATCH) {
    loraStats.rxCrcError++;
    return;
  }
  if (state != RADIOLIB_ERR_NONE || len == 0) return;

  loraStats.rx++;
  loraStats.lastRssiDbm = rssi;
  loraStats.lastSnrDb = snr;
  statusLeds.rx();

  JsonDocument doc;
  doc["type"] = "packet";
  doc["source"] = "lora";
  JsonObject data = doc["data"].to<JsonObject>();
  data["len"] = len;
  data["hex"] = bytesToHex(payload, len);
  data["rssi_dbm"] = rssi;
  data["snr_db"] = snr;
  data["uptime_ms"] = millis();
  bridgeService.publishEvent(doc);
}

#else

bool LoraService::begin() { return false; }
void LoraService::poll() {}
bool LoraService::available() const { return false; }
bool LoraService::apply(const LoraConfig&) { return false; }
bool LoraService::setListening(bool) { return false; }
LoraSendResult LoraService::send(const uint8_t*, size_t) { return LoraSendResult::NotReady; }

#endif
