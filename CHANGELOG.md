# Changelog

## 0.2.0-v2

- New board, ESP-RFLINK V2: LoRa radio with SMA antenna next to nRF24, 2 A supply, input protection, reset and boot buttons, Qwiic, expansion header. Made for assembly at JLCPCB. Not built yet.
- Protocol `1.2`: `lora_get_config`, `lora_config`, `lora_send`, `lora_listen`, the `lora_tx` event, and `board` and `lora` in `status`. Existing commands are unchanged.
- Firmware targets `v2_node1` (new default) and `v2_node2`. `node1` and `node2` still build for V1.
- LoRa in the SDK, the `wdb` command line and the local web workbench.
- `scripts/check_pin_map.py` compares the firmware pins with the board file, also in CI.
- `production_demo.py --flash` flashes V2 boards; use `--board v1` for the old ones.
- V1 hardware moved to `hardware/v1`. Its layout and firmware disagree on three radio pins; this is now documented.
- Documentation rewritten and duplicates removed.

## 0.1.0-v1

- Initial V1 developer launch package.
- ESP32-S3 PlatformIO firmware with USB serial, Wi-Fi HTTP, WebSocket, and BLE GATT command transports.
- nRF24L01+ send, receive, listen, flush, address, and RF configuration commands.
- RF-to-Wi-Fi/WebSocket and RF-to-BLE bridge toggles.
- Firmware browser dashboard served from the dongle SoftAP.
- Python SDK, CLI, local web workbench, hardware-free tests, and launch examples.
- Local web workbench RF config, packet send, persistent two-port serial control, and WebSocket/BLE live event monitoring.
- KiCad hardware source, board images, and Gerber/drill export.

## Later additions to V1

- Added protocol `1.1` settings, diagnostics, identify, optional auth, and status metadata.
- Added SDK/CLI helpers for settings, diagnostics, identify, support reports, pair-test, discovery, setup, and firmware flashing.
- Added local web workbench auth token support, diagnostics/identify/settings quick actions, and support report export.
- Expanded firmware browser dashboard with diagnostics, address controls, BLE bridge toggle, settings auth, report export, and clearer status cards.
- Added root README, software/hardware license notices, CI/release workflows, issue templates, release packaging script, and product journey docs.
