"""Front anti-roll bar, ONE centred object with both ends (do not mirror it). Bushes and clamps: lib front_antiroll_clamp;
drop links: lib front_antiroll_link (both built on the LEFT, mirrored to _r at placement; they read this file's constants).
Coordinates cm: car coordinates, ORIGIN = car origin.

SOURCES
 manual xc70-brochure-my06.pdf p38: front bar 23 mm across
 olx 1114493655/01-06 (XC70 I front bar, tag 3450403): plan shape, straight middle with two clamps, ends cranked forward
   and down, the link's lower ball sits in a flattened eye; 05 caliper on the bar reads about 23 mm
 olx 951279648/01-07 (P31262887 label), 983769232/01, 04 (XC70 I front subframe with struts): bar lies on top of the rear
   crossmember of the subframe, clamps bolted with one bolt in front of and one behind the bar; links run upright to a
   bracket on the strut tube under the lower spring seat
SCALE 1114493655/01: clamps about 75 cm apart and ends about 125 cm apart taken from the 23 mm bar (about 3.7 px/mm);
 the ends here are set by the strut link bracket and the bar's height over the subframe, so all of it is an estimate
ESTIMATES  every size except the bar diameter; bush 4 cm wide; link balls and studs M10 (nut 17 mm across flats)."""
import numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,sweep,spline,hexa,hexbolt,rr,X,Y,Z
from lib import front_points as FS

NAME='front_antiroll_bar'
SPEC='front_suspension/antiroll_bar'
ORIGIN='car origin; bar centred, the other parts built on the left side'
MIRROR_NOT=(NAME,)                     # objects the area script must not mirror

M=kit.MAT.setdefault
M('fb_bar',((.03,.03,.032),.4,.55,1));M('fb_rubber',((.02,.02,.021),0,.8,1));M('fb_zinc',((.40,.38,.33),.85,.4,1))

RB=1.15                                # bar radius (23 mm)
YB,ZBAR=27.,FS.BAR_Z                   # straight middle: y and z of the bar axis
XC=37.                                 # clamp centre, on the subframe rail top
LB,LT=FS.LINK_BOT,FS.LINK_TOP
EYE=(LB[0]-2.2,LB[0]-1.4)               # flattened end, x range (lower link stud goes -x through it)

def path():
    h=[(0,0,0),(61.6,16.4,29.7),(59.6,18.2,30.0),(53.2,23.6,31.4),(50.6,26.3,ZBAR-.15),(48.,YB,ZBAR),(42.,YB,ZBAR),(30.,YB,ZBAR),(15.,YB,ZBAR)]   # tight bend just outside the clamp, straight run, kink before the eye (olx 1114493655/01)
    h=[(EYE[0]+.4,LB[1]+3.4,LB[2]+.1)]+h[1:]
    P=[(x,y,z) for x,y,z in h]+[(0,YB,ZBAR)]+[(-x,y,z) for x,y,z in h[::-1]]
    return spline(P,8)

def bar():
    P=[sweep(path(),RB,18)]
    for s in(1,-1):
        sh=unary_union([Point(LB[1],LB[2]).buffer(1.55,quad_segs=10),box(LB[1],LB[2]-1.15,LB[1]+3.9,LB[2]+1.25)]).buffer(.3).buffer(-.3)
        sh=sh.difference(Point(LB[1],LB[2]).buffer(.55,quad_segs=8))
        x0=EYE[0] if s>0 else -EYE[1]
        P.append(prism(sh,(x0,0,0),Y,Z,EYE[1]-EYE[0],.12))
    put(NAME,P,'fb_bar',ang=40)

def build():
    bar()
