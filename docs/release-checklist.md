# Release checklist

Use this checklist before publishing an external developer release.

## Repository

- The root `README.md` explains the product, quick start, folders and limits.
- Firmware, application, SDK, hardware, manufacturing, and docs are discoverable from the repo root.
- Root `README.md`, software license, hardware license notice, issue templates, and CI workflows are present.
- Generated caches, local KiCad files, old backup archives, Python bytecode, and egg-info files are not tracked.
- No user-local absolute paths remain in tracked source files.
- A license file is added before public distribution.

## Firmware

- `pio run -e v2_node1 -e v2_node2 -e node1 -e node2` passes from a clean checkout.
- Fresh flash succeeds on at least one dongle per node role.
- Serial boot message includes product, firmware version, protocol version, role, radio health, AP IP, and BLE name.
- `wdb --serial <port> self-test` passes.
- Firmware browser dashboard loads at `http://192.168.4.1`.
- WebSocket packet stream receives RF packet events.
- BLE command transport responds to `status`.
- `python scripts/check_pin_map.py` passes.
- `lora_get_config`, `lora_config`, `lora_send` and `lora_listen` pass on a V2 board; a V1 board answers `not_supported`.
- Commands `settings_get`, `settings_set`, `settings_save`, `settings_reset`, `diagnostics`, and `identify` pass over USB serial.
- Optional auth is validated over HTTP, WebSocket, and BLE.

## SDK

- `python -m pip install -e ".[all]"` succeeds in a fresh virtual environment.
- `python -m pytest` passes without hardware.
- CLI works over serial, HTTP, WebSocket, and BLE where hardware is available.
- `wdb discover`, `wdb identify`, `wdb diagnostics`, `wdb pair-test`, and `wdb report` work in supported environments.
- Examples support `--help` and document required optional dependencies.

## Local Web Workbench

- `python -m pip install -r application/requirements.txt` succeeds in a fresh virtual environment.
- `python application/main.py` starts from the repository root.
- `GET http://127.0.0.1:5173/health` returns `{"ok": true}` while the workbench is running.
- The workbench can run `status`, `self_test`, RF config, RF send, address, and bridge commands through the shared SDK client.
- The workbench keeps separate open connections per endpoint so switching between two serial ports does not reset boards during runtime RF testing.
- The Live Events tab receives WebSocket packet events and BLE packet events where hardware is available.
- The workbench can export a support report JSON.
- Serial, HTTP, WebSocket, and BLE transport labels match the SDK and API documentation.

## RF Validation

- LoRa packets arrive in both directions between two V2 boards.
- One `v2_node1` and one `v2_node2` pass `examples/rf_ping.py` over USB serial.
- `examples/production_demo.py --flash` generates a passing JSON report for a packaged two-dongle kit.
- ACK-required traffic succeeds in both directions.
- Packet monitor shows expected payloads and timestamps.
- Status counters show expected `rf_tx`, `rf_rx`, `rf_tx_fail`, Wi-Fi client count, and BLE connection state.
- Unsaved settings are gone after a restart; saved ones are kept.

## Hardware

- KiCad ERC and DRC have been run for the release commit; accepted warnings are listed in [Validation](validation.md).
- Tracked KiCad source does not contain user-local absolute paths.
- Gerber and drill files match the current KiCad PCB.
- Board images match the released hardware revision.
- Fab notes for stackup, thickness, copper, finish, and assembly options are captured outside the Gerber folder or in the release notes.
- Order files, parts list and ordering guide in `hardware/v2/production` belong to this commit.

## Security And Support

- Trust boundaries are documented.
- Known limitations are documented.
- Support and issue-reporting expectations are clear.
