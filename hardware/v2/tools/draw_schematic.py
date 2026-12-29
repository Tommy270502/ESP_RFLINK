#!/usr/bin/env python3
"""Draws the ESP-RFLINK V2 schematic as calls for the KiCad MCP server.
usage: draw_schematic.py SHEET.kicad_sch OUT.json      (also writes OUT.json.nets, the intended netlist)
All positions are in units of 2.54 mm."""
import json, sys
S, out = sys.argv[1:3]; g = 2.54
C = []; W = []; T = []; L = []; NC = []; want = {}; PROP = {}; FLAG = {}
r2 = lambda v: round(v, 2)
P = lambda x, y: [r2(x*g), r2(y*g)]
UR = 'UNI-ROYAL'; SE = 'Samsung Electro-Mechanics'
R0 = 'Resistor_SMD:R_0402_1005Metric'; C4 = 'Capacitor_SMD:C_0402_1005Metric'; C6 = 'Capacitor_SMD:C_0603_1608Metric'; C8 = 'Capacitor_SMD:C_0805_2012Metric'
# value: footprint, LCSC, MPN, maker, JLCPCB class
PN = {'0': (R0, 'C17168', '0402WGF0000TCE', UR, 'Basic'), '1k': (R0, 'C11702', '0402WGF1001TCE', UR, 'Basic'), '2.2k': (R0, 'C25879', '0402WGF2201TCE', UR, 'Basic'),
 '5.1k': (R0, 'C25905', '0402WGF5101TCE', UR, 'Basic'), '10k': (R0, 'C25744', '0402WGF1002TCE', UR, 'Basic'), '22k': (R0, 'C25768', '0402WGF2202TCE', UR, 'Basic'), '100k': (R0, 'C25741', '0402WGF1003TCE', UR, 'Basic'),
 '100n': (C4, 'C1525', 'CL05B104KO5NNNC', SE, 'Basic'), '1u': (C4, 'C52923', 'CL05A105KA5NQNC', SE, 'Basic'), '4.7u': (C6, 'C19666', 'CL10A475KO8NNNC', SE, 'Basic'),
 '10u': (C6, 'C19702', 'CL10A106KP8NNNC', SE, 'Basic'), '22u': (C8, 'C45783', 'CL21A226MAQNNNE', SE, 'Basic'), 'DNP': (C4, '', '', '', '')}
def part(sym, ref, val, x, y, fp=None, rot=0, **k):
    d = dict(symbol=sym, value=val, position=P(x, y), rotation=rot, includePins=False, **k)
    if ref: d['reference'] = ref
    if fp: d['footprint'] = fp
    C.append(d); return ref
def pw(n, x, y, rot=0): part('power:'+n, None, n, x, y, rot=rot)
def wire(*p):
    for a, b in zip(p, p[1:]): W.append([P(*a), P(*b)])
def lab(n, x, y, o=0): L.append(dict(netName=n, position=P(x, y), orientation=o))
def text(s, x, y, size=1.27, bold=False): T.append(dict(text=s, position=P(x, y), fontSize=size, bold=bold))
def head(s, x, y): text(s, x, y, 2.54, True)
def on(n, *pins): want.setdefault(n, set()).update(pins)
def rc(ref, val, x, y, rot=0):
    fp, l, m, mf, c = PN[val]; part('Device:'+ref[0], ref, val, x, y, fp, rot)
    if l: PROP[ref] = (l, m, mf, c)
    return ref
def chip(sym, ref, val, x, y, fp, lcsc, mf, cls='Extended', rot=0, mpn=None):
    part(sym, ref, val, x, y, fp, rot); PROP[ref] = (lcsc, mpn or val, mf, cls); return ref
def cap(ref, val, x, y, net):          # hangs from the line at y
    rc(ref, val, x, y+1.5); pw('GND', x, y+3); on(net, ref+'.1'); on('GND', ref+'.2')

