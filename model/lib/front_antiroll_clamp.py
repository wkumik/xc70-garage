"""Front anti-roll bar bush and clamp, left: split rubber bush round the bar, steel strap over it with a flat flange
fore and aft, one bolt through each flange down into the subframe's rear crossmember.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (bar constants from lib front_antiroll_bar).

SOURCES
 olx 1114493655/01-04 (XC70 I front bar): bush in a clamp with two holes, one in front of and one behind the bar
 olx 951279648/01-06, 983769232/01: clamps on top of the subframe's rear crossmember
 manual xc70-brochure-my06.pdf p38: bar 23 mm (the bush bore)
ESTIMATES  bush 4 wide and 5.2 x 4.3 across, flanges 12 long, bolts M8 (13 mm heads), 9 cm apart."""
import numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,hexa,hexbolt,rr,X,Y,Z
from lib import front_points as FS
from lib.front_antiroll_bar import RB,YB,ZBAR,XC,LB,LT,EYE
M=kit.MAT.setdefault
M('fb_bar',((.03,.03,.032),.4,.55,1));M('fb_rubber',((.02,.02,.021),0,.8,1));M('fb_zinc',((.40,.38,.33),.85,.4,1))

NAME='front_antiroll_bar_bush'
SPEC='front_suspension/antiroll_clamp'
ORIGIN='car origin; built in place on the left side'

def build():
    # rubber bush round the bar, flat underside on the rail
    sh=rr(2.6,2.15,.7,(YB,ZBAR-.05)).difference(Point(YB,ZBAR).buffer(RB,quad_segs=12))
    put('front_antiroll_bar_bush',[prism(sh,(XC-2.0,0,0),Y,Z,4.0,.15)],'fb_rubber',ang=40)
    # steel clamp: strap over the bush, flat flanges fore and aft
    top=rr(2.6,2.15,.7,(YB,ZBAR-.05))
    strap=top.buffer(.3,quad_segs=6).difference(top).intersection(box(YB-4,FS.RAIL_Z[1]+.35,YB+4,ZBAR+4))
    fl=box(YB-6.,FS.RAIL_Z[1],YB+6.,FS.RAIL_Z[1]+.35)
    put('front_antiroll_bar_clamp',[prism(unary_union([strap,fl]).buffer(.05).buffer(-.05),(XC-1.7,0,0),Y,Z,3.4,.08)],'fb_zinc',ang=35)
    for i,dy in enumerate((-4.5,4.5)):
        put(f'front_antiroll_bar_clamp_bolt_{i+1}',hexbolt((XC,YB+dy,FS.RAIL_Z[1]+.35),Z,1.3,2.6,.95,.4),'fb_zinc',ang=30)

