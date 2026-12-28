"""Front lower control arm, left: cast aluminium L-arm with its two bush housings and the small clip on the arm.
Bushes and their bolts: lib front_arm_bushes; ball joint: lib front_ball_joint (both read this file's constants).
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points from lib front_strut).

SOURCES
 catalogue motostacja ktypenr 16845: TRW JTC2251 left (OE 30635231, 8649545), JTC2299 right (OE 30635232, 8649546),
   aluminium, two bushes; NTY ZWD-VV-018 also lists OE 30736387, 8623959, 8646373; Febi 31387 front axle lower bush, bore 16 mm
 olx 1002189252/01-07 (left, V70 II, Volvo 30635229 / 9492119 in the title): plan view, both bushes, taper, clip
 olx 1114491816/01-05 (right, XC70 I, cast number 08646376), 1119482205/01-06 (new NTY ZWD-VV-019, clean outline),
   799992225 (Meyle), 1079081371
SCALE  olx 1002189252/01: ball joint to front bush 805 px; taken as 37 cm (from the hard points) gives 21.8 px/cm and
 a rear bush housing of 8.0 cm across, which looks right for a bush with a 16 mm bore. So all arm sizes are estimates.
SEEN  front bush in line with the ball joint, its pin a flat blade sticking out both ends with a hole each (bolts along
 x into the subframe bracket); rear bush round, upright, well behind; web filled out to a concave arc from the rear bush to the ball joint, one round hole; raised
 edge flange round the casting; ball joint seat is a tapered hole, wider on top.
ESTIMATES  every size and height; the arm rises 4.5 cm from the ball joint to the bushes; ball joint parts."""
import numpy as np,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,frame,hexa,hexbolt,X,Y,Z
from lib import front_points as FS

NAME='front_lower_arm'
SPEC='front_suspension/lower_arm'
ORIGIN='car origin; built in place on the left side'

M=kit.MAT.setdefault
M('fa_alu',((.44,.44,.43),.6,.5,1));M('fa_rubber',((.025,.025,.026),0,.8,1));M('fa_bolt',((.30,.28,.24),.85,.42,1))

B,F,R=FS.B,FS.F,FS.R
ZB=(16.0,19.0)                        # arm eye at the ball joint: underside, top
RISE=1.5                              # arm rises this much from the ball joint to the bushes
def lift(V):
    V=np.array(V,float);t=np.clip((B[0]-V[:,0])/(B[0]-F[0]),0,1);V[:,2]+=RISE*(3*t*t-2*t**3);return V
def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)

def outline():
    beam=LineString([(F[0]+1.5,F[1]),(55,F[1]-.4),(B[0],B[1])]).buffer(3.0,quad_segs=8)
    leg=LineString([(F[0]+4,F[1]+2),(F[0]+5.5,10),(R[0]-.5,R[1]-6),(R[0],R[1]-2.6)]).buffer(2.5,quad_segs=8)
    # web: filled out to a concave arc from the rear bush to the ball joint eye (olx 1002189252/01, 1119482205/01)
    c=np.array(F[:2])*.5+(np.array(R[:2])+np.array(B[:2]))*.25
    arc=[tuple((1-t)**2*np.array(R[:2])+2*t*(1-t)*c+t*t*np.array(B[:2])) for t in np.linspace(0,1,24)]
    web=Polygon([(F[0]+1,F[1])]+arc).buffer(0)
    eye=C((B[0],B[1]),3.6,16)
    out=unary_union([beam,leg,web,eye]).buffer(-2.0).buffer(2.0)
    return out

def arm():
    o=outline()
    hole=C((F[0]+9.5,F[1]+5.5),1.5,14)
    body=o.difference(hole).difference(C((B[0],B[1]),1.1,14))
    P=[prism(body,(0,0,ZB[0]),X,Y,ZB[1]-ZB[0],.3)]
    rim=o.difference(o.buffer(-.7)).difference(C((B[0],B[1]),3.6,16)).difference(C((R[0],R[1]),4.3,20))
    P+=[prism(g.simplify(.05),(0,0,ZB[1]-.2),X,Y,1.2,.1) for g in getattr(rim,'geoms',[rim]) if g.area>.3]   # raised edge flange
    P.append(prism(hole.buffer(.6).difference(hole),(0,0,ZB[1]-.2),X,Y,.9,.15))   # lip round the web hole
    P.append(rev([(1.1,-.1),(2.0,-.1),(3.6,.4),(3.6,ZB[1]-ZB[0]+.4),(1.75,ZB[1]-ZB[0]+.4),(1.1,ZB[1]-ZB[0]-.6)],(B[0],B[1],ZB[0]),Z,32,True))  # eye, taper wider on top
    V=[];Fc=[]
    for v,f in P:k=len(V);V+=list(v);Fc+=[tuple(i+k for i in q) for q in f]
    V=lift(V)
    put(NAME,[(V,Fc)],'fa_alu',ang=35)
    # rear bush housing ring (cast with the arm, bush pressed in)
    zr=R[2]
    put(NAME+'_rear_housing',[ring(4.3,3.9,-2.75,2.75,R,Z,40,.2)],'fa_alu',ang=35)
    # front bush housing: tube along y
    put(NAME+'_front_housing',[ring(3.3,2.85,-3.2,3.9,F,Y,36,.2)],'fa_alu',ang=35)

def clip():
    """small rubber block on a strap with two bolts, on the arm's top (all arms in the ads have it)"""
    c=np.array((60.,F[1]-.6))
    V0=lift([(c[0],c[1],ZB[1])])[0][2]
    put('front_arm_clip_strap',[prism(box(c[0]-3.2,c[1]-.9,c[0]+3.2,c[1]+.9).buffer(.2),(0,0,V0),X,Y,.3,.06)],'fa_bolt',ang=30)
    put('front_arm_clip',[prism(box(c[0]-1.6,c[1]-1.2,c[0]+1.6,c[1]+1.2).buffer(.3),(0,0,V0+.3),X,Y,2.0,.25)],'fa_rubber',ang=35)
    for i,dx in enumerate((-2.5,2.5)):put(f'front_arm_clip_bolt_{i+1}',hexbolt((c[0]+dx,c[1],V0+.3),Z,1.0,1.2,.7,.3),'fa_bolt',ang=30)

def build():
    arm();clip()