# ------------------------------------------------------------------ USB-C input
head('USB-C input: 5 V, 500 mA', 8, 11)
text('5.1k on each CC line: the board is a USB 2.0 device and takes 5 V from any port (USB Type-C 2.x, 4.5.1.2).\nF1 trips on a short circuit, D1 clamps spikes. Together 5.8 uF at the input, the USB limit is 10 uF.', 8, 13)
J = 'J1'; chip('Connector:USB_C_Receptacle_USB2.0_16P', J, 'TYPE-C-31-M-12', 16, 30, 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948', 'Korean Hroparts Elec')
wire((22, 24), (24, 24), (24, 21), (38, 21), (45, 21), (51.5, 21)); part('power:PWR_FLAG', None, 'PWR_FLAG', 38, 21); pw('VBUS', 24, 21); on('VBUS', *[f'{J}.{p}' for p in ('A4', 'A9', 'B4', 'B9')], 'U1.5', 'F1.1')
rc('R1', '5.1k', 32, 30.5); wire((22, 26), (32, 26), (32, 29)); lab('CC1', 24, 26); wire((32, 32), (32, 41)); pw('GND', 32, 41)
rc('R2', '5.1k', 29, 30.5); wire((22, 27), (29, 27), (29, 29)); lab('CC2', 24, 27); wire((29, 32), (29, 41)); pw('GND', 29, 41)
on('CC1', J+'.A5', 'R1.1'); on('CC2', J+'.B5', 'R2.1'); on('GND', 'R1.2', 'R2.2')
for y, n in ((29, 'USB_D_N'), (30, 'USB_D_N'), (31, 'USB_D_P'), (32, 'USB_D_P')): wire((22, y), (23, y)); lab(n, 23, y)
on('USB_D_N', J+'.A7', J+'.B7'); on('USB_D_P', J+'.A6', J+'.B6'); NC += [(J, 'A8'), (J, 'B8')]
for x in (13, 16): wire((x, 39), (x, 41)); pw('GND', x, 41)
on('GND', *[f'{J}.{p}' for p in ('A1', 'A12', 'B1', 'B12', 'SH')])
chip('Power_Protection:USBLC6-2SC6', 'U1', 'USBLC6-2SC6', 45, 33, 'Package_TO_SOT_SMD:SOT-23-6', 'C7519', 'STMicroelectronics')
wire((45, 21), (45, 31)); wire((45, 36), (45, 41)); pw('GND', 45, 41); on('GND', 'U1.2')
for y, n, a, b in ((33, 'USB_D_N', '1', '6'), (34, 'USB_D_P', '3', '4')):
    wire((43, y), (42, y)); lab(n, 42, y, 180); wire((47, y), (48, y)); lab(n, 48, y); on(n, 'U1.'+a, 'U1.'+b)
chip('Device:Polyfuse', 'F1', '750mA', 53, 21, 'Fuse:Fuse_1206_3216Metric', 'C99563', 'Littelfuse', rot=90, mpn='1206L075THYR')
wire((54.5, 21), (58, 21), (63, 21), (67, 21)); pw('+5V', 63, 21); part('power:PWR_FLAG', None, 'PWR_FLAG', 67, 21); on('+5V', 'F1.2')
chip('Diode:SMF5V0A', 'D1', 'SMF5.0A', 58, 22.5, 'Diode_SMD:D_SMF', 'C19077497', 'hongjiacheng', 'Preferred', 270); pw('GND', 58, 24); on('+5V', 'D1.1'); on('GND', 'D1.2')
cap('C1', '1u', 63, 21, '+5V')

# ------------------------------------------------------------------ 3.3 V
head('3.3 V supply, 2 A', 76, 11)
text('0.6 V x (1 + 100k / 22k) = 3.33 V. Worst case at the same time: ESP32-S3 355 mA, LoRa 140 mA, nRF24 13 mA, Qwiic 100 mA, lights 5 mA = 0.61 A.\nThat is 0.45 A from USB at 90 %. The first board had a 300 mA linear regulator here. TI SLVSDG1C section 8.2.', 76, 13)
chip('Regulator_Switching:TLV62569DBV', 'U2', 'TLV62569DBVR', 92, 24, 'Package_TO_SOT_SMD:SOT-23-5', 'C141836', 'Texas Instruments')
wire((80, 23), (84, 23), (87, 23), (89, 23)); wire((87, 23), (87, 24), (89, 24)); pw('+5V', 80, 23); on('+5V', 'U2.4', 'U2.1')
cap('C2', '4.7u', 80, 23, '+5V'); cap('C3', '100n', 84, 23, '+5V'); pw('GND', 92, 27); on('GND', 'U2.2')
chip('Device:L', 'L1', '2.2u', 98.5, 23, 'Inductor_SMD:L_Changjiang_FNR4030S', 'C167869', 'Changjiang', rot=90, mpn='FNR4030S2R2MT')
wire((95, 23), (97, 23)); lab('SW', 95.5, 23); on('SW', 'U2.3', 'L1.1')
wire((100, 23), (104, 23), (109, 23), (113, 23), (119, 23)); pw('+3V3', 119, 23); part('power:PWR_FLAG', None, 'PWR_FLAG', 113, 23); on('+3V3', 'L1.2')
rc('R3', '100k', 104, 24.5); rc('R4', '22k', 104, 28.5); wire((104, 26), (104, 27)); wire((95, 24), (96, 24), (96, 26), (104, 26)); lab('FB', 98, 26); pw('GND', 104, 30)
on('+3V3', 'R3.1'); on('FB', 'U2.5', 'R3.2', 'R4.1'); on('GND', 'R4.2')
cap('C4', '22u', 109, 23, '+3V3'); cap('C5', '22u', 113, 23, '+3V3')

head('Radio supply', 126, 17)
text('FB1 keeps the switching ripple of U2 away from both radios\n(Ra-01SH specification 6.4: 30 mV at most).', 126, 19)
chip('Device:FerriteBead', 'FB1', '120R 2A', 130, 23, 'Inductor_SMD:L_0603_1608Metric', 'C14709', 'Murata', 'Basic', 90, 'BLM18PG121SN1D')
wire((126, 23), (128.5, 23)); pw('+3V3', 126, 23); on('+3V3', 'FB1.1')
wire((131.5, 23), (136, 23), (139, 23), (142, 23)); part('power:PWR_FLAG', None, 'PWR_FLAG', 139, 23); lab('+3V3_RF', 142, 23); on('+3V3_RF', 'FB1.2')
cap('C6', '10u', 136, 23, '+3V3_RF')

# ------------------------------------------------------------------ controller
head('ESP32-S3: Wi-Fi, Bluetooth LE, USB', 8, 47)
text('8 MB flash, 2 MB PSRAM. Each radio has its own SPI bus, so both can work at the same time.\nIO35 to IO37 stay open: modules with 8 MB PSRAM use them inside, so those fit as well.\nIO3, IO45 and IO46 are boot straps and stay open.', 8, 50)
U = 'U3'; chip('RF_Module:ESP32-S3-WROOM-1', U, 'ESP32-S3-WROOM-1-N8R2', 38, 72, 'RF_Module:ESP32-S3-WROOM-1', 'C2913204', 'Espressif Systems')
left = {63: ('EN', 3), 65: ('BOOT', 27), 66: ('LORA_RST', 39), 67: ('LORA_DIO1', 38), 69: ('LED_TX', 4), 70: ('LED_RX', 5), 71: ('LED_STATUS', 6), 72: ('EXP_IO7', 7), 73: ('EXP_IO8', 12),
        74: ('NRF_IRQ', 17), 75: ('NRF_MISO', 18), 76: ('NRF_MOSI', 19), 77: ('NRF_SCK', 20), 78: ('NRF_CSN', 21), 79: ('NRF_CE', 22)}
right = {63: ('UART_TX', 37), 64: ('UART_RX', 36), 65: ('EXP_IO17', 10), 66: ('EXP_IO18', 11), 67: ('USB_D_N', 13), 68: ('USB_D_P', 14), 73: ('LORA_NSS', 31), 74: ('LORA_MOSI', 32), 75: ('LORA_MISO', 33),
         76: ('LORA_SCK', 34), 77: ('LORA_BUSY', 35), 80: ('I2C_SDA', 24), 81: ('I2C_SCL', 25)}
for y, (n, p) in left.items(): wire((32, y), (30, y)); lab(n, 30, y, 180); on(n, f'{U}.{p}')
for y, (n, p) in right.items(): wire((44, y), (46, y)); lab(n, 46, y); on(n, f'{U}.{p}')
NC += [(U, str(p)) for p in (15, 8, 9, 23, 28, 29, 30, 26, 16)]
wire((38, 61), (38, 58), (18, 58), (14, 58)); pw('+3V3', 14, 58); on('+3V3', U+'.2'); pw('GND', 38, 83); on('GND', U+'.1', U+'.40', U+'.41')
cap('C7', '22u', 14, 58, '+3V3'); cap('C8', '100n', 18, 58, '+3V3')

head('Reset and boot', 58, 47)
text('Hold BOOT, press RESET: download mode.\nBOOT is a free button for the firmware afterwards.', 58, 49)
def button(ref, r, x, net, c=None):
    rc(r, '10k', x, 55.5); pw('+3V3', x, 54); on('+3V3', r+'.1'); on(net, r+'.2', ref+'.1'); on('GND', ref+'.2'); e = x+8 if c else x+4
    wire(*([(x-2, 57), (x, 57)] + ([(x+4, 57)] if c else []) + [(e, 57)])); lab(net, x-2, 57, 180)
    if c: cap(c, '1u', x+4, 57, net)
    chip('Switch:SW_Push', ref, 'TS-1187A', e, 59, 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'C318884', 'XKB Connection', 'Basic', 270, 'TS-1187A-B-A-B'); pw('GND', e, 61)
button('SW1', 'R5', 62, 'EN', 'C9'); button('SW2', 'R6', 79, 'BOOT')

head('Lights', 58, 67)
for y, d, r, n, col in ((71, 'D2', 'R7', '+3V3', 'white'), (74, 'D3', 'R8', 'LED_STATUS', 'white'), (77, 'D4', 'R9', 'LED_RX', 'yellow'), (80, 'D5', 'R10', 'LED_TX', 'red')):
    rc(r, '1k', 67, y, 90); wire((63.5, y), (65.5, y)); pw(n, 63.5, y) if n == '+3V3' else lab(n, 63.5, y, 180); on(n, r+'.1')
    l = {'white': ('C2290', 'KT-0603W', 'Hubei KENTO', 'Basic'), 'yellow': ('C89811', 'NCD0603Y2', 'Foshan NationStar', 'Preferred'), 'red': ('C2286', 'KT-0603R', 'Hubei KENTO', 'Basic')}[col]
    part('Device:LED', d, col, 73, y, 'LED_SMD:LED_0603_1608Metric', 180); PROP[d] = l; wire((68.5, y), (71.5, y)); wire((74.5, y), (76, y)); pw('GND', 76, y, 90); on('~'+d, r+'.2', d+'.2'); on('GND', d+'.1')
    text({'D2': 'power', 'D3': 'status', 'D4': 'packet received', 'D5': 'packet sent'}[d], 79, y+.2)

# ------------------------------------------------------------------ radios
head('2.4 GHz radio: nRF24L01P', 90, 47)
text('Ebyte E01-ML01S, user manual section 3. 0 dBm, antenna on the module.', 90, 49)
chip('ESP-RFLINK:E01-ML01S', 'U4', 'E01-ML01S', 104, 65, 'ESP-RFLINK:Ebyte_E01-ML01S', 'C108546', 'Chengdu Ebyte')
for y, n, p in ((62, 'NRF_IRQ', 7), (63, 'NRF_MISO', 6), (64, 'NRF_MOSI', 5), (65, 'NRF_SCK', 4), (66, 'NRF_CSN', 3), (67, 'NRF_CE', 2)): wire((99, y), (97, y)); lab(n, 97, y, 180); on(n, f'U4.{p}')
wire((104, 59), (104, 55), (110, 55), (114, 55), (116, 55)); lab('+3V3_RF', 116, 55); on('+3V3_RF', 'U4.1'); cap('C10', '10u', 110, 55, '+3V3_RF'); cap('C11', '100n', 114, 55, '+3V3_RF'); pw('GND', 104, 70); on('GND', 'U4.8')

head('Long-range radio: SX1262, 868 and 915 MHz', 124, 47)
text('Ai-Thinker Ra-01SH, specification V1.1 section 6.1. The module drives its antenna\nswitch from DIO2 inside; TXEN, RXEN, DIO2 and DIO3 stay open. It has a crystal, no TCXO.', 124, 49)
chip('ESP-RFLINK:Ra-01SH', 'U5', 'Ra-01SH', 136, 67, 'ESP-RFLINK:Ai-Thinker_Ra-01SH', 'C2764087', 'Ai-Thinker')
for y, n, p in ((63, 'LORA_BUSY', 10), (64, 'LORA_SCK', 12), (65, 'LORA_MISO', 13), (66, 'LORA_MOSI', 14), (67, 'LORA_NSS', 15), (68, 'LORA_RST', 4), (69, 'LORA_DIO1', 6)): wire((131, y), (130, y)); lab(n, 130, y, 180); on(n, f'U5.{p}')
wire((136, 60), (136, 55), (130, 55), (126, 55), (125, 55)); lab('+3V3_RF', 125, 55, 90); on('+3V3_RF', 'U5.3'); cap('C12', '10u', 130, 55, '+3V3_RF'); cap('C13', '100n', 126, 55, '+3V3_RF')
wire((135, 72), (136, 72), (137, 72)); pw('GND', 136, 72); on('GND', 'U5.2', 'U5.9', 'U5.16'); NC += [('U5', p) for p in ('5', '11', '7', '8')]
wire((141, 63), (144, 63), (146.5, 63)); lab('RF_ANT', 141, 63); rc('R11', '0', 148, 63, 90); wire((149.5, 63), (152, 63), (155, 63)); lab('RF_SMA', 150, 63)
for c, x, n in (('C14', 144, 'RF_ANT'), ('C15', 152, 'RF_SMA')): rc(c, 'DNP', x, 64.5); pw('GND', x, 66); on(n, c+'.1'); on('GND', c+'.2'); FLAG[c] = dict(dnp=True, inBom=False, inPosFiles=False)
chip('Connector:Conn_Coaxial', 'J2', 'SMA', 157, 63, 'Connector_Coaxial:SMA_BAT_Wireless_BWSMA-KWE-Z001', 'C496551', 'BAT WIRELESS', mpn='BWSMA-KWE-Z001'); pw('GND', 157, 65); on('RF_ANT', 'U5.1', 'R11.1'); on('RF_SMA', 'R11.2', 'J2.1'); on('GND', 'J2.2')
text('R11, C14 and C15 are places for antenna matching.\nNever transmit without an antenna on J2.', 142, 70)

# ------------------------------------------------------------------ connectors
head('Qwiic: I2C sensors and displays', 90, 77)
Q = 'J3'; chip('Connector_Generic_MountingPin:Conn_01x04_MountingPin', Q, 'Qwiic', 108, 87, 'Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal', 'C160404', 'JST', mpn='SM04B-SRSS-TB(LF)(SN)')
wire((106, 86), (104, 86)); pw('GND', 104, 86, 270); on('GND', Q+'.1', Q+'.MP'); pw('GND', 108, 91)
wire((106, 87), (100, 87), (100, 82), (96, 82), (92, 82)); pw('+3V3', 92, 82); on('+3V3', Q+'.2', 'R12.1', 'R13.1')
rc('R12', '2.2k', 92, 83.5); rc('R13', '2.2k', 96, 83.5); wire((92, 85), (92, 88)); wire((96, 85), (96, 89))
wire((106, 88), (92, 88), (90, 88)); lab('I2C_SDA', 90, 88, 180); wire((106, 89), (96, 89), (90, 89)); lab('I2C_SCL', 90, 89, 180); on('I2C_SDA', Q+'.3', 'R12.2'); on('I2C_SCL', Q+'.4', 'R13.2')

head('Expansion header', 124, 77)
text('Not fitted. IO7 and IO8 can measure voltages.', 124, 79)
X = 'J4'; part('Connector_Generic:Conn_02x05_Odd_Even', X, 'Expansion', 136, 87, 'Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical'); FLAG[X] = dict(dnp=True, inBom=False, inPosFiles=False)
wire((134, 85), (130, 85), (130, 83)); pw('+3V3', 130, 83); wire((139, 85), (143, 85), (143, 83)); pw('+5V', 143, 83); on('+3V3', X+'.1'); on('+5V', X+'.2')
wire((134, 86), (126, 86)); pw('GND', 126, 86, 270); wire((139, 86), (147, 86)); pw('GND', 147, 86, 90); on('GND', X+'.3', X+'.4')
for y, a, b, p in ((87, 'UART_TX', 'UART_RX', 5), (88, 'EXP_IO18', 'EXP_IO8', 7), (89, 'EXP_IO17', 'EXP_IO7', 9)): wire((134, y), (132, y)); lab(a, 132, y, 180); wire((139, y), (141, y)); lab(b, 141, y); on(a, f'{X}.{p}'); on(b, f'{X}.{p+1}')

head('Test points and mounting holes', 8, 90); text('The bare copper edge is ground; metal screws touch it.', 38, 99)
for i, n in enumerate(('+5V', '+3V3', '+3V3_RF', 'GND')):
    x = 11+7*i; part('Connector:TestPoint', f'TP{i+1}', n, x, 95, 'TestPoint:TestPoint_Pad_D1.5mm'); FLAG[f'TP{i+1}'] = dict(inBom=False, inPosFiles=False); wire((x, 95), (x, 97)); on(n, f'TP{i+1}.1')
    lab(n, x, 97, 270) if n == '+3V3_RF' else pw(n, x, 97, 0 if n == 'GND' else 180)
for i in range(4):
    x = 40+6*i; part('Mechanical:MountingHole', f'H{i+1}', 'M2.5', x, 95, 'MountingHole:MountingHole_2.7mm_M2.5'); FLAG[f'H{i+1}'] = dict(inBom=False, inPosFiles=False)
wire((66, 95), (66, 97)); part('power:PWR_FLAG', None, 'PWR_FLAG', 66, 95); pw('GND', 66, 97)

ed = {}
for c in C:
    r = c.get('reference')
    if not r: continue
    e = {}
    if r in PROP: e['properties'] = dict(zip(('LCSC', 'MPN', 'Manufacturer', 'JLCPCB_Library'), PROP[r]))
    e.update(FLAG.get(r, {}))
    if e: ed[r] = e
pos = lambda x, y: {'fieldPositions': {k: {'x': r2(x*g), 'y': r2((y+i)*g), 'justify': 'left'} for i, k in enumerate(('Reference', 'Value'))}}
t = lambda tool, **a: dict(tool=tool, args=dict(schematicPath=S, **a))
calls = [t('set_schematic_title_block', title='ESP-RFLINK V2: USB radio bridge', date='2026-12-29', revision='2.0', company='Thomas S. Perri'),
  t('batch_add_components', components=C), t('batch_add_wires', wires=W, snapToPins=False)] + [t('add_schematic_net_label', **l) for l in L] + [t('add_schematic_text', **x) for x in T] + [
  t('batch_add_no_connects', pins=[dict(componentRef=a, pinName=b) for a, b in NC]), t('batch_edit_schematic_components', components=ed), t('autoplace_schematic_fields'),
  t('batch_edit_schematic_components', components={'U3': pos(25, 59.6), 'U4': pos(94, 59.4), 'U5': pos(127, 60.4), 'J4': pos(135, 81)})]
json.dump(calls, open(out, 'w'), indent=1); json.dump(dict(rails=[(k, sorted(v)) for k, v in want.items()], nc=NC), open(out+'.nets', 'w'), indent=0)
print(len(C), 'symbols', len(W), 'wires', len(want), 'nets', len(NC), 'open pins')
