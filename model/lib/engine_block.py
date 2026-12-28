"""Cylinder block (upper crankcase), Volvo D5244T, five cylinders in line, aluminium.
Coordinates cm: x left, y rear, z up, as fitted across the car: crankshaft along x, gearbox end at +x, timing belt end at -x,
intake side to the front (-y), exhaust side to the rear (+y).
ORIGIN = on the crankshaft axis, half way along the block. The deck (head joint) is at z = DECK, the joint to the
lower crankcase at z = SPLIT, just under the crank axis.

SOURCES
 Owner's manual MY06 p235: 5 cylinders, bore 81 mm, stroke 93.2 mm (measured values, not estimates).
 Breakers' photos (looked at only, never leave this PC):
  olx-parts/engine/oto6151316585/07.jpg  gearbox end square on: block outline, gearbox flange, crank flange, gussets
                                 01, 14 intake side: vertical ribs, oil filter housing pad, engine mount at the timing end
                                 06, 08 timing belt end
  olx-parts/engine/oto6150981550/06.jpg  exhaust side near square on: five exhaust runners at the cylinder pitch
                                 08.jpg  label: D5244T, part no 5900813
  olx-parts/engine/1121006345/*  the lower crankcase on its own (D5244T4/5, Volvo 30777886): 5 bays, 6 main bearing webs
ESTIMATES (no tape in any photo, the old engine in the car is not used for any size)
 Cylinder pitch 9.0 (bore 8.1 + about 0.9 between, fits 6.1 pitches of head length in oto6150981550/06).
 DECK 23.0 above the crank: half the stroke + a typical diesel rod and piston (rod length not published).
 Widths from the proportions in oto6151316585/07: deck 26, skirt at the crank 30, gearbox flange 41.
 End walls, rib count and places, plug places, bolt holes.
LEFT OUT  bores (closed by the head), oil and water passages, the inside of the crankcase, casting numbers."""
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,hexa,frame,solid,X,Y,Z

NAME='engine_block'
SPEC='engine/engine_block'
ORIGIN='on the crankshaft axis, half way along the block'

M=kit.MAT.setdefault
M('eb_cast',((.30,.29,.27),.55,.62,1));M('eb_gasket',((.07,.07,.075),.6,.45,1));M('eb_plug',((.36,.34,.30),.9,.35,1))
M('eb_liner',((.20,.20,.21),.9,.32,1));M('eb_piston',((.55,.53,.50),.75,.4,1))
M('eb_hole',((.012,.011,.01),.3,.7,1));M('eb_black',((.02,.02,.022),0,.5,1));M('eb_steel',((.42,.41,.39),.9,.3,1))

PITCH=9.0;BORE=8.1;STROKE=9.32
N=5
END=8.5                               # wall beyond the outer bore centres
X0,X1=-(2*PITCH+END),2*PITCH+END      # -26.5 .. 26.5, the end faces
DECK=23.0;SPLIT=-2.5
WD=13.0;WS=15.0;WF=20.5               # half widths: deck, skirt at the crank, gearbox flange
XC=[(i-2)*PITCH for i in range(N)]    # cylinder centres, cylinder 1 at the timing belt end (estimate)
LINER=.25                             # liner wall (estimate)
ROD=15.0                              # connecting rod centres (estimate, not published)
FIRING=(1,2,4,5,3)                    # firing order of the Volvo five; cranks 72 degrees apart
CRANK=0                               # crank angle shown, degrees after cylinder 1 at top dead centre

def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)

