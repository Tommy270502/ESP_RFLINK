# Case Study: Wireless Dev Bridge

## Problem

Engineers working with nRF24L01+ radios need a reliable way to send, receive, and monitor 2.4 GHz RF packets from a development host. Existing approaches require custom firmware per project, manual serial protocol parsing, and no standard tooling for RF pair testing or production validation.

## Constraints

- Must work from a single USB-C dongle with no external power or adapters.
- Must expose RF operations through transports that scripts, browsers, mobile apps, and BLE hosts can all reach.
- Must use one shared command protocol across all transports to avoid per-transport divergence.
- Must support two-dongle RF pair testing for production validation workflows.
- Must include hardware source and manufacturing outputs for reproducibility.
- Out of scope: cloud, packet decoding, mesh, production security hardening, radio certification.

## Architecture Decisions

**ESP32-S3 as the host MCU.** Native USB CDC serial eliminates the need for an external FTDI or CP2102. Wi-Fi AP mode, BLE GATT, and SPI for the nRF24L01+ are all available on one chip.

**JSON command protocol.** One command/response envelope (`ok`, `cmd`, `data`, `error`) shared across USB serial (JSONL), HTTP, WebSocket, and BLE. This lets the same SDK client, CLI, and workbench code work over any transport without translation layers.

**FastAPI local web workbench.** A browser-based host tool at `http://127.0.0.1:5173` backed by FastAPI and the Python SDK. Provides RF config, packet send, address presets, bridge toggles, live events (via SSE), and command/event logs. Keeps SDK client connections open per `(transport, endpoint, timeout)` to prevent USB CDC reconnect resets when switching between two dongles.

**Firmware browser dashboard.** A minimal dashboard served by the ESP32-S3 SoftAP at `http://192.168.4.1`. Provides status, RF controls, and event visibility when a host tool is not available.

**Python SDK with optional transports.** HTTP works with the standard library. Serial, WebSocket, and BLE are optional dependencies. The CLI wraps the SDK for terminal workflows. Hardware-free tests validate command mapping and report formatting without connected dongles.

**NVS settings persistence.** Protocol 1.1 added `settings_save` and `settings_reset` so RF config, addresses, bridge state, device names, and optional auth survive reboots.

## Implementation Summary

| Layer | Technology | Key files |
| --- | --- | --- |
| Firmware | PlatformIO + Arduino, ESP32-S3 | `Firmware/ESP32_RFLINK/src/` |
| Command dispatch | `CommandService.cpp` | Parses JSON, dispatches to RF/settings/bridge/diagnostics services |
| RF driver | `RadioService.cpp` + RF24 library | nRF24L01+ config, TX/RX, listen, flush, address |
| LoRa driver | `LoraService.cpp` + RadioLib | SX1262 config, non-blocking send, receive with signal quality |
| Settings | `SettingsService.cpp` + ESP-IDF NVS | Persist/restore RF, bridge, device, security settings |
| Web | `WebService.cpp` + `WebUi.h` | SoftAP, HTTP API, firmware browser dashboard, WebSocket events |
| BLE | `BleService.cpp` | BLE GATT UART-style command/event transport |
| Bridge | `BridgeService.cpp` | RF packet forwarding to WebSocket and BLE |
| SDK | Python (`wireless_dev_bridge/`) | Serial, HTTP, WebSocket, BLE client; CLI; examples |
| Workbench | Python + FastAPI (`application/`) | Local browser UI backed by SDK |
| Hardware | KiCad (`hardware/v2/`) | Schematic and PCB source |

## The second board

Preparing V1 for a new order turned up a fault no document mentioned: the layout and the firmware disagreed on three radio pins. The regulator was also too small for the processor, and nothing on the board could be ordered for assembly.

V2 answers each of these at the root:

- The firmware's pin map is compared with the copper of the board file on every commit, so the two cannot drift apart again.
- The supply is sized from the data sheets, with the sum written next to the circuit.
- Every part was chosen from assembly stock before the schematic was drawn.
- A second radio for long distances opens up uses the first board could not serve, on the same command set.

The full reasoning is in the [design specification](../hardware/v2/docs/design-spec.md).

## Evidence

[Validation](validation.md) separates what has been proven in software from what still needs a built board.
