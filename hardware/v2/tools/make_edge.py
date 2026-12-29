#!/usr/bin/env python3
"""Exposed copper edge (Perri Engineering house geometry): mask openings as SVG and the stitching vias.
usage: SERVER_PYTHON make_edge.py ARTWORK_DIR      writes edge-front.svg, edge-back.svg, edge.json"""
import json, math, sys
import pcbnew
from pcbnew import SHAPE_POLY_SET, VECTOR2I
W, Hh, RAD = 79, 40, 2.5; F = 1e6
def rrect(d):
    r = max(RAD-d, 0.35); x0, y0, x1, y1 = d, d, W-d, Hh-d; p = []
    for cx, cy, a in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        p += [(cx+r*math.cos(math.radians(a+5*k)), cy+r*math.sin(math.radians(a+5*k))) for k in range(19)]
    return p
def poly(pts):
    s = SHAPE_POLY_SET(); s.NewOutline()
    for x, y in pts: s.Append(int(round(x*F)), int(round(y*F)))
    return s
box = lambda x0, y0, x1, y1: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def ring(a, b, cuts):
    s = poly(rrect(a)); s.BooleanSubtract(poly(rrect(b)))
    for c in cuts: s.BooleanSubtract(box(*c))
    return s
# Under a module or connector the copper goes on, the mask stays closed: open metal there would draw solder from the pads.
front = ring(0.30, 1.75, [(22.0, 0, 42.0, 2), (24.4, 38, 37.1, 40), (0, 14.6, 2, 25.4)])
# On the back only the legs of the USB shell (0.25 mm mask bridge) narrow the opening.
back = ring(0.30, 1.75, [(0.75, 14.9, 2, 16.45), (0.75, 23.55, 2, 25.1)])
def svg(s, fn):
    d = ''; bb = s.BBox()
    for i in range(s.OutlineCount()):
        for c in [s.Outline(i)] + [s.Hole(i, h) for h in range(s.HoleCount(i))]:
            d += 'M' + 'L'.join(f'{c.CPoint(k).x/F:.4f},{c.CPoint(k).y/F:.4f}' for k in range(c.PointCount())) + 'Z'
    open(fn, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{Hh}mm" viewBox="0 0 {W} {Hh}"><path fill="#000" fill-rule="evenodd" d="{d}"/></svg>')
    return [bb.GetX()/F, bb.GetY()/F, bb.GetWidth()/F]
out = sys.argv[1]; D = dict(front=svg(front, out+'/edge-front.svg'), back=svg(back, out+'/edge-back.svg'))
# vias: 0.8/0.5 mm on the centre line, even pitch on each side, one in every corner
i = 1.025; r = RAD-i; v = []
for (x0, y0), (x1, y1) in (((RAD, i), (W-RAD, i)), ((W-i, RAD), (W-i, Hh-RAD)), ((W-RAD, Hh-i), (RAD, Hh-i)), ((i, Hh-RAD), (i, RAD))):
    L = math.hypot(x1-x0, y1-y0); n = round(L/2.5); v += [(x0+(x1-x0)*k/n, y0+(y1-y0)*k/n) for k in range(n+1)]
q = r*math.cos(math.pi/4); v += [(RAD-q, RAD-q), (W-RAD+q, RAD-q), (W-RAD+q, Hh-RAD+q), (RAD-q, Hh-RAD+q)]
# pads that already join the layers or must not get a hole: x0, y0, x1, y1 with margin
skip = [(21.9, 0, 24.6, 2.1), (39.4, 0, 42.1, 2.1), (0, 14.5, 3.6, 16.9), (0, 23.1, 3.6, 25.5), (W-3.4, 16.3, W, 19.6), (W-3.4, 21.4, W, 24.7)]
D['vias'] = [[round(x, 3), round(y, 3)] for x, y in v if not any(a <= x <= c and b <= y <= d for a, b, c, d in skip)]
json.dump(D, open(out+'/edge.json', 'w')); print(len(v), 'places', len(D['vias']), 'vias', D['front'], D['back'])
