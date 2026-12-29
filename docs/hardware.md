# Hardware

This page describes ESP-RFLINK **V2**. The reasons behind the design are in the [design specification](../hardware/v2/docs/design-spec.md), the circuit is in the [schematic (PDF)](../hardware/v2/docs/ESP-RFLINK_V2_schematic.pdf), and [Ordering at JLCPCB](../hardware/v2/production/README.md) explains how to get boards. V1 is [archived](../hardware/v1/README.md).

![Top side](../hardware/v2/docs/board_top.png)
![Bottom side](../hardware/v2/docs/board_bottom.png)

## At a glance

| | |
| --- | --- |
| Size | 79 × 40 mm, 1.6 mm, 4 layers; antennas and the SMA connector stand out over the edge |
| Mounting | 4 holes for M2.5, 71.8 × 32.8 mm apart |
| Power | USB-C, 5 V; 750 mA resettable fuse; 3.3 V switching regulator, 2 A |
| Processor | ESP32-S3-WROOM-1-N8R2, 8 MB flash, 2 MB PSRAM |
| Edge | Bare copper all round on both sides, joined by vias, connected to ground |

The edge is ground. A metal case or screw may touch it; a powered wire may not.

## Connectors, buttons and lights

| Mark | What it does |
| --- | --- |
| J1 | USB-C: power, serial commands, flashing |
| J2 | SMA for the 868/915 MHz antenna. **Fit an antenna before you send.** |
| J3 QWIIC | I²C for Qwiic/STEMMA QT modules, 3.3 V |
| J4 | Expansion header, 2 × 5 pins, 2.54 mm, not fitted |
| SW1 RESET | Restarts the board |
| SW2 BOOT | Hold it, press RESET, let go: download mode |
| PWR / ST | 3.3 V present / firmware running |
| RX / TX | Blink for every packet received / sent |
| TP1–TP4 | 5 V, 3.3 V, 3.3 V for the radios, ground |

### J4, seen from the top (pin 1 is the square one)

| Pin | Signal | Pin | Signal |
| --- | --- | --- | --- |
| 1 | 3.3 V | 2 | 5 V |
| 3 | GND | 4 | GND |
| 5 | UART TX (GPIO43) | 6 | UART RX (GPIO44) |
| 7 | GPIO18 | 8 | GPIO8 |
| 9 | GPIO17 | 10 | GPIO7 |

All signals are 3.3 V only.

## Pin map

| Function | GPIO |
| --- | --- |
| nRF24 IRQ, MISO, MOSI, SCK, CSN, CE | 9, 10, 11, 12, 13, 14 |
| LoRa RST, DIO1 | 1, 2 |
| LoRa NSS, MOSI, MISO, SCK, BUSY | 38, 39, 40, 41, 42 |
| Lights TX, RX, status | 4, 5, 6 |
| Qwiic SDA, SCL | 47, 48 |
| BOOT button | 0 |
| USB D−, D+ | 19, 20 |

The firmware keeps the same map in `Firmware/ESP32_RFLINK/include/Board.h`. After any change to either side run:

```bash
python scripts/check_pin_map.py
```

It reads the board file itself and fails when a pin differs. V1 is the reason: its layout and its firmware disagree on three pins.

## Change the board

Open `hardware/v2/ESP-RFLINK/ESP-RFLINK.kicad_pro` in KiCad 10. The project uses its own library in `hardware/v2/libraries` and no paths outside the repository.
