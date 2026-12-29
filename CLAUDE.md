# Claude Implementation Guide

Use this file before making changes. Keep outputs short. Move an item in
`docs/validation.md` to "proven" only with evidence.

## Mission

Make this repository a professional public showcase for an embedded engineering
services office. Preserve working behavior. Do not invent hardware validation,
RF range, compliance, production readiness, or reliability claims.

## Source Of Truth

- Entry point: `README.md`; index: `docs/documentation-index.md`
- Proven and open checks: `docs/validation.md`
- Protocol reference: `docs/api-reference.md`
- Current board: `hardware/v2/` (decisions: `hardware/v2/docs/design-spec.md`); V1 archive: `hardware/v1/`
- Firmware: `Firmware/ESP32_RFLINK/`; pin maps: `include/Board.h`
- Python SDK/CLI/tests: `sdk/python/`
- Local web workbench: `application/`
- `ROADMAP.md`: finished V1 clean-up, history only

## Immediate Rules

- Do not edit KiCad, Gerber, drill, PNG, or manufacturing files unless the task
  explicitly requires hardware/manufacturing changes.
- Do not rename public commands, response fields, BLE UUIDs, HTTP routes, or
  PlatformIO environments unless docs and tests are updated in the same change.
- Canonical terms:
  - `local web workbench`: host app at `http://127.0.0.1:5173`
  - `firmware browser dashboard`: device UI at `http://192.168.4.1`
  - `firmware 0.2.0-v2`
  - `protocol 1.2`
- Mark any untested hardware behavior as `unverified` or `requires hardware validation`.
- Prefer small commits by phase. Do not mix cleanup, firmware behavior, SDK API,
  and CI changes unless required.

## Required Baseline Checks

Run these before every commit:

```bash
rg -n "^(<<<<<<<|=======|>>>>>>>)" .
python scripts/check_docs_links.py
python scripts/check_docs_consistency.py
python scripts/check_pin_map.py
python -B -m py_compile application/main.py
cd sdk/python && python -m pytest
```

Run firmware build when PlatformIO is installed:

```bash
cd Firmware/ESP32_RFLINK
pio run -e v2_node1 -e v2_node2 -e node1 -e node2
```
