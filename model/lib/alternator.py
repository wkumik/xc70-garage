"""Alternator, Bosch 0 124 525 060 (Volvo 30658085 / 30667787 on the labels), 14 V, 140 A, D5 2.4.
Coordinates cm: x left, y rear, z up. ORIGIN = on the shaft axis, in the middle of the pulley's six grooves (the belt plane).
Shaft along x, the pulley at -x (car's right, the belt side), the body runs to +x. The cast bracket hangs under the
body, its foot plate faces -y with two bolt holes along y.

SOURCES (breakers' ads, looked at only, never leave this PC)
 olx-parts/engine/1021957248/05.jpg  side, square on: pulley, both housings, bracket with foot and top lug   (scale, places)
                             06.jpg  rear end frame: ribs, spokes, round black cap, lugs
                             03, 04  back: black cover, label 30658085 / 0 124 525 060
 olx-parts/engine/1102765649/01.jpg  side with the bracket to the right, regulator box and plug on the back
                             03.jpg  label 30667787 / 0 124 525 060        05.jpg  three quarter, plug lead
 Owner's manual MY06 p244: alternator max. current 140 A.
SCALE
 Pulley: six grooves at the 6PK pitch 3.56 mm = 2.14 cm, 73 px in 05 -> 34 px/cm. The foot holes come out 1.05 cm (M10). Checks out.
ESTIMATES
 EVERY size (+-0.5 cm), from 05 at 34 px/cm. Housing diameter 11.6, length pulley end to cover 16.2.
 Number of slots (30 per housing), the vent pattern of the front face, the regulator box and plug shape.
 Turn of the alternator about its shaft in the car, and which way the bracket foot faces: not known.
LEFT OUT  windings detail, the label, the freewheel cap's inner splines, bolts (none in the photos), wiring beyond the plug."""
import numpy as np,bpy
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely import affinity
import kit
from areas.haldex import put,prism,rev,cyl,ring,X,Y,Z

NAME='alternator'
SPEC='engine_extras/alternator'
ORIGIN='on the shaft axis, in the belt plane (middle of the pulley grooves)'

M=kit.MAT.setdefault
M('alt_cast',((.30,.295,.28),.7,.45,1));M('alt_dark',((.06,.06,.06),.4,.55,1));M('alt_copper',((.45,.16,.05),.9,.4,1))
M('alt_steel',((.55,.54,.52),.95,.28,1));M('alt_black',((.018,.018,.02),0,.5,1));M('alt_red',((.25,.02,.015),0,.45,1))

R=5.8                      # housing radius
XF0,XF1=.8,5.5             # front (drive end) housing
XS0,XS1=5.5,6.1            # stator band between the halves
XR0,XR1=6.1,10.8           # rear housing
def px(u,v):return ((907-u)/34.,(365-v)/34.)        # photo 05 -> (x, z)

def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)
def slats(x0,x1,n=30,w=.78,off=0):
    """cage of bars round the housing: the slotted look of the Bosch housings"""
    P=[]
    for i in range(n):
        a=2*np.pi*(i+off)/n;d=np.array((0,np.cos(a),np.sin(a)));t=np.array((0,-np.sin(a),np.cos(a)))
        P.append(prism(box(x0,-w/2,x1,w/2),d*(R-.7),X,t,.7,.12))
    return P

def housing():
    P=[]
    for x0,x1 in [(XF0,XF1),(XR0,XR1)]:
        P+=slats(x0+.6,x1-.6)
        P.append(ring(R,R-.75,x0,x0+1.0,(0,0,0),X,72,.15))     # end rims
        P.append(ring(R,R-.75,x1-1.0,x1,(0,0,0),X,72,.15))
    P.append(ring(R+.15,R-.6,XS0,XS1,(0,0,0),X,72,.08))       # stator band
    # front face: hub, ring and six spokes with vents between
    face=unary_union([C((0,0),2.3,24).difference(C((0,0),1.2,16)),C((0,0),R-.4,48).difference(C((0,0),R-1.3,48))]
                     +[affinity.rotate(box(1.8,-.35,R-.8,.35),a,origin=(0,0)) for a in np.arange(6)*60+15])
    P.append(prism(face,(XF0,0,0),Y,Z,.6,.1))
    # rear end frame: same idea, behind the cover
    face=unary_union([C((0,0),R-.4,48).difference(C((0,0),R-1.2,48))]
                     +[affinity.rotate(box(3.5,-.4,R-.8,.4),a,origin=(0,0)) for a in np.arange(8)*45+10])
    P.append(prism(face,(XR1-.6,0,0),Y,Z,.6,.1))
    put(NAME,P,'alt_cast',ang=35)
    # dark drum and copper winding seen through the slots
    put(NAME+'_stator',[cyl(R-.75,XF0+.4,XR1-.4,(0,0,0),X,48,.05)],'alt_dark',ang=35)
    put(NAME+'_winding',[ring(R-.7,R-1.4,XF1-2.6,XR0+2.6,(0,0,0),X,48,.2)],'alt_copper',ang=35)

