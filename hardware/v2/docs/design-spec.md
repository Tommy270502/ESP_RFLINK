# ESP-RFLINK V2: design specification

Revision V2.0, 2026-12-29. State: designed and checked in software, not built. Numbers marked *calculated* have not been measured.

![Angled view](board_angle.png)

## Purpose

One USB-C board that lets a computer, a browser or a phone talk to nRF24 devices nearby and LoRa devices far away. It keeps the V1 command protocol, so existing scripts go on working.

**Must have:** both radios usable at the same time; assembly by JLCPCB from its own parts; a board that can always be flashed again; room to add a sensor.
**Left out on purpose:** battery and charger, LoRaWAN gateway, own antenna design, radio certification.

## Options that were weighed

| Question | Chosen | Not chosen, and why |
| --- | --- | --- |
| Radios | nRF24 **and** SX1262 | nRF24 alone gives V1 again; SX1262 alone breaks the existing software |
| Bare chips or modules | Modules (Ebyte E01-ML01S, Ai-Thinker Ra-01SH) | Bare chips need matching networks tuned with equipment and leave more to go wrong in assembly |
| Layers | 4 | On 2 layers the many crossing lines cut up the ground under the radios |
| 3.3 V supply | 2 A switching regulator (TLV62569) | A linear regulator at 0.6 A would turn about 1 W into heat |
| LoRa antenna | SMA connector | A board antenna for 868 MHz costs area and has to be tuned |
| Expansion | Qwiic and a header | One of them alone is either too limited or too fiddly |

## Changes against V1

| V1 | V2 |
| --- | --- |
| Radio pins differ from the firmware | Same map, checked by `scripts/check_pin_map.py` against the board file |
| 300 mA regulator | 2 A |
| No buttons, enable pin tied to 3.3 V | RESET and BOOT, 10 kΩ and 1 µF on enable as Espressif shows |
| No fuse, no surge protection | 750 mA resettable fuse, surge diode, ESD protection on the data lines |
| No part numbers | Every part has an LCSC number |
| 4 MB flash | 8 MB, room for updates over the air |

## Blocks

| Block | Design | Source |
| --- | --- | --- |
| USB-C | 5.1 kΩ on each CC pin; 5.8 µF at the input, the limit is 10 µF | USB Type-C 2.x, 4.5.1.2 |
| 3.3 V | 0.6 V × (1 + 100 k / 22 k) = 3.33 V; 2.2 µH, 2 × 22 µF; parts as in the maker's layout | TI SLVSDG1C, section 8.2 |
| Load | ESP32-S3 355 mA, LoRa 140 mA, nRF24 13 mA, Qwiic 100 mA, lights 5 mA: 0.61 A together, 0.45 A from USB at 90 % *calculated* | data sheets of the parts |
| Radio supply | Ferrite bead and 10 µF; own capacitors at each radio | Ra-01SH specification V1.1, 6.4 (30 mV ripple at most) |
| ESP32-S3 | IO3, IO45, IO46 (boot straps) and IO35–IO37 (used inside some module variants) stay open | ESP32-S3-WROOM-1 data sheet v1.8 |
| LoRa | DIO2 switches the antenna inside the module; crystal, no TCXO | Ra-01SH specification V1.1 |
| LoRa antenna line | 50 Ω, 0.33 mm wide, 12.5 mm; places for a matching network (R11 0 Ω fitted, C14 and C15 empty) | stack-up JLC04161H-7628 |

## Layout

| Layer | Use |
| --- | --- |
| Top | Parts, signals, ground |
| Inner 1 | Ground, unbroken |
| Inner 2 | 3.3 V, with its own area for the radios |
| Bottom | A few signals, ground, logo |

- **Antennas point away from each other:** ESP32 over the top edge, nRF24 over the bottom edge, LoRa to the right. Both module antennas stand free outside the board, as their makers ask.
- **USB** enters at the left. Data lines run over unbroken ground, 90 Ω as a pair. The two lines join both sides of the plug right at the connector.
- **One width per kind of line**, enforced as a rule: signals 0.2 mm, supplies 0.4 mm or areas, USB 0.28 mm, antenna 0.33 mm. No bend is sharper than 45°, apart from the short USB branch at the connector.
- **Voltage loss** in the copper *calculated* at full load: 5 V input 7 mV, 3.3 V to the ESP32 3 mV, radio supply to the LoRa module 3 mV.

### The edge

A band of bare copper runs round the board on both sides, 0.30 to 1.75 mm from the edge, joined by 89 vias and connected to ground. The copper itself has no gap. On the top the solder mask stays closed over it in three places, under the USB connector and the two overhanging modules, because open metal there could pull solder away from their pads.

### Lettering and logo

Bare metal through the solder mask. The thinnest stroke is 0.15 mm and the narrowest gap 0.17 mm; black mask needs 0.13 mm.

## Parts

The list with order numbers is [`ESP-RFLINK_BOM_JLCPCB.csv`](../production/jlcpcb_V2.0/ESP-RFLINK_BOM_JLCPCB.csv), generated from the schematic. 44 parts are fitted, 28 different ones: 16 Basic, 2 Preferred, 10 Extended. All were in stock in the JLCPCB parts list of 2026-12-21.

## How the files are made

The project can be rebuilt from scripts, so every number above has one place where it lives.

| Script in `tools/` | Makes |
| --- | --- |
| `make_library.py` | Symbols and footprints of the two radio modules |
| `draw_schematic.py`, `build_schematic.sh` | Schematic; compares every connection with the plan and runs the rule check |
| `place_board.py` | Outline, layers, line widths, placement |
| `make_edge.py` | Copper edge |
| `route_board.py`, `build_board.sh` | Lines, areas, lettering, labels; runs the rule check |
| `make_3d_models.py` | 3D shapes KiCad does not have |
| `look.sh` | Pictures of both sides and all layers |

They drive KiCad through a KiCad automation server on the author's computer. To change the board without it, open the KiCad project directly.

## Known open points

Everything under "Requires hardware validation" in [Validation](../../../docs/validation.md). The ones most likely to need a change: antenna match, regulator noise in the LoRa receiver, and LoRa at 22 dBm on a weak USB port.
