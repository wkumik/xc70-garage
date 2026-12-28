"""Front hub bearing unit and hub, left: square-flanged bearing unit bolted to the knuckle with four bolts from the
inside, hub with five threaded wheel bolt holes (5 x 108) and the centre spigot, under the brake disc's hat.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (knuckle constants from lib front_knuckle).

SOURCES
 olx 1030696624/02, 03 (V70 II knuckle): four bolt holes of the hub unit on a square round the bore
 olx 1086374465/02-05, 930742268/01-07 (XC70 2.5T knuckles with hubs): hub with five threaded holes and a centre spigot
 wheels area: hub face 4.3 outside the wheel centre (84.8), disc hat 0.68 thick, bolt circle 5 x 108
ESTIMATES  bearing flange square 13.6, four M12 bolts at r 5.4, hub flange radius 6.6, spigot radius 3.12."""
import numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,hexbolt,X,Y,Z
from lib import front_points as FS
from lib.front_knuckle import XO,XI,BORE,HY,HZ,C

NAME='front_hub'
SPEC='front_suspension/hub'
ORIGIN='car origin; built in place on the left side'
M=kit.MAT.setdefault
M('fk_hub',((.28,.27,.26),.85,.45,1));M('fk_bolt',((.30,.28,.24),.85,.42,1))

def hub():
    # bearing unit: square flange on the outer face, round body through the bore, rotating seal ring
    sq=box(HY-6.8,HZ-6.8,HY+6.8,HZ+6.8).buffer(-1.6).buffer(1.6)
    from shapely.geometry import Polygon
    wedge=Polygon([(HY,HZ)]+[(HY+12*np.cos(a),HZ+12*np.sin(a)) for a in np.radians(np.linspace(100,185,12))])
    sq=sq.difference(wedge.difference(C((HY,HZ),7.4,24)))          # corner under the brake carrier's bridge trimmed to r 7.4
    holes=unary_union([C((HY+5.4*np.cos(a),HZ+5.4*np.sin(a)),.65,8) for a in np.radians((45,135,225,315))])
    P=[prism(sq.difference(holes).difference(C((HY,HZ),3.0,20)),(XO+.25,0,0),Y,Z,1.1,.15),
       rev([(3.0,XI-.9),(BORE-.02,XI-.6),(BORE-.02,XO+.3),(3.0,XO+.3)],(0,HY,HZ),X,36,True)]
    put('front_hub_bearing',P,'fk_hub',ang=35)
    # hub: body inside the bearing to the flange under the disc hat, five threaded holes (108 circle), spigot
    x0,x1=XO+1.35,84.0-.02                                          # flange stops 0.02 short of the disc hat (wheels area: hat x 84.0..84.8)
    fl=C((HY,HZ),6.6,32).difference(unary_union([C((HY+5.4*np.cos(a),HZ+5.4*np.sin(a)),.6,8) for a in np.radians(np.arange(5)*72+90)]))
    P=[prism(fl.difference(C((HY,HZ),1.6,16)),(x1-1.25,0,0),Y,Z,1.25,.12),
       rev([(1.6,XI-.6),(2.9,XI-.6),(2.95,XO+.2),(3.9,XO+.4),(3.9,x1-1.2),(1.6,x1-1.2)],(0,HY,HZ),X,36,True),
       rev([(1.6,x1),(3.08,x1),(3.08,FS.HUB_FACE+.55),(2.92,FS.HUB_FACE+.75),(1.6,FS.HUB_FACE+.75)],(0,HY,HZ),X,36,True)]
    put('front_hub',P,'fk_hub',ang=35)

def bolts():
    for i,a in enumerate(np.radians((45,135,225,315))):     # hub unit bolts, heads on the inner face
        put(f'front_hub_bearing_bolt_{i+1}',hexbolt((XI,HY+5.4*np.cos(a),HZ+5.4*np.sin(a)),-X,1.6,XO+1.3-XI,1.0,.55),'fk_bolt',ang=30)

def build():
    hub();bolts()
