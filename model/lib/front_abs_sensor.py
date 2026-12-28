"""Front ABS wheel speed sensor, left: round body in a hole on the knuckle's inner face above and behind the hub bore,
flat ear with one small bolt.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (knuckle constants from lib front_knuckle).

SOURCES
 olx 1030696624/02, 05 (V70 II knuckle): sensor hole and lead on the inner face, above and behind the bore
ESTIMATES  every size: body 1.8 across, ear 2.4 x 1.6, bolt M6 (10 mm head)."""
import numpy as np
from shapely.geometry import box
import kit
from areas.haldex import put,prism,cyl,hexbolt,X,Y,Z
from lib.front_knuckle import XI,HY,HZ

NAME='front_abs_sensor'
SPEC='front_suspension/abs_sensor'
ORIGIN='car origin; built in place on the left side'
kit.MAT.setdefault('fk_bolt',((.30,.28,.24),.85,.42,1))

def build():
    c=(XI-.2,HY+3.2,HZ+4.6)
    P=[cyl(.9,-2.2,.3,c,X,16,.1),prism(box(-.8,-.8,1.6,.8).buffer(.3),np.array(c)-np.array((1.4,0,0)),Y,Z,.6,.1)]
    put('front_abs_sensor',P,'black',ang=35)
    put('front_abs_sensor_bolt',hexbolt(np.array(c)+np.array((-1.4,1.0,0)),-X,1.0,1.6,.75,.35),'fk_bolt',ang=30)