def body():
    # cross section (y,z), pushed along x
    sec=Polygon([(-WD,DECK),(WD,DECK),(WD,DECK-1.6),(WD-.8,DECK-2.6),(WD-.8,9),(WS,2.5),(WS,SPLIT),
                 (-WS,SPLIT),(-WS,2.5),(-WD+.8,9),(-WD+.8,DECK-2.6),(-WD,DECK-1.6)])
    P=[prism(sec,(X0,0,0),Y,Z,X1-X0,.35)]
    # barrel bulges round each bore, both sides, between the ribs
    for x in XC:
        for s in (-1,1):
            P.append(rev([(3.0,8.2),(3.7,8.9),(4.0,9.8),(4.0,DECK-1.7),(3.6,DECK-1.2),(0,DECK-1.2)],(x,s*(WD-4.35),0),Z,36))   # up into the deck, feet into the skirt
    # vertical ribs between the cylinders and at the ends, both sides
    fin=Polygon([(WD-.9,DECK-2.0),(WD+.6,DECK-3.0),(WS+.5,2.2),(WS+.5,SPLIT),(WS-.3,SPLIT),(WS-.3,2.5),(WD-.9,9)])
    for x in [X0+.9]+[c+PITCH/2 for c in XC[:-1]]+[X1-.9]:
        for s in (1,-1):
            g=fin if s>0 else Polygon([(-a,b) for a,b in fin.exterior.coords])
            P.append(prism(g,(x-.45,0,0),Y,Z,.9,.12))
    # long rib along the skirt, both sides
    for s in (1,-1):
        P.append(prism(box(X0+.5,1.8,X1-.5,3.0),(0,WS+.5 if s>0 else -WS+.5,0),X,Z,1.0,.15))     # X,Z plates go toward -y
    # gearbox end flange: wide at the bottom, gussets up to the deck (photo 07)
    fl=Polygon([(-WF,SPLIT),(WF,SPLIT),(WF,4.0),(WF-2.5,8.5),(WS+.5,10.5),(WD+.5,16),(WD+.5,DECK-1),(-WD-.5,DECK-1),(-WD-.5,16),(-WS-.5,10.5),(-WF+2.5,8.5),(-WF,4.0)])
    bolts=[(-WF+1.4,-1.2),(WF-1.4,-1.2),(-WF+1.6,3.6),(WF-1.6,3.6),(-WS+.2,9.6),(WS-.2,9.6),(-WD+1.2,15.0),(WD-1.2,15.0),(-WD+1.3,DECK-2.4),(WD-1.3,DECK-2.4)]
    holes=unary_union([C(b,.55,10) for b in bolts]+[C((0,0),5.2,32).intersection(box(-6,SPLIT-1,6,6))])
    P.append(prism(fl.buffer(.3).buffer(-.3).difference(holes),(X1,0,0),Y,Z,1.6,.2))
    for b in bolts:P.append(prism(C(b,1.05,14).difference(C(b,.55,10)),(X1-1.2,0,0),Y,Z,1.2,.1))     # bosses behind the holes
    for a in (-1,1):                                                                                     # gussets (photo 07)
        P.append(prism(Polygon([(a*3,DECK-1.5),(a*WD*.8,DECK-1.5),(a*6.5,6.0)]).buffer(.4),(X1,0,0),Y,Z,.8+1.6,.15))     # stand .8 proud of the flange face
    # timing end: plain face with the front main seal housing and an engine mount pad (photos 06, 08)
    P.append(prism(Polygon([(-WS+.5,SPLIT),(WS-.5,SPLIT),(WS-.5,6),(WD-1,12),(-WD+1,12),(-WS+.5,6)]).buffer(.3).difference(C((0,0),3.2,24)),(X0-1.0,0,0),Y,Z,1.0,.2))
    P.append(prism(box(-WD+1,DECK-9,-WD+7,DECK-2.5).buffer(.4),(X0-1.4,0,0),Y,Z,1.4,.2))
    # oil filter housing pad on the intake side, between cylinders 2 and 3 (photo 01)
    P.append(prism(box(XC[1]-1,7,XC[2]+1.5,15).buffer(.5),(0,-WD-.2+1.6,0),X,Z,1.6,.2))
    P+=details()
    o=put(NAME,P,'eb_cast',ang=35)
    solid(o,'DIFFERENCE',[cyl(BORE/2+LINER,DECK-15,DECK+1,(x,0,0),Z,48,0) for x in XC])     # the five bores
    put(NAME+'_holes',HOLES,'eb_hole',ang=35)

# ---------------- details from the intake side photo oto6151316585/04 (0.08 cm/px both ways) ----------------
HOLES=[]
def side(z):
    """half width of the side wall at height z"""
    if z>=9:return WD-.8
    if z>=2.5:return WD-.8+(9-z)/6.5*(WS-WD+.8)
    return WS
