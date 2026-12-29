"""3D models that KiCad's library lacks. Run: OUT=<dir> freecadcmd -c "exec(open('make_3d_models.py').read())"
x, y as in the footprint (y down). Outlines come from the footprints; heights marked ~ are typical, not from a drawing.
SW_Push_XKB_TS-1187A.step is the model made for AcousticCam."""
import FreeCAD, Part, Import, os
V=FreeCAD.Vector; OUT=os.environ['OUT']
BLK=(.10,.10,.11,1.); MET=(.62,.62,.64,1.); GLD=(.85,.68,.28,1.); WHT=(.92,.91,.86,1.); GRN=(.07,.20,.14,1.); BLU=(.06,.09,.16,1.); LT=(.86,.86,.86,1.); BRN=(.45,.33,.22,1.)
def box(x1,y1,x2,y2,z1,z2): return Part.makeBox(abs(x2-x1),abs(y2-y1),z2-z1,V(min(x1,x2),-max(y1,y2),z1))
def cyl(x,y,r,z1,z2): return Part.makeCylinder(r,z2-z1,V(x,-y,z1))
def ycyl(x,z,r,y1,y2): return Part.makeCylinder(r,abs(y2-y1),V(x,-max(y1,y2),z),V(0,1,0))
def union(l): return l[0].fuse(l[1:]).removeSplitter() if len(l)>1 else l[0]
def comp(l): return Part.makeCompound(l)
def slot(w,h,y1,y2,z):  # rounded rectangle along y
    r=h/2; return union([ycyl(-w/2+r,z,r,y1,y2),ycyl(w/2-r,z,r,y1,y2),box(-w/2+r,y1,w/2-r,y2,z-r,z+r)])
def save(name,parts):
    d=FreeCAD.newDocument('m'); out=[]
    for i,(s,c) in enumerate(parts):
        o=d.addObject('Part::Feature','P%d'%i); o.Shape=s; out.append((o,[c]*len(s.Faces)))
    d.recompute(); Import.export(out,os.path.join(OUT,name+'.step')); FreeCAD.closeDocument(d.Name)
# HRO TYPE-C-31-M-12: shell 8.94 x 7.3 x 3.16, opening towards +y
sh=slot(8.94,3.16,-3.65,3.65,1.63).cut(slot(8.34,2.56,-3.2,3.7,1.63))
save('USB_C_HRO_TYPE-C-31-M-12',[(sh,MET),(box(-3.35,-3.2,3.35,2.9,1.28,1.98),BLK),(box(-3.6,-4.0,3.6,-3.2,.1,2.6),BLK),
  (comp([box(-2.75+.5*i-.13,-1,-2.75+.5*i+.13,2.6,1.98,2.0) for i in range(12)]+[box(-3.25+.5*i-.12,-4.7,-3.25+.5*i+.12,-3.9,0,.15) for i in range(14)]),GLD),
  (comp([box(s*4.17,y-h,s*4.47,y+h,-1.2,1.6) for s in(-1,1) for y,h in((-3.13,.75),(1.05,.5))]),MET)])
# BAT Wireless BWSMA-KWE-Z001: edge SMA, body 6 x 6, thread to y=-11.5, axis ~3.6 above the board
z=3.6; barrel=[ycyl(0,z,2.9,-11.5,-4.4)]+[ycyl(0,z,3.12,-11.1+.8*i,-10.7+.8*i) for i in range(8)]
save('SMA_BWSMA-KWE-Z001',[(union([box(-3,-3,3,3,.3,6.6),box(-3.2,-4.5,3.2,-3,.3,6.8)]+barrel).cut(ycyl(0,z,2.05,-11.6,-6)),GLD),(ycyl(0,z,2.05,-9.6,-6),WHT),(ycyl(0,z,.62,-11,-6),GLD),
  (comp([box(x-.5,y-.5,x+.5,y+.5,-2.2,.4) for x in(-2.55,2.55) for y in(-2.55,2.55)]+[cyl(0,0,.45,-2.2,.4)]),GLD)])
# Ai-Thinker Ra-01SH: 16 x 17 x ~3.2, shield can
save('Ai-Thinker_Ra-01SH',[(box(-8,-8.5,8,8.5,.02,.82),BLU),(box(-6.3,-7.4,6.3,6.6,.82,3.2),MET),
  (comp([box(s*7.2,-7+2*i-.45,s*8.02,-7+2*i+.45,0,.86) for s in(-1,1) for i in range(8)]),GLD)])
# Ebyte E01-ML01S: 12 x 19 x ~2.4, antenna trace at the -y end
y0=-9.1; ant=[box(-5.2,y0,5.2,y0+.5,.8,.83)]+[box(-5.2+1.3*i-.25*0,y0,-5.2+1.3*i+.4,y0+3.2,.8,.83) for i in range(9)]
save('Ebyte_E01-ML01S',[(box(-6,-9.5,6,9.5,.02,.8),BLK),(comp(ant),GLD),(box(-2.6,-1.4,1.4,2.6,.8,1.65),BLK),(cyl(-2.1,-.9,.2,1.65,1.66),LT),(box(-5.4,2.8,-2.2,5.3,.8,1.6),MET),
  (comp([box(x,y,x+1,y+.5,.8,1.3) for x,y in((2.4,-3),(2.4,-1.6),(2.4,.2),(2.4,1.6),(-1.6,3.6),(.4,3.6),(-4.6,-2.6),(-4.6,-1.2),(-4.6,.4),(.2,-3.6))]),BRN),
  (comp([box(-4.445+1.27*i-.45,7.6,-4.445+1.27*i+.45,9.52,0,.84) for i in range(8)]),GLD)])
print('DONE')
