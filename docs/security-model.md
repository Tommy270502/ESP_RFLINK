# Security Model

Wireless Dev Bridge is designed for trusted developer benches and lab networks.

## Default Behavior

- USB serial is treated as the trusted setup path.
- Wi-Fi SoftAP uses the configured AP password.
- HTTP, WebSocket, and BLE command APIs are unauthenticated by default for fast bench bring-up.
- Radio traffic (nRF24 and LoRa) is not encrypted by the board. Encrypt in your application if it matters.

## Optional Command Auth

Since protocol `1.1` there is optional token auth for non-USB command surfaces:

- HTTP: send `X-WDB-Token`.
- WebSocket and BLE: include top-level JSON field `auth`.
- `ping`, `protocol`, and `capabilities` remain available without auth for discovery.

Example:

```bash
wdb --serial COM5 setup --auth-required --device-auth-token lab-secret --save
wdb --host 192.168.4.1 --auth-token lab-secret diagnostics
```

If auth is required and the token is missing or wrong, commands return:

```json
{"ok":false,"cmd":"status","data":{},"error":{"code":"auth_required","message":"valid auth token required"}}
```

The token protects commands only. Live events (received nRF24 and LoRa packets, `lora_tx`, status) go to every connected WebSocket and BLE client, also without a token. To keep packets off the air interfaces, switch off `rf_to_wifi` and `rf_to_ble`.

## Operational Guidance

- Do not expose the AP, HTTP, WebSocket, or BLE command surfaces to untrusted networks.
- Rotate the token before sharing hardware outside a trusted bench.
- Use `settings_reset` over USB serial to clear persisted settings and auth state.
