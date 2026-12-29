"""Front anti-roll bar drop link, left: rod with a ball joint at each end, lower stud through the bar's eye, upper stud
through the bracket on the strut tube, a nut on each.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (bar constants from lib front_antiroll_bar).

SOURCES
 olx 983769232/04 (XC70 I strut): link upright from the bracket under the lower spring seat down to the bar
 olx 1114493655/01, 02: link's lower ball on the bar end, stud along the car's width
ESTIMATES  length (from the hard points, about 23 cm between ball centres), rod 1.1 across, studs M10 with 17 mm nuts."""
import numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,hexa,hexbolt,rr,X,Y,Z
from lib import front_points as FS
from lib.front_antiroll_bar import RB,YB,ZBAR,XC,LB,LT,EYE
M=kit.MAT.setdefault
M('fb_bar',((.03,.03,.032),.4,.55,1));M('fb_rubber',((.02,.02,.021),0,.8,1));M('fb_zinc',((.40,.38,.33),.85,.4,1))

NAME='front_antiroll_bar_link'
SPEC='front_suspension/antiroll_link'
ORIGIN='car origin; built in place on the left side'

def ball_end(c,d):
    """Ball housing of the link at c, stud along d (unit x or -x)."""
    return [rev([(0,-1.0),(1.25,-1.0),(1.45,-.5),(1.45,.4),(1.2,.75),(0,.75)],c,d,24),     # housing
            rev([(.9,.7),(1.0,.9),(.9,1.15),(.6,1.25)],c,d,20)]                 # boot (rubber)

def build():
    L=[]
    # rod between the two ball housings
    rod=cyl(.55,LB[2]+1.2,LT[2]-1.2,(LB[0],LB[1],0),Z,16,.05)
    hb,bb=ball_end(LB,-X);ht,bt=ball_end(LT,X)
    put('front_antiroll_bar_link',[rod,hb,ht],'fb_bar',ang=35)
    put('front_antiroll_bar_link_boots',[bb,bt],'fb_rubber',ang=40)
    # studs: lower one -x through the bar eye, upper one +x through the strut bracket
    st=[cyl(.5,1.7,(LB[0]-EYE[0])+1.4,LB,-X,14,.05),cyl(.5,1.7,(FS.BRACKET_X[1]-LT[0])+1.3,LT,X,14,.05)]
    put('front_antiroll_bar_link_studs',st,'fb_zinc',ang=30)
    for i,(c,d,x) in enumerate(((LB,-X,EYE[0]),(LT,X,FS.BRACKET_X[1]))):
        o=np.array((x,c[1],c[2]))
        nut=hexa(1.7).difference(Point(0,0).buffer(.5,quad_segs=6))
        org=o if d[0]>0 else o-X*.8
        put(f'front_antiroll_bar_link_nut_{i+1}',[prism(nut,org,Y,Z,.8,.1)],'fb_zinc',ang=30)

