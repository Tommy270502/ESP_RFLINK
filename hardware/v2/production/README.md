# Ordering ESP-RFLINK V2 at JLCPCB

**Order revision V2.0, folder `jlcpcb_V2.0`**, exported on 2026-12-29.

> This design has not been built before. Order 2 to 5 boards first and work through [Validation](../../../docs/validation.md) before ordering more.

## 1. Files

| Field on jlcpcb.com | File |
| --- | --- |
| Gerber | `jlcpcb_V2.0/ESP-RFLINK_gerbers.zip` |
| BOM | `jlcpcb_V2.0/ESP-RFLINK_BOM_JLCPCB.csv` |
| CPL | `jlcpcb_V2.0/ESP-RFLINK_CPL_JLCPCB.csv` |

The zip is not kept in git. In a fresh copy of the repository, zip the Gerber (`.g*`) and drill (`.drl`) files of that folder yourself, without the `.gbrjob` file.

## 2. Board settings

| Field | Choose |
| --- | --- |
| Layers / size | 4 / 79 × 40 mm |
| Thickness | 1.6 mm |
| Colour / silkscreen | Black / white |
| Surface finish | Lead-free HASL |
| Copper | 1 oz outside, 0.5 oz inside |
| Impedance control | Yes, stack-up **JLC04161H-7628** |
| Via covering | Tented |
| Mark on PCB | Remove mark |
| Confirm production file | Yes |
| PCB remark | "Bare copper along the board edge and the bare lettering are intended. Please do not cover them." |

## 3. Assembly settings

| Field | Choose |
| --- | --- |
| Type / side | Economic / top |
| Quantity | 2 to 50 |
| Tooling holes | Added by JLCPCB |
| Confirm parts placement | Yes |
| J4, C14, C15 | not fitted; they are not in the BOM |

J2 (SMA) is soldered by hand at JLCPCB and is part of the order.

## 4. Before you pay

- [ ] All 28 part numbers are found and in stock. In the parts list of 2026-12-21 all were; the scarcest was U4 (E01-ML01S, C108546) with 471 pieces.
- [ ] The parts lie in the placement picture as in this table, seen from the top with the USB connector on the left. If one is turned, correct it there; JLCPCB counts some rotations differently.

| Part | Must be |
| --- | --- |
| U1 | pin 1 top left |
| U2 | pin 1 bottom right |
| U3 | antenna up, over the edge |
| U4 | pads up, antenna down over the edge |
| U5 | pin 1 bottom right, next to R11 |
| D1 | line (cathode) on the right |
| D2 to D5 | cathode up, towards the board edge |
| J1 | opening to the left |
| J2 | thread to the right |
| J3 | opening down |

- [ ] U3 stands out over the top edge, U4 over the bottom edge. This is intended, the antennas must be free. JLCPCB's public pages do not say whether Economic assembly accepts parts over the edge. If they object, choose Standard assembly with edge rails.
- [ ] JLCPCB asks for two or three 1.15 mm tooling holes in Economic assembly and places them itself. Check in the production file that none cuts the copper edge or the lettering.

## 5. Cost

Fees read in December 2026, part prices from 2026-12-21, in USD, without boards, shipping and tax:

| Item | Amount |
| --- | --- |
| Parts | about 15.10 per board for 5 boards, 13.24 for 10 |
| Fee for 10 Extended parts | about 31 per order |
| Setup, stencil, hand soldering | about 13.30 per order, plus 0.02 per hand-soldered joint |

So five boards are about 120 before the boards themselves and shipping.

You also need an 868 or 915 MHz antenna with an SMA plug for each board.

## 6. Checks on these files

| Check | Result |
| --- | --- |
| Schematic rules | 0 findings |
| Layout rules, open connections, schematic against board | 0 errors, 0, 0; 5 accepted silkscreen warnings ([why](../../../docs/validation.md)) |
| Package against board and schematic | pass; 44 parts placed, C14, C15 and J4 left out on purpose |
| Part numbers | no problem in 28 lines |
| Picture made from the Gerbers | same as the approved board; no opening shows bare board |

Finest details: lettering strokes 0.15 mm, gaps 0.17 mm. Range, antenna match and current draw are calculated or taken from data sheets, not measured.

## 7. First power-up

1. Look for solder bridges at J1 and U3.
2. Measure TP1 and TP2 against TP4: no short circuit.
3. Connect USB. PWR lights up. TP2 and TP3 read 3.2 to 3.4 V.
4. Flash `v2_node1` ([Getting started](../../../docs/getting-started.md)). ST lights up.
5. `wdb --serial <port> self-test`: both radios are reported as present.
6. Fit the antenna, then send the first LoRa packet.
