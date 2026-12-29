# Firmware

ESP32-S3 firmware in `Firmware/ESP32_RFLINK`: PlatformIO, Arduino framework, version `0.2.0-v2`, protocol `1.2`.

## Build targets

| Target | Board | nRF24 RX / TX address | Wi-Fi and BLE name | Flash layout |
| --- | --- | --- | --- | --- |
| `v2_node1` (default) | V2 | `NODE1` / `NODE2` | `WirelessDev-Node1` | 8 MB, two app slots |
| `v2_node2` | V2 | `NODE2` / `NODE1` | `WirelessDev-Node2` | 8 MB, two app slots |
| `node1` | V1 | `NODE1` / `NODE2` | `WirelessDev-Node1` | 4 MB, one app slot |
| `node2` | V1 | `NODE2` / `NODE1` | `WirelessDev-Node2` | 4 MB, one app slot |

```bash
cd Firmware/ESP32_RFLINK
pio run -e v2_node1 -e v2_node2 -e node1 -e node2
```

The second app slot on V2 leaves room for updates over the air; the firmware does not offer them yet. Platform and library versions are fixed in `platformio.ini`.

## Modules

| File | Job |
| --- | --- |
| `Board.h` | Pin map of each board revision |
| `Config.h` | Versions, names, limits, BLE identifiers |
| `main.cpp` | Start-up and main loop |
| `CommandService` | Reads commands, checks them, builds the answers |
| `RadioService` | nRF24 |
| `LoraService` | SX1262, V2 only |
| `BridgeService` | Passes radio events to USB, WebSocket and BLE |
| `WebService`, `WebUi.h` | Access point, HTTP, WebSocket, firmware browser dashboard |
| `BleService` | BLE commands and notifications |
| `SettingsService` | Stored settings |
| `StatusLeds` | Status, RX and TX lights |

## Defaults

| Setting | Value |
| --- | --- |
| nRF24 | channel 76, `1mbps`, power `low`, auto-ACK on |
| LoRa | 868.1 MHz, 125 kHz, SF7, coding rate 4/5, 14 dBm, sync word 0x12, receiving |
| Forwarding | to Wi-Fi and to BLE on |
| Access point | `http://192.168.4.1`, password `12345678` — change it with `wdb setup --ap-pass` |

## Add a command

1. Handle it in `CommandService.cpp` and add its name to `fillCapabilities`.
2. Add a method in `sdk/python/wireless_dev_bridge/client.py`, a `wdb` subcommand in `cli.py` and a test.
3. Describe it in the [API reference](api-reference.md).

## Before you commit

```bash
python scripts/check_pin_map.py
cd Firmware/ESP32_RFLINK && pio run -e v2_node1 -e v2_node2 -e node1 -e node2
cd ../../sdk/python && python -m pytest
```
