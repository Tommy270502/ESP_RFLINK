# Validation

What has been shown to work, and what still needs a real board. Nothing moves to "proven" without evidence.

## Proven without hardware

| Check | Result | Repeat it with |
| --- | --- | --- |
| Schematic rules | 0 findings | `kicad-cli sch erc` |
| Layout rules, unconnected pins, schematic against board | 0 errors, 0 open, 0 differences; 5 accepted silkscreen warnings | `kicad-cli pcb drc --schematic-parity` |
| Firmware pins against the layout | 18 of 18 match | `python scripts/check_pin_map.py` |
| Firmware | builds for all four targets | `pio run` |
| SDK and command line | 28 tests pass | `python -m pytest` in `sdk/python` |
| Local web workbench, LoRa tab | commands reach a simulated device over HTTP | by hand |

The accepted warnings are the silkscreen outlines of U3 and J1, cut off where the parts stand out over the board edge, and the outline of J2 on the bare copper edge.

## Requires hardware validation (V2)

Work through this list with the first two boards, in this order:

- [ ] 3.33 V ± 3 % on TP2 and TP3, current draw at idle, regulator temperature after 10 minutes
- [ ] USB: board appears as a serial port, flashing works with and without the BOOT button
- [ ] `self-test` reports both radios as present
- [ ] nRF24: `wdb pair-test` in both directions
- [ ] LoRa: packets both ways at SF7 and SF12, at 14 and 22 dBm; 3.3 V stays stable at 22 dBm
- [ ] LoRa frequency error and antenna match (fit C14, C15 and change R11 if needed)
- [ ] Both radios, Wi-Fi and BLE running together for one hour
- [ ] A Qwiic module answers on I²C
- [ ] Settings survive a restart; token protection rejects commands without the token

Range, emissions and immunity have not been measured. The board has no radio approval.

## V1

The earlier documents describe V1 as bench tested. The files in this repository do not support that: the layout and the firmware disagree on three radio pins (see [V1](../hardware/v1/README.md)). Treat V1 as unverified.
