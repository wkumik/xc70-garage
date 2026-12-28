"""Front lower arm bushes, left: front bush (rubber, axis fore-aft, its inner sleeve a flat blade out both ends with a
hole each, two bolts along x into the subframe bracket) and rear bush (big, upright, sleeve, one bolt up into the subframe).
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (arm constants from lib front_lower_arm).

SOURCES
 catalogue motostacja ktypenr 16845: Febi 31387 front axle lower arm bush, bore 16 mm (OE 30645252, 30647763, 30683637,
   3546238, 8646713, 9173203, 9461728); TRW JSB100 (OE 3546238)
 olx 1002189252/01-07, 1114491816/01-05, 1119482205/01-06: front bush with the blade pin and two holes, rear bush round
SCALE  rear housing about 8 cm across (olx 1002189252/01 scaled from the hard points); bolts M12/M14 from the 16 mm bore.
ESTIMATES  every size."""
import numpy as np
from shapely.geometry import Point,box
import kit
from areas.haldex import put,prism,rev,cyl,ring,hexa,hexbolt,X,Y,Z
from lib import front_points as FS
from lib.front_lower_arm import B,F,R,ZB,C
M=kit.MAT.setdefault
M('fa_rubber',((.025,.025,.026),0,.8,1));M('fa_bolt',((.30,.28,.24),.85,.42,1))

NAME='front_arm_bush_front'
SPEC='front_suspension/arm_bushes'
ORIGIN='car origin; built in place on the left side'

def build():
    # front: rubber, inner sleeve as a blade pin out both ends, one hole each end (bolts along x)
    P=[ring(2.86,1.1,-3.0,3.7,F,Y,32,.25),ring(2.6,1.2,-3.35,-3.0,F,Y,32,.1),ring(2.6,1.2,3.7,4.05,F,Y,32,.1)]
    put('front_arm_bush_front',P,'fa_rubber',ang=40)
    bl=[]
    for y0,y1,yh in ((F[1]-9.2,F[1]-1.0,F[1]-7.2),(F[1]+1.7,F[1]+9.9,F[1]+7.9)):
        bl.append(prism(box(y0,F[2]-1.3,y1,F[2]+1.3).buffer(.25).difference(C((yh,F[2]),.62,8)),(F[0]-.6,0,0),Y,Z,1.2,.15))
    bl.append(cyl(1.15,-3.4,4.1,F,Y,24,.08))
    put('front_arm_bush_front_pin',bl,'fa_bolt',ang=35)
    for i,yh in enumerate((F[1]-7.2,F[1]+7.9)):
        put(f'front_arm_bush_front_bolt_{i+1}',hexbolt((F[0]-.6,yh,F[2]),-X,1.6,2.6,1.05,.55),'fa_bolt',ang=30)
    # rear: big round bush, upright, rubber with two voids seen from above, sleeve, one bolt up into the rail
    zr=R[2]
    P=[ring(3.92,1.35,-2.6,2.6,R,Z,40,.3)]
    put('front_arm_bush_rear',P,'fa_rubber',ang=40)
    put('front_arm_bush_rear_sleeve',[ring(1.36,.82,-2.75,FS.RAIL_Z[0]-zr,R,Z,24,.08)],'fa_bolt',ang=35)
    put('front_arm_bush_rear_bolt',hexbolt((R[0],R[1],zr-2.75),-Z,2.1,FS.RAIL_Z[0]-zr+2.75+2.0,1.5,.78),'fa_bolt',ang=30)

