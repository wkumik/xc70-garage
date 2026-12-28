"""Front strut top mount, left: steel flange under the tower top with three studs, rubber body, ball bearing, upper
spring seat, piston rod nut.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points in lib front_points).

SOURCES
 catalogue motostacja ktypenr 16845: FAG 814 0001 10 upper strut mount with ball bearing (OE 30714968, 8634457);
   Corteco 80001613 same OE; SWAG 55 91 8481 (OE 30714968, 8625146, 8625147, 8634457, 9474665/6 and more)
 olx 983769232/01, 04: mount on top of the spring, three studs, bearing ring and upper seat
 engine area (model/areas/engine.py): tower top at z 80, three nuts at r 5.6, 30/150/270 deg
ESTIMATES  flange 14.6 across, rubber and bearing sizes, upper seat 18 across, rod nut 21 mm across flats."""
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,frame,hexa,X,Y,Z
from lib.front_points import *

NAME='front_strut_top_mount'
SPEC='front_suspension/strut_mount'
ORIGIN='car origin; built in place on the left side'
M=kit.MAT.setdefault
M('fs_black',((.025,.025,.027),.3,.45,1));M('fs_rubber',((.02,.02,.021),0,.75,1));M('fs_zinc',((.42,.40,.34),.85,.4,1))
M('fs_steel',((.20,.20,.20),.8,.45,1))

def build():
    fl=Point(T[0],T[1]).buffer(7.3,quad_segs=16)
    fl=fl.difference(unary_union([Point(x,y).buffer(.5,quad_segs=6) for x,y in TOWER_NUTS]))
    P=[prism(fl,(0,0,78.65),X,Y,1.1,.2)]                       # top at 79.75, under the tower sheet (z 80, 0.25 thick)
    for x,y in TOWER_NUTS:P.append(cyl(.5,77.6,81.0,(x,y,0),Z,12,.05))
    put(NAME,P,'fs_steel',ang=35)
    put('front_strut_top_mount_rubber',[rev([(1.4,-.2),(4.4,-.2),(4.75,.4),(4.6,1.6),(4.2,2.4),(1.4,2.4)],T,D,40)],'fs_rubber',ang=35)
    put('front_strut_bearing',[ring(5.2,1.5,2.4,3.5,T,D,40,.1)],'fs_black',ang=35)
    put('front_strut_upper_seat',[rev([(1.6,-.2),(5.0,-.25),(8.9,0),(9.2,.4),(8.9,.55),(5.0,.25),(1.6,.3)],ax(3.5),D,48,True)],'fs_black',ang=35)
    put('front_strut_rod_nut',[prism(hexa(2.1),T-D*1.6,*frame(D)[:2],1.0,.08)],'fs_zinc',ang=30)