def bracket():
    W=[px(*p) for p in [(640,120),(745,140),(770,200),(775,500),(845,590),(845,700),(475,700),(475,600),(560,595),(690,470),(690,200),(640,170)]]
    web=Polygon(W).buffer(.3).buffer(-.3)
    holes=[px(520,650),px(797,642)];H=unary_union([C(h,.53,10) for h in holes])
    lug=px(690,135)
    P=[prism(web.difference(H).difference(C(lug,.5,10)),(0,-R+.2,0),X,Z,1.2,.15)]     # web on the -y side of the body
    foot=Polygon([px(475,595),px(845,595),px(845,700),px(475,700)])
    P.append(prism(foot.difference(H),(0,-2.2,0),X,Z,R-1.6,.2))                         # foot block, holes along y
    for h in holes:P.append(prism(C(h,1.0,16).difference(C(h,.53,10)),(0,-R-.55,0),X,Z,.4,.08))   # pads round the holes
    x0,x1=px(760,0)[0],px(560,0)[0]
    for z in np.linspace(px(0,615)[1],px(0,685)[1],3):P.append(prism(box(x0,z-.17,x1,z+.17),(0,-R-.55,0),X,Z,.4,.06))  # ribs between the holes
    P.append(prism(C(lug,1.0,16).difference(C(lug,.5,10)),(0,-R+1.2,0),X,Z,1.9,.1))     # top lug boss
    put(NAME+'_bracket',P,'alt_cast',ang=35)

def pulley():
    prof=[(1.2,XF0),(1.8,XF0-.05),(1.8,1.35),(2.45,1.3),(2.45,1.12)]
    g=3.56/10;x=1.07
    for i in range(6):prof+=[(2.45,x),(2.1,x-g/2)];x-=g
    prof+=[(2.45,x),(2.45,-1.25),(2.55,-1.3),(2.55,-1.75),(2.3,-1.85),(1.6,-1.85)]
    P=[rev(prof,(0,0,0),X,48)]
    put(NAME+'_pulley',P,'alt_steel',ang=40)
    put(NAME+'_pulley_cap',[cyl(1.55,-2.1,-1.8,(0,0,0),X,32,.08)],'alt_black',ang=40)

def back():
    P=[cyl(4.3,XR1,12.6,(0,0,0),X,48,.25),cyl(3.2,12.6,14.3,(0,0,0),X,40,.3)]
    reg=Polygon([(XR1,3.6),(14.0,3.6),(14.0,6.3),(XR1+.6,6.6),(XR1,6.6)]).buffer(.15)
    P.append(prism(reg,(0,2.3,0),X,Z,4.6,.15))                                       # regulator box on top
    for i in range(5):P.append(prism(box(XR1+.5+i*.6,6.3,XR1+.8+i*.6,6.9),(0,2.0,0),X,Z,4.0,.04))   # cooling fins
    P.append(prism(box(11.6,6.6,13.4,7.8).buffer(.1),(0,3.2,0),X,Z,2.0,.05))           # plug socket
    put(NAME+'_cover',P,'alt_black',ang=35)
    # B+ terminal under its cap, low on the back face
    put(NAME+'_bplus_cap',[rev([(.75,0),(.75,1.1),(.55,1.4),(0,1.45)],(13.0,0,-3.1),X,24)],'alt_black',ang=35)
    # plug with a short lead (red lock tab)
    put(NAME+'_plug',[prism(box(11.7,7.8,13.3,9.0).buffer(.1),(0,3.1,0),X,Z,1.8,.05)],'alt_black',ang=35)
    put(NAME+'_plug_lock',[prism(box(12.0,9.0,13.0,9.35),(0,2.6,0),X,Z,1.2,.05)],'alt_red',ang=35)

def build():
    housing();bracket();pulley();back()
