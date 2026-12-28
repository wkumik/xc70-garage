"""Lower crankcase (ladder frame, holds the main bearing lower halves), D5244T, aluminium. Volvo 30777886 in the ad
(listed for D5244T4/5; the 163 hp D5244T is taken as the same casting: estimate until a number is read on the car).
Coordinates cm: as engine_block, ORIGIN = on the crankshaft axis half way along the block. It bolts under the block's
joint (z = engine_block.SPLIT) and the sump bolts under it.

SOURCES (breaker's ad, looked at only, never leave this PC)
 olx-parts/engine/1121006345/01..04.jpg  from below: 5 open bays, 6 cross webs with 2 bolt holes and a slot each,
                                         bolted rim, triangular ribs inside the long walls, lug at the gearbox end
 05.jpg  from above: the 6 main bearing half saddles, thickness of the frame
 06, 07  close-ups of saddles, slots and rim        08  casting number 30777886
ESTIMATES  every size: length and width follow engine_block (also estimated); thickness 6.5 and lug height from the
 proportions of 05; main bearing radius 3.3; bolt counts on the rim follow the block's lip bosses (one per half pitch).
LEFT OUT  oil galleries, bearing shells, casting numbers, the inside of the rim's bolt holes."""
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,hexa,frame,solid,X,Y,Z
from lib import engine_block as EB

NAME='lower_crankcase'
SPEC='engine/lower_crankcase'
ORIGIN='on the crankshaft axis, half way along the block (as engine_block)'

M=kit.MAT.setdefault
M('lc_cast',((.33,.32,.30),.6,.5,1));M('lc_hole',((.012,.011,.01),.3,.7,1));M('lc_bolt',((.30,.29,.27),.85,.35,1))

X0,X1=EB.X0,EB.X1
TOP=EB.SPLIT;BOT=EB.SPLIT-6.5          # z of the joint to the block and of the sump face
W=EB.WS+1.0                            # half width, takes the block's lip bolts
RM=3.4                                 # main bearing radius (estimate)
WEBS=[x+EB.PITCH/2 for x in [EB.XC[0]-EB.PITCH]+EB.XC]     # 6 webs, between and outside the cylinders
RIM=[x for x in np.arange(X0+2.5,X1-2,EB.PITCH/2)]          # bolt places on each long side (as the block's bosses)

def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)

def bays():
    """the five openings, rounded like 01-04: wider in the middle of each bay"""
    B=[]
    for a,b in zip(WEBS,WEBS[1:]):
        x0,x1=a+1.1,b-1.1
        B.append(unary_union([box(x0,-W+2.6,x1,W-2.6).buffer(-1.0).buffer(1.0),box(x0+1.2,-W+2.0,x1-1.2,W-2.0).buffer(-.8).buffer(.8)]))
    return unary_union(B)

def body():
    out=box(X0,-W,X1,W).buffer(-.6).buffer(.6)
    holes=bays()
    rimh=unary_union([C((x,s*(W-.75)),.45,10) for x in RIM for s in (-1,1)])
    mainh=unary_union([C((x,s*5.4),.6,12) for x in WEBS for s in (-1,1)])
    slots=unary_union([box(x-.35,-2.6,x+.35,2.6).buffer(.1) for x in WEBS])
    P=[prism(out,(0,0,BOT),X,Y,TOP-BOT,.25)]
    # triangular ribs on the inside of the long walls, two per bay (01-04)
    for a,b in zip(WEBS,WEBS[1:]):
        for x in (a+(b-a)/3,a+2*(b-a)/3):
            for s in (-1,1):
                y0=s*(W-2.0)
                P.append(prism(Polygon([(0,0),(1.8,0),(0,4.0)]),(x-.3,y0,BOT+.6),np.array((0,-s,0.)),Z,.6,.08) if s>0 else
                         prism(Polygon([(0,0),(1.8,0),(0,4.0)]),(x+.3,y0,BOT+.6),np.array((0,-s,0.)),Z,.6,.08))
    # gearbox end: carries on the block's flange (wide at the bottom) with a lug below (01, 05)
    fl=box(-EB.WF,BOT,EB.WF,TOP).buffer(-.5).buffer(.5).union(box(-EB.WF,BOT-3.5,-EB.WF+4.5,BOT+1).buffer(-.6).buffer(.6))
    fh=unary_union([C((y,z),.55,10) for y,z in [(-EB.WF+1.4,TOP-1.2),(EB.WF-1.4,TOP-1.2),(-EB.WF+2.2,BOT-2.0),(EB.WF-2.5,BOT+1.6)]]+[C((0,0),5.2,32)])
    P.append(prism(fl.difference(fh),(X1,0,0),Y,Z,1.6,.2))
    # timing end: front seal lower half and the oil pump face (plain, estimate)
    P.append(prism(box(-W+.6,BOT,W-.6,TOP).buffer(.0).difference(C((0,0),3.2,24)),(X0-1.0,0,0),Y,Z,1.0,.2))
    # dipstick tube boss on the intake side
    P.append(rev([(0,-.6),(1.0,-.6),(1.0,1.5),(.85,1.7),(0,1.7)],(-2.0,-W,BOT+3.2),(0,-1,0),24))
    o=put(NAME,P,'lc_cast',ang=35)
    # main bearing saddles: one cut along the crank through every web and both end walls
    cut=[prism(g,(0,0,BOT-1),X,Y,TOP-BOT+2,0) for g in holes.geoms]
    cut+=[cyl(.45,BOT-1,TOP+1,(x,s*(W-.75),0),Z,12,0) for x in RIM for s in (-1,1)]
    cut+=[cyl(.6,BOT-1,TOP+1,(x,s*5.4,0),Z,12,0) for x in WEBS for s in (-1,1)]
    cut+=[prism(box(x-.35,-2.6,x+.35,2.6).buffer(.1),(0,0,BOT-1),X,Y,2.0,0) for x in WEBS]   # oil slots in the webs' bottom
    cut+=[cyl(RM,X0-3,X1+3,(0,0,0),X,48,0),cyl(5.05,X1-3.0,X1+3,(0,0,0),X,48,0)]   # saddles; rear seal on the crank flange, 98 mm
    solid(o,'DIFFERENCE',cut)
    # dark hole bottoms: tapped sump bolt holes on the bottom face, between the rim bolts
    H=[cyl(.35,-.15,.02,(x+EB.PITCH/4,s*(W-1.9),BOT),(0,0,-1),12,.02) for x in RIM[:-1] for s in (-1,1)]
    H+=[cyl(.6,-.15,.02,(0,s*(W-.3),0),(0,0,1),8,.0)] if False else []
    put(NAME+'_holes',H,'lc_hole',ang=35)

def bolts():
    """rim bolts up into the block's lip bosses and two main bearing bolts per web, heads on the bottom face"""
    def bolt(p,af,L):
        p=np.asarray(p,float);d=np.array((0,0,-1.));u,v,_=frame(d)
        return [rev([(af*.62,0),(af*.62,.15),(af*.55,.2)],p,d,20),prism(hexa(af),p+d*.18,u,v,af*.6,.06),cyl(af*.36,-L,.02,p,d,12,.03)]
    k=0
    for s in (-1,1):
        for x in RIM:
            k+=1;put(f'{NAME}_bolt_{k}',bolt((x,s*(W-.75),BOT),1.0,8.5),'lc_bolt',ang=35)
    k=0
    for x in WEBS:
        for s in (-1,1):
            k+=1;put(f'{NAME}_main_bolt_{k}',bolt((x,s*5.4,BOT),1.3,11.0),'lc_bolt',ang=35)

def build():
    body();bolts()
