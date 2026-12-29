#include "StatusLeds.h"
#include "Config.h"

StatusLeds statusLeds;
static constexpr uint32_t BLINK_MS = 40;
static constexpr bool SEPARATE_STATUS = Board::PIN_LED_STATUS != Board::PIN_LED_TX;

void StatusLeds::begin() {
  pinMode(Board::PIN_LED_STATUS, OUTPUT);
  digitalWrite(Board::PIN_LED_STATUS, LOW);
  if (!SEPARATE_STATUS) return;
  pinMode(Board::PIN_LED_RX, OUTPUT);
  pinMode(Board::PIN_LED_TX, OUTPUT);
  digitalWrite(Board::PIN_LED_RX, LOW);
  digitalWrite(Board::PIN_LED_TX, LOW);
}

void StatusLeds::ready(bool on) { digitalWrite(Board::PIN_LED_STATUS, on ? HIGH : LOW); }

static void blink(uint8_t pin, uint32_t& offAt) {
  if (!SEPARATE_STATUS) return;
  digitalWrite(pin, HIGH);
  offAt = millis() + BLINK_MS;
  if (offAt == 0) offAt = 1;
}

void StatusLeds::rx() { blink(Board::PIN_LED_RX, rxOffAt); }
void StatusLeds::tx() { blink(Board::PIN_LED_TX, txOffAt); }

static void expire(uint8_t pin, uint32_t& offAt) {
  if (offAt == 0 || static_cast<int32_t>(millis() - offAt) < 0) return;
  digitalWrite(pin, LOW);
  offAt = 0;
}

void StatusLeds::poll() {
  expire(Board::PIN_LED_RX, rxOffAt);
  expire(Board::PIN_LED_TX, txOffAt);
}
