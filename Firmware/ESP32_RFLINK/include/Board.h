#pragma once
#include <stdint.h>

// Pin map of each board revision. Select one with -DBOARD_REV=1 or -DBOARD_REV=2.
// V2 follows hardware/v2 (schematic ESP-RFLINK rev V2.0); keep both in step.
#ifndef BOARD_REV
#define BOARD_REV 2
#endif

#if BOARD_REV == 2
#define BOARD_HAS_LORA 1
#elif BOARD_REV == 1
#define BOARD_HAS_LORA 0
#else
#error "BOARD_REV must be 1 or 2"
#endif

namespace Board {
#if BOARD_REV == 2
  static constexpr const char* NAME = "esp-rflink-v2";

  static constexpr uint8_t PIN_NRF_IRQ  = 9;
  static constexpr uint8_t PIN_NRF_MISO = 10;
  static constexpr uint8_t PIN_NRF_MOSI = 11;
  static constexpr uint8_t PIN_NRF_SCK  = 12;
  static constexpr uint8_t PIN_NRF_CSN  = 13;
  static constexpr uint8_t PIN_NRF_CE   = 14;

  static constexpr uint8_t PIN_LORA_RST  = 1;
  static constexpr uint8_t PIN_LORA_DIO1 = 2;
  static constexpr uint8_t PIN_LORA_NSS  = 38;
  static constexpr uint8_t PIN_LORA_MOSI = 39;
  static constexpr uint8_t PIN_LORA_MISO = 40;
  static constexpr uint8_t PIN_LORA_SCK  = 41;
  static constexpr uint8_t PIN_LORA_BUSY = 42;

  static constexpr uint8_t PIN_LED_TX     = 4;
  static constexpr uint8_t PIN_LED_RX     = 5;
  static constexpr uint8_t PIN_LED_STATUS = 6;

  static constexpr uint8_t PIN_I2C_SDA = 47;
  static constexpr uint8_t PIN_I2C_SCL = 48;
#else
  // Unchanged V1 firmware map. The archived V1 layout routes CE, CSN and IRQ to
  // GPIO 47, 21 and 11 instead: check your board before you flash this profile.
  static constexpr const char* NAME = "esp-rflink-v1";

  static constexpr uint8_t PIN_NRF_CE   = 45;
  static constexpr uint8_t PIN_NRF_CSN  = 15;
  static constexpr uint8_t PIN_NRF_SCK  = 14;
  static constexpr uint8_t PIN_NRF_MOSI = 13;
  static constexpr uint8_t PIN_NRF_MISO = 12;
  static constexpr uint8_t PIN_NRF_IRQ  = 18;

  static constexpr uint8_t PIN_LED_RX     = 16;
  static constexpr uint8_t PIN_LED_TX     = 17;
  static constexpr uint8_t PIN_LED_STATUS = PIN_LED_TX;
#endif
}
