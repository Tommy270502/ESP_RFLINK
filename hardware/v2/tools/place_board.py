#!/usr/bin/env python3
"""Outline, stackup, net classes and placement of ESP-RFLINK V2, as calls for the KiCad MCP server.
usage: place_board.py HARDWARE_V2_DIR OUT.json       Board millimetres; (0, 0) is the top left corner.
Reasons for the arrangement: docs/design-spec.md, section 7."""
import json, sys
root, out = sys.argv[1:3]
B = f'{root}/ESP-RFLINK/ESP-RFLINK.kicad_pcb'; S = B.replace('_pcb', '_sch'); O = (100, 60); W, Hh = 79, 40
EX, LX, LY = 32, 55, 13.5          # ESP32 centre x, LoRa module centre
NX = EX-1.27                       # nRF24 module: its SPI pins sit exactly below the ESP32's
PL = {
 # radios: antenna ends beyond the board edge, on opposite sides (ESP32 hardware design guidelines, module placement)
 'U3': (EX, 6.75, 0), 'U4': (NX, Hh-5.1, 180), 'U5': (LX, LY, 180), 'J2': (W-4.2, LY+7, 270),
 'C14': (65, LY+7.48, 270), 'R11': (67.2, LY+7, 0), 'C15': (69.4, LY+7.48, 270), 'C13': (65, LY+3, 0), 'C12': (65.3, LY+4.4, 0),
 'C7': (18.35, 2.85, 180), 'C8': (21.1, 2.76, 180), 'C9': (21.1, 4.03, 180), 'C11': (38.4, 26.05, 0), 'C10': (38.65, 27.6, 0),
 'FB1': (44, 26.6, 180), 'C6': (40.9, 26.6+2.6, 180),
 # USB: connector, protection, controller in one line
 'J1': (3.1, 20, 270), 'U1': (12.5, 20.1, 0), 'R1': (9.9, 17.4, 0), 'R2': (9.9, 22.7, 0), 'F1': (10.6, 26.3, 270), 'D1': (6.3, 28.4, 180), 'C1': (7.0, 30.8, 180),
 # converter after TI SLVSDG1C figure 20: input capacitors left, coil right, feedback below
 'U2': (14.5, 33, 180), 'C3': (11.4, 32.05, 180), 'C2': (11.1, 30.5, 180), 'L1': (19.6, 31.3, 0), 'C4': (18.3, 36.2, 270), 'C5': (21, 36.2, 270), 'R3': (13.87, 35.7, 180), 'R4': (13.87, 36.8, 0),
 # people: lights and header left, buttons and Qwiic right
 'J4': (5.6, 12.4, 90), 'J3': (46, 35.1, 0), 'R12': (45.99, 29.5, 0), 'R13': (48.01, 29.5, 180), 'SW1': (56.5, 34, 0), 'SW2': (66.5, 34, 0), 'R5': (56.5, 29.8, 180), 'R6': (66.5, 29.8, 180),
 'TP1': (15.2, 26.2, 0), 'TP2': (21.5, 26.6, 0), 'TP3': (41, 32.2, 0), 'TP4': (49.7, 26.2, 0),
 'H1': (3.6, 3.6, 0), 'H2': (W-3.6, 3.6, 0), 'H3': (3.6, Hh-3.6, 0), 'H4': (W-3.6, Hh-3.6, 0)}
for i, (d, r) in enumerate((('D2', 'R7'), ('D3', 'R8'), ('D4', 'R9'), ('D5', 'R10'))):
    PL[d] = (7.9+2.5*i, 3.5, 270); PL[r] = (7.9+2.5*i, 6.2, 90)
if __name__ == '__main__':
    # U4 and U5 come fresh from the project library each time
    calls = [dict(tool='open_project', args=dict(filename=B.replace('_pcb', '_pro')))] + [dict(tool='delete_component', args=dict(reference=r)) for r in ('U4', 'U5')] + [dict(tool='sync_schematic_to_board', args=dict(schematicPath=S, boardPath=B, replaceFootprints=True)),
     dict(tool='setup_board', args=dict(boardPath=B, size=[W, Hh], cornerRadius=2.5, origin=list(O), layers=4, fab='jlcpcb_4layer', classes=[
        dict(name='Power', nets=['VBUS', '+5V', '+3V3', '+3V3_RF', '/SW', 'GND'], trackWidth=0.4, clearance=0.15, viaDiameter=0.6, viaDrill=0.3),
        dict(name='RF_50R', nets=['/RF_ANT', '/RF_SMA'], trackWidth=0.33, clearance=0.3)])),
     dict(tool='set_design_rules', args=dict(copperEdgeClearance=0.2, maxTraceBend=45, traceBendExempt=['Power', 'USB_90R_DIFF'])),
     dict(tool='apply_stackup', args=dict(boardPath=B, recipe='JLC04161H-7628', finish='HAL lead-free', maskColor='Black', overwrite=True)),
     dict(tool='batch_move_components', args=dict(moves={k: dict(x=O[0]+x, y=O[1]+y, unit='mm', rotation=r) for k, (x, y, r) in PL.items()}))]
    for a in (dict(targetOhm=50), dict(targetOhm=90, gapMm=0.15), dict(targetOhm=90, gapMm=0.2)): calls.append(dict(tool='calculate_impedance', args=dict(boardPath=B, layer='F.Cu', **a)))
    calls += [dict(tool='check_courtyard_overlaps', args=dict(boardPath=B))]
    json.dump(calls, open(out, 'w'), indent=1)
