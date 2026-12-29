# ESP-RFLINK V1 (archived)

The first board: ESP32-S3 with an nRF24L01+ circuit on a USB dongle. Do not order it again; use [V2](../v2/docs/design-spec.md).

| Folder | Contents |
| --- | --- |
| `kicad/` | Schematic and layout |
| `gerbers/` | The last fabrication export |

## Known problems

- **Radio pins do not match.** The layout routes nRF24 CE, CSN and IRQ to GPIO 47, 21 and 11. The V1 firmware uses 45, 15 and 18. If your board was made from these files, change the V1 block in `Firmware/ESP32_RFLINK/include/Board.h` before you flash `node1` or `node2`.
- **Weak supply.** The 3.3 V regulator is rated for 300 mA. Espressif asks for at least 500 mA.
- **No reset or boot button**, and the enable pin has no power-up delay.
- **No order numbers** for the parts, so it cannot be assembled as it is.
