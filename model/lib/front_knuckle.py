"""Front steering knuckle (hub carrier) casting, left, with the strut pinch bolt and nut and the two caliper carrier
bolts. Hub and bearing: lib front_hub; ABS sensor: lib front_abs_sensor (both read this file's constants).
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points in lib front_points).

SOURCES
 olx 1030696624/02, 03, 05, 10 (V70 II left knuckle, cast aluminium): inner face with the round bore and FOUR bolt holes
   of the hub unit on a square, the strut clamp at the top, a flat ear with TWO holes for the caliper carrier, a lower
   leg to the ball joint boss, the steering arm with its tapered eye, the dust shield, the ABS lead
 olx 1086374465/02-05, 930742268/01-07 (XC70 2.5T pair): hub with five threaded holes and the centre spigot
 olx 900700502/06, 1105744960/03: knuckle on the strut: the tube goes into the clamp above the hub, one pinch bolt;
   ball joint at the bottom with its stud pointing down
 wheels area: hub face 4.3 outside the wheel centre, disc hat and bell sizes, caliper carrier at 143 deg (front, a
   little up), shield at x 78.6..78.8 -> the knuckle's outer face is at 78.55
 anchors.json: wheel centre (80.5, 0, 33) measured; bolt circle 5 x 108 (wheels area)
ESTIMATES
 Every size of the casting, the clamp length (7) and its slot, the caliper bolt radius (12), the hub unit flange
 (square 13.6 with 4 M12 bolts at r 5.4), hub flange radius 6.6, spigot, the steering arm path to the track rod end,
 ABS sensor place (top rear of the bore).
LEFT OUT  the drive shaft and its nut (other area), casting texts."""
import numpy as np
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,frame,hexa,hexbolt,unit,X,Y,Z
from lib import front_points as FS

NAME='front_knuckle'
SPEC='front_suspension/knuckle'
ORIGIN='car origin; built in place on the left side'

M=kit.MAT.setdefault
M('fk_alu',((.40,.40,.39),.55,.55,1));M('fk_hub',((.28,.27,.26),.85,.45,1));M('fk_bolt',((.30,.28,.24),.85,.42,1))

W=FS.W;HY,HZ=W[1],W[2]
XO=78.55                          # outer face (against the dust shield)
XI=74.4                           # inner face of the hub boss
BORE=4.3                          # bore for the hub unit
CAL=[(12.,112.),(12.,174.)]       # caliper carrier bolts: radius, angle (0 = rear, 90 = up, as wheels area)
EAR_X=(74.95,77.28)               # caliper's inner face (wheels area x 75.0) and carrier legs' inner face (77.3), less a hair
def yz(r,a):a=np.radians(a);return (HY+r*np.cos(a),HZ+r*np.sin(a))
def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)

