# Support

When you ask for help, include:

- Firmware version from `status` or `self_test`.
- Host tool and transport used: CLI, SDK, local web workbench, firmware browser dashboard; USB serial, HTTP, WebSocket, or BLE.
- Host OS and Python version when using the SDK.
- Hardware role: board revision and `v2_node1`, `v2_node2`, `node1`, `node2`, or custom build flags.
- Relevant command JSON and full response JSON.
- RF config: channel, datarate, power, auto-ACK, RX address, and TX address.

For hardware issues, include clear photos of the board, power symptoms, USB enumeration behavior, and whether the KiCad/Gerber release was modified.

Preferred report command:

```bash
wdb --serial <port> report --output wireless-dev-bridge-report.json
```

The local web workbench can export the same support report from the selected connection.