def boss(c,n,r,h,hole=0):
    """round boss standing h out of the wall at c along n, with a dark tapped hole"""
    c=np.asarray(c,float);n=np.asarray(n,float)
    if hole:HOLES.append(cyl(hole,h-.15,h+.02,c,n,16,.02))
    return rev([(r,-.6),(r,h-.12),(r-.12,h),(0,h)],c,n,28)
def pad(c,n,w,hgt,t,holes=(),u=None):
    """flat pad w x hgt standing t out of the wall, holes as (du,dv,r) on its face"""
    c=np.asarray(c,float);n=np.asarray(n,float);a,b,_=frame(n)
    if u is not None:a=np.asarray(u,float);b=np.cross(n,a)
    for du,dv,r in holes:HOLES.append(cyl(r,t-.15,t+.02,c+a*du+b*dv,n,16,.02))
    return prism(box(-w/2,-hgt/2,w/2,hgt/2).buffer(.35).buffer(-.2),c-n*.6,a,b,t+.6,.12)

def details():
    P=[]
    for s in (-1,1):
        n=(0,s,0)
        # mid-height rib: with the vertical ribs it makes the boxed pockets seen in 04
        P.append(prism(box(X0+.6,10.4,X1-.6,11.3),(0,s*(WD-.8+.9) if s>0 else -(WD-.8),0),X,Z,.9,.12))
        # lip at the joint to the lower crankcase, with a bolt boss every half pitch
        P.append(prism(box(X0+.4,SPLIT,X1-.4,SPLIT+1.3),(0,s*(WS+.7) if s>0 else -WS,0),X,Z,.7,.12))
        for x in np.arange(X0+2.5,X1-2,PITCH/2):
            P.append(cyl(.95,SPLIT,SPLIT+2.4,(x,s*(WS+.25),0),Z,16,.12))
    # intake side (-y): pads for the accessory bracket at the timing end (04: px 300..400, py 440..690)
    for x,z in [(-22.6,12.5),(-14.6,12.5),(-23.4,3.6),(-14.4,3.6),(-18.5,17.8)]:
        P.append(boss((x,-side(z),z),(0,-1,0),1.25,1.6 if z<9 else .9,.55))
    # row of ports low on the skirt (04: py 735): two hex plugs, the oil pressure sensor boss, a round blank boss
    for x,r in [(-10,1.0),(-2,1.15),(5.2,1.0),(14,1.3)]:P.append(boss((x,-WS,.4),(0,-1,0),r,.7))
    # engine mount / gearbox bolt pads at the gearbox end of the intake side (04: px 910..940, py 620..700)
    P.append(pad((X1-2.2,-side(6),6.0),(0,-1,0),3.6,7.5,1.0,[(0,-2.4,.6),(0,2.4,.6)],u=(0,0,1)))
    # exhaust side (+y): turbo oil drain flange, oil cooler pad, coolant drain boss (05, estimates)
    P.append(pad((-6,side(8),8.0),(0,1,0),3.2,2.2,.8,[(-1.1,0,.35),(1.1,0,.35)],u=(1,0,0)))
    HOLES.append(cyl(.8,.7,.84,(-6,side(8),8.0),(0,1,0),20,.02))
    P.append(pad((5,WS,1.2),(0,1,0),11,5.2,.6,[(-4.8,-2.0,.4),(4.8,-2.0,.4),(-4.8,2.0,.4),(4.8,2.0,.4),(-1.5,0,.9),(1.5,0,.9)],u=(1,0,0)))
    P.append(boss((14,side(6),6.0),(0,1,0),1.2,.6))
    # gearbox flange: crank position sensor boss low on the intake side, two dowels
    P.append(boss((X1+1.6,-9.0,-.8),(1,0,0),1.3,1.4,.7))
    # deck: two hollow dowels at opposite corners (under the gasket's corner holes)
    for x,y in [(X0+2.0,-WD+1.6),(X1-2.0,WD-1.6)]:
        P.append(ring(.75,.5,DECK-.3,DECK+.5,(x,y,0),Z,20,.05))
    return P

