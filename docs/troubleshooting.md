# Troubleshooting

## Start With A Report

Collect a support report before changing multiple variables:

```bash
wdb --serial COM5 report --output reports/device-report.json
```

Attach the report when opening an issue.

## USB Serial

- Use a USB-C cable with data support.
- Run `wdb discover` to list serial ports.
- Use **Disconnect** in the local web workbench before opening the same port in another tool.
- If serial output contains boot messages before command responses, the SDK filters events and waits for the matching command response.

## The Board Does Not Show Up

- PWR light off: no 5 V. Try another cable or port. After a short circuit the fuse needs a minute to recover.
- PWR on, no serial port: hold BOOT, press RESET, let go of BOOT, then flash.

## LoRa

- `not_supported`: V1 board, or a V1 build (`node1`, `node2`) on a V2 board. Flash `v2_node1` or `v2_node2`.
- `radio_not_initialized`: run `wdb event-log`; an entry `lora init failed` with a number points to the module or its supply (TP3 should read 3.3 V).
- Nothing arrives: frequency, bandwidth, spreading factor and sync word must be equal on both sides. Check that both antennas are fitted and made for the band.
- `radio_busy`: wait for the `lora_tx` event. At SF12 a long packet takes several seconds.

## RF Pairing

- Both peers must use the same channel and datarate.
- `v2_node1` and `node1` default to RX `NODE1`, TX `NODE2`.
- `v2_node2` and `node2` default to RX `NODE2`, TX `NODE1`.
- Use ACK-required sends for validation because ACK failures increment `stats.rf_tx_fail`.

## Wi-Fi And Firmware Browser Dashboard

- Connect the host computer to the dongle AP before opening `http://192.168.4.1`.
- If optional auth is enabled, enter the token in the firmware browser dashboard settings area.
- AP SSID and password changes require reboot after `settings_save`.

## BLE

- BLE uses GATT, not classic serial.
- Install the SDK `ble` or `all` extra for Python BLE tools.
- BLE notifications may split JSON lines; use the SDK or buffer until newline.

## Reset Settings

Use USB serial:

```bash
wdb --serial COM5 settings-reset
```

This clears persisted settings and restores defaults. Device/AP/BLE name changes may require reboot to be fully reflected by active services.