def body():
    P=[]
    # hub boss: round with four lugs for the hub unit bolts and the caliper ears in one casting (y,z plane)
    lugs=[C((HY+5.4*np.cos(a),HZ+5.4*np.sin(a)),1.55) for a in np.radians((45,135,225,315))]
    bolts=unary_union([C((HY,HZ),BORE,24)]+[C((HY+5.4*np.cos(a),HZ+5.4*np.sin(a)),.65,8) for a in np.radians((45,135,225,315))]+[C(yz(*c),.65,8) for c in CAL])
    # main boss: inside r 7.2, clear of the carrier's bridge (wheels area: r 7.6..8.7, x 77.5..79.3)
    plate=unary_union([C((HY,HZ),7.2,24)]+lugs).buffer(.4).buffer(-.4)
    P.append(prism(plate.difference(bolts),(XI,0,0),Y,Z,XO-XI,.12))
    # caliper ear web on the inner side, kept inboard of the caliper's inner face (x 75.0)
    ears=[C(yz(*c),1.7) for c in CAL]
    ear_web=Polygon([yz(6.5,100),yz(12.6,108),yz(12.6,116),yz(12.6,170),yz(12.6,178),yz(6.5,190)]).buffer(.8)
    web=unary_union(ears+[ear_web]).buffer(.4).buffer(-.4)
    P.append(prism(web.difference(bolts),(XI-1.2,0,0),Y,Z,EAR_X[0]-(XI-1.2),.15))
    # ear pads: narrow, out to the carrier legs' inner face, between the caliper's ends
    for c in CAL:P.append(prism(C(yz(*c),.98,10).difference(C(yz(*c),.65,8)),(EAR_X[0]-.3,0,0),Y,Z,EAR_X[1]-(EAR_X[0]-.3),.08))
    # lower leg down to the ball joint boss (tapers, sits inboard of the disc)
    leg=Polygon([(HY-3.2,HZ-4),(HY+4.2,HZ-4.5),(FS.B[1]+2.6,FS.B[2]+3.6),(FS.B[1]-2.4,FS.B[2]+3.6)]).buffer(.5).buffer(-.5)
    P.append(prism(leg,(FS.B[0]-1.6,0,0),Y,Z,XO-.6-(FS.B[0]-1.6),.3))
    P.append(cyl(2.85,FS.B[2]+.2,FS.B[2]+4.6,(FS.B[0],FS.B[1],0),Z,28,.2))          # ball joint boss
    # steering arm: from the rear of the boss back and inboard to the track rod end eye (x,y plan), eye on top
    tr=FS.TR;ez=tr[2]+1.0
    arm=LineString([(XI+1.8,HY+5.8),(XI-.5,HY+9.5),(tr[0]+.2,tr[1]-1.6),(tr[0],tr[1])]).buffer(1.5,quad_segs=6)
    arm=unary_union([arm,C((tr[0],tr[1]),2.0,16)]).difference(C((tr[0],tr[1]),.75,12))
    P.append(prism(arm,(0,0,ez),X,Y,2.4,.25))
    P.append(prism(box(HY+4.2,ez,HY+8.0,HZ-1.0).buffer(.4),(XI-.2,0,0),Y,Z,XO-XI-.4,.25))   # web from the boss down to the arm
    # strut clamp round the tube bottom, slot toward the front (-y), two lugs with the pinch bolt along x
    s0,s1=FS.S_CLAMP;u,v,w=frame(FS.D)
    P.append(rev([(FS.RT+.02,s0),(FS.RT+.85,s0),(FS.RT+.95,s0+.2),(FS.RT+.95,s1-.2),(FS.RT+.85,s1),(FS.RT+.02,s1)],FS.T,FS.D,36,True))
    pc=FS.ax(s0+3.6)
    for dx in (-.95,.95):
        lug=box(pc[1]-FS.RT-2.9,pc[2]-3.1,pc[1]-FS.RT+.3,pc[2]+3.1).buffer(.35).difference(C((pc[1]-FS.RT-1.3,pc[2]),.55,8))
        P.append(prism(lug,(pc[0]+dx-.4,0,0),Y,Z,.8,.15))
    # bridge from the clamp's outboard side to the top of the hub boss (x,z profile, along y)
    c0,c1=FS.ax(s0),FS.ax(s1)
    br=Polygon([(c1[0]+FS.RT*.6,c1[2]-1.2),(XI+.2,HZ+4.6),(XO-.4,HZ+5.8),(XO-1.2,HZ+7.4),(c0[0]+FS.RT+.7,c0[2]+.2),(c0[0]+FS.RT*.2,c0[2]-.4)]).buffer(.6).buffer(-.6)
    yc=(c0[1]+c1[1])/2
    P.append(prism(br,(0,yc+2.6,0),X,Z,5.2,.3))
    put(NAME,P,'fk_alu',ang=35)
    return pc

def bolts(pc):
    for i,c in enumerate(CAL):                                # caliper carrier bolts, from the inside into the carrier
        y,z=yz(*c);put(f'front_caliper_bolt_{i+1}',hexbolt((XI-1.2,y,z),-X,1.5,EAR_X[1]-(XI-1.2),1.0,.55),'fk_bolt',ang=30)
    # pinch bolt through both clamp lugs, head inboard, nut outboard
    y,z=pc[1]-FS.RT-1.3,pc[2]
    put('front_knuckle_pinch_bolt',hexbolt((pc[0]-1.35,y,z),-X,1.5,3.6,1.0,.5),'fk_bolt',ang=30)
    put('front_knuckle_pinch_nut',[prism(hexa(1.5).difference(C((0,0),.5,8)),(pc[0]+1.35,y,z),Y,Z,1.0,.1)],'fk_bolt',ang=30)

def build():
    pc=body();bolts(pc)