def fittings():
    """loose fittings in the block: hex plugs, oil pressure sensor, coolant drain plug, crank sensor (shapes estimated)"""
    def hexplug(c,n,af,h):
        c=np.asarray(c,float);n=np.asarray(n,float);a,b,_=frame(n)
        return [rev([(af*.62,0),(af*.62,.12),(af*.55,.18)],c,n,24),prism(hexa(af),c+n*.15,a,b,h,.06)]
    put(NAME+'_plug_1',hexplug((-10,-WS-.7,.4),(0,-1,0),1.2,.55),'eb_steel')
    put(NAME+'_plug_2',hexplug((5.2,-WS-.7,.4),(0,-1,0),1.2,.55),'eb_steel')
    put('coolant_drain_plug',hexplug((14,side(6)+.6,6.0),(0,1,0),1.3,.6),'eb_steel')
    c=np.array((-2,-WS-.7,.4));n=np.array((0,-1.,0))
    put('oil_pressure_sensor',hexplug(c,n,1.9,.6),'eb_steel')
    put('oil_pressure_sensor_body',[rev([(.85,.75),(.85,2.0),(.6,2.3),(0,2.3)],c,n,20),prism(box(-.75,-2.3,.75,-1.1),c+np.array((0,0,.5)),X,Y,1.2,.12)],'eb_black')
    c=np.array((X1+3.0,-9.0,-.8))
    put('crank_position_sensor',[rev([(.9,0),(.9,.4),(.55,.5),(.55,2.2),(.7,2.4),(.7,3.2),(0,3.2)],c,(1,0,0),20)],'eb_black')

def plugs():
    """core plugs on the exhaust side, low on the skirt under cylinders 2 and 4 (estimate)"""
    P=[]
    z=7.3;y=WD-.8+(9-z)/(9-2.5)*(WS-WD+.8)                        # skirt surface at that height
    for x in (XC[1],XC[3]):
        P.append(rev([(1.6,-.3),(1.6,.3),(1.35,.4),(0,.4)],(x,y,z),Y,28))
    put(NAME+'_core_plugs',P,'eb_plug',ang=35)

def gasket():
    """head gasket on the deck, with the five bores (dark steel layers)"""
    g=Polygon([(X0+.2,-WD+.2),(X1-.2,-WD+.2),(X1-.2,WD-.2),(X0+.2,WD-.2)]).difference(unary_union([C((x,0),BORE/2+.15,32) for x in XC]))
    g=g.difference(unary_union([C((x+s*PITCH/2,t*(WD-2.2)),.6,10) for x in XC[:1]+XC for s in (-1,1) for t in (-1,1)]))
    put(NAME+'_head_gasket',[prism(g,(0,0,DECK),X,Y,.15,.03)],'eb_gasket',ang=35)

def drop(i):
    """how far piston i (1..5) sits below top dead centre at CRANK"""
    t=np.radians(CRANK+(FIRING.index(i)*144)%360);r=STROKE/2
    return r+ROD-(r*np.cos(t)+np.sqrt(ROD**2-(r*np.sin(t))**2))

def bores():
    """liners in the bores and the five pistons (each its own part: they move)"""
    put(NAME+'_liners',[ring(BORE/2+LINER+.01,BORE/2,DECK-15,DECK-.02,(x,0,0),Z,48,.03) for x in XC],'eb_liner',ang=40)
    R=BORE/2-.02;H=7.0                 # piston radius, height (crown to skirt bottom, estimate)
    for i,x in enumerate(XC,1):
        top=DECK-.03-drop(i)
        # crown with the re-entrant (omega) bowl of a direct injection diesel, centre pip
        prof=[(0,0),(.55,-.25),(1.4,-1.35),(2.1,-1.55),(2.45,-1.2),(2.3,-.35),(2.45,0),(R-.15,0),(R,-.15)]
        # three ring grooves, then the skirt
        z=-.15
        for d,w in [(.75,.2),(.55,.2),(.55,.3)]:
            z-=d;prof+=[(R,z),(R-.3,z),(R-.3,z-w),(R,z-w)];z-=w
        prof+=[(R,-H+.2),(R-.15,-H),(R-.6,-H),(R-.6,-H+.8),(0,-H+.8)]
        put(f'piston_{i}',[rev(prof[::-1],(x,0,top),Z,48)],'eb_piston',ang=40)
        put(f'piston_{i}_rings',[ring(R+.005,R-.28,top+zz,top+zz+.18,(x,0,0),Z,48,.02) for zz in (-1.08,-1.81,-2.62)],'eb_steel',ang=40)

def build():
    HOLES.clear();body();plugs();gasket();fittings();bores()
