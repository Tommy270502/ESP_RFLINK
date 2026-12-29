#!/usr/bin/env python3
"""Symbols and footprints of the two radio modules, as calls for the KiCad MCP server.
usage: make_library.py HARDWARE_V2_DIR OUT.json
Sources: Ai-Thinker Ra-01SH Specification V1.1, sections 3, 4 and 6.2 (land pattern).
         Ebyte E01-ML01S User Manual, section 3 (size and pin definition)."""
import json, sys
root, out = sys.argv[1:3]
sym = f'{root}/libraries/ESP-RFLINK.kicad_sym'; pretty = f'{root}/libraries/ESP-RFLINK.pretty'
proj = f'{root}/ESP-RFLINK/ESP-RFLINK.kicad_pro'; g = 2.54

def pin(name, num, typ, x, y, a): return dict(name=name, number=str(num), type=typ, at=dict(x=round(x*g, 2), y=round(y*g, 2), angle=a), length=g)

# E01-ML01S: SPI on the left in the order of the ESP32 pins, supply on top, ground below
ml = [pin(n, k, t, -5, 3-i, 0) for i, (n, k, t) in enumerate([('IRQ', 7, 'output'), ('MISO', 6, 'tri_state'), ('MOSI', 5, 'input'), ('SCK', 4, 'input'), ('CSN', 3, 'input'), ('CE', 2, 'input')])]
ml += [pin('VCC', 1, 'power_in', 0, 6, 270), pin('GND', 8, 'power_in', 0, -5, 90)]
# Ra-01SH: control on the left, antenna and the open pins on the right
ra = [pin(n, k, t, -5, 4-i, 0) for i, (n, k, t) in enumerate([('BUSY', 10, 'output'), ('SCK', 12, 'input'), ('MISO', 13, 'tri_state'), ('MOSI', 14, 'input'), ('NSS', 15, 'input'), ('RESET', 4, 'input'), ('DIO1', 6, 'output')])]
ra += [pin('ANT', 1, 'passive', 5, 4, 180), pin('TXEN', 5, 'passive', 5, 1, 180), pin('RXEN', 11, 'passive', 5, 0, 180), pin('DIO2', 7, 'passive', 5, -1, 180), pin('DIO3', 8, 'passive', 5, -2, 180)]
ra += [pin('3V3', 3, 'power_in', 0, 7, 270)] + [pin('GND', k, 'power_in' if k == 2 else 'passive', x, -5, 90) for k, x in ((2, -1), (9, 0), (16, 1))]
def symbol(name, pins, top, bottom, fp, ds, desc, props):
    return dict(tool='create_symbol', args=dict(libraryPath=sym, name=name, referencePrefix='U', description=desc, datasheet=ds, footprint='ESP-RFLINK:'+fp, pins=pins,
        rectangles=[dict(x1=-4*g, y1=top*g, x2=4*g, y2=bottom*g, fill='background')], properties=props))

# --- footprints. y grows downwards, antenna end up (Ebyte) / pin 1 top left (Ai-Thinker)
# Ebyte: 12 x 19 mm, eight pads, 1.27 mm pitch, 0.9 x 1.9 mm on the module. The land reaches 0.6 mm outside for the solder fillet.
# Their drawing shows the antenna at the bottom and, from the top, pins 8..1 left to right: turned by 180 degrees that is 1..8.
mlp = [dict(number=str(i+1), type='smd', shape='rect', at=dict(x=round(-4.445+1.27*i, 3), y=8.85), size=dict(w=0.8, h=2.5)) for i in range(8)]
# Ai-Thinker land pattern: inner gap 13.8284, pads 1.5358 x 1.0, pitch 2.0, first pad centre 1.5 below the top edge; pad 1 is 2.262 x 1.27.
c = 13.8284/2+1.5358/2
rap = [dict(number='1', type='smd', shape='rect', at=dict(x=round(-(c+1.5358/2)+2.262/2, 3), y=-7), size=dict(w=2.262, h=1.27))]
rap += [dict(number=str(i+1), type='smd', shape='rect', at=dict(x=-round(c, 3), y=-7+2*i), size=dict(w=1.536, h=1.0)) for i in range(1, 8)]
rap += [dict(number=str(i+9), type='smd', shape='rect', at=dict(x=round(c, 3), y=7-2*i), size=dict(w=1.536, h=1.0)) for i in range(8)]
def box(x1, y1, x2, y2, w): return dict(x1=x1, y1=y1, x2=x2, y2=y2, width=w)
# The silkscreen box stays clear of the pads and inside the board edge; its long sides lie under the module.
def foot(name, pads, desc, w, h, cx, cy1, cy2, silk):
    return dict(tool='create_footprint', args=dict(libraryPath=pretty, name=name, description=desc, tags='RF module', pads=pads,
        courtyard=box(-cx, cy1, cx, cy2, 0.05), silkscreen=box(*silk, 0.12), overwrite=True, fabLayer=box(-w/2, -h/2, w/2, h/2, 0.1)))
P = lambda l, m, mf: dict(LCSC=l, MPN=m, Manufacturer=mf, JLCPCB_Library='Extended')
calls = [dict(tool='create_project', args=dict(path=f'{root}/ESP-RFLINK', name='ESP-RFLINK', paper='A3')),
  symbol('E01-ML01S', ml, 4, -3, 'Ebyte_E01-ML01S', 'https://www.cdebyte.com/products/E01-ML01S', 'nRF24L01P 2.4 GHz module, 0 dBm, PCB antenna, 12 x 19 mm', P('C108546', 'E01-ML01S', 'Chengdu Ebyte')),
  symbol('Ra-01SH', ra, 5, -3, 'Ai-Thinker_Ra-01SH', 'https://docs.ai-thinker.com/en/Ra-01SH/', 'SX1262 LoRa and FSK module, 803 to 930 MHz, +22 dBm', P('C2764087', 'Ra-01SH', 'Ai-Thinker')),
  foot('Ebyte_E01-ML01S', mlp, 'Ebyte E01-ML01S, antenna end at the top (last 4.4 mm), user manual section 3', 12, 19, 6.3, -9.8, 10.35, (-6.12, -4.7, 6.12, 7.3)),
  foot('Ai-Thinker_Ra-01SH', rap, 'Ai-Thinker Ra-01SH, specification V1.1 section 6.2', 16, 17, 8.7, -8.8, 8.8, (-5.9, -8.62, 5.9, 8.62)),
  dict(tool='register_symbol_library', args=dict(libraryPath=sym, libraryName='ESP-RFLINK', scope='project', projectPath=proj)),
  dict(tool='register_footprint_library', args=dict(libraryPath=pretty, libraryName='ESP-RFLINK', scope='project', projectPath=proj)),
  dict(tool='validate_symbol_library', args=dict(libraryPath=sym))]
json.dump(calls, open(out, 'w'), indent=1)
