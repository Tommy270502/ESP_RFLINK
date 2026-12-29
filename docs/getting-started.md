# Getting started

From a fresh board to the first packets. Examples use `COM5`; on Linux the port is usually `/dev/ttyACM0`, on macOS `/dev/cu.usbmodem…`. `wdb discover` lists what is connected.

## Requirements

- An ESP-RFLINK board and a USB-C cable that carries data.
- For LoRa: an 868 or 915 MHz antenna with an SMA plug.
- PlatformIO Core or its IDE extension.
- Python 3.9 or newer.

## 1. Choose the firmware

| Board | First node | Second node |
| --- | --- | --- |
| V2 | `v2_node1` (default) | `v2_node2` |
| V1 | `node1` | `node2` |

Two nodes of a pair differ only in their names and nRF24 addresses. One board alone takes `v2_node1`. The examples below are for V2.

## 2. Flash

```bash
cd Firmware/ESP32_RFLINK
pio device list
pio run -e v2_node1 --target upload --upload-port COM5
```

If the board does not answer, hold **BOOT**, press **RESET**, let go of BOOT and upload again. After a change of partition layout erase once with `--target erase`.

## 3. Install Host Tools

From the repository root:

```bash
cd sdk/python
python -m pip install -e ".[all]"
```

HTTP-only SDK usage has no runtime dependencies, but `.[all]` installs the optional serial, WebSocket, BLE, and MQTT transports used by the examples.

The local web workbench uses the same SDK and optional transport packages, plus
FastAPI/Uvicorn for the local browser UI:

```bash
cd ../..
python -m pip install -r application/requirements.txt
python application/main.py
```

Open `http://127.0.0.1:5173` if the browser does not open automatically. The
workbench is the easiest way to validate a bench interactively. It keeps USB
serial connections open per COM port, refreshes `status`, edits RF config,
sends packets, and streams WebSocket/BLE packet events.

## 4. Run A Smoke Test

USB serial (`identify` blinks the light, so you know which board you have):

```bash
wdb --serial COM5 identify
wdb --serial COM5 self-test
wdb --serial COM5 diagnostics
```

Wi-Fi:

```bash
wdb --host 192.168.4.1 status
```

BLE:

```bash
wdb --ble WirelessDev-Node1 status
```

## 5. Use the firmware browser dashboard

Connect your computer to the dongle access point, then open:

```text
http://192.168.4.1
```

Default node SSIDs:

- `WirelessDev-Node1`
- `WirelessDev-Node2`

Default AP password:

```text
12345678
```

## 6. Send the first LoRa packet

Fit the antenna. Both boards need the same frequency, bandwidth and spreading factor; the defaults match (868.1 MHz, 125 kHz, SF7, 14 dBm). Check that they are allowed where you are.

```bash
wdb --serial COM5 lora-get-config
wdb --serial COM5 lora-send --text "hello"
wdb --serial COM6 lora-get-config
```

On the receiving board `stats.rx` goes up and `last_rssi_dbm` shows the signal strength.

## 7. Test two boards over nRF24

Flash one board as `v2_node1` and the other as `v2_node2`, then run:

```bash
cd sdk/python
python examples/rf_ping.py --node1-serial COM5 --node2-serial COM6
```

The test verifies role, radio health, RF config, complementary addresses, and ACK-required traffic in both directions.

Manual two-dongle validation in the local web workbench:

1. Select the node 1 COM port and confirm RX `NODE1`, TX `NODE2`.
2. Select the node 2 COM port and confirm RX `NODE2`, TX `NODE1`.
3. Apply the same channel, datarate, and auto-ACK state on both dongles.
4. Send ACK-required packets both directions.
5. Confirm `rf_tx` and `rf_rx` counters increment in `status`.

For a more polished launch demo that can build, flash, validate, and generate a JSON report:

```bash
cd sdk/python
python examples/production_demo.py --node1-serial COM5 --node2-serial COM6 --flash --operator TP --lot EVT1
```

To see connected ports first:

```bash
python examples/production_demo.py --list-ports
```

The CLI can also collect a support report from a single device:

```bash
wdb --serial COM5 report --output reports/node1-report.json
```

## 8. Keep your settings

Changes last until the next restart unless you save them:

```bash
wdb --serial COM5 settings-save
```

`settings-reset` goes back to the defaults. New Wi-Fi and Bluetooth names take effect after a restart.

## Common Workflows

Monitor RF packets over WebSocket:

```bash
python examples/packet_monitor.py --ws 192.168.4.1 --count 10
```

Or use the local web workbench **Live Events** tab, choose `WebSocket`, stream from `192.168.4.1`, and send RF from the peer dongle.

Bridge RF packet events to BLE:

```bash
wdb --ble WirelessDev-Node1 bridge rf-to-ble on
python examples/packet_monitor.py --ble WirelessDev-Node1 --count 10
```

Or use the local web workbench **Live Events** tab, choose `BLE`, stream from `WirelessDev-Node1` or `WirelessDev-Node2`, and send RF from the peer dongle.

Bridge RF packet events to MQTT:

```bash
python -m pip install -e ".[mqtt]"
python examples/bridge_to_mqtt.py --ws 192.168.4.1 --broker localhost --topic-prefix lab/bridge1
```

Inventory a bench before a test run:

```bash
python examples/device_inventory.py --device serial:COM5 --device serial:COM6
```
