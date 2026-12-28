"""Front lower ball joint, left: housing pressed into the knuckle's boss, rubber boot, stud down through the arm's
tapered eye, castle-less nut underneath.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (arm constants from lib front_lower_arm).

SOURCES
 olx 1116517420 (Lemfoerder ball joint 31007 01): housing, boot and stud shape
 olx 900700502/06, 1105744960/03: ball joint at the bottom of the knuckle, stud pointing down
ESTIMATES  every size: housing 5 across, stud 1.24 at the thread (M12), nut 21 mm across flats."""
import numpy as np
from shapely.geometry import Point,box
import kit
from areas.haldex import put,prism,rev,cyl,ring,hexa,hexbolt,X,Y,Z
from lib import front_points as FS
from lib.front_lower_arm import B,F,R,ZB,C
M=kit.MAT.setdefault
M('fa_rubber',((.025,.025,.026),0,.8,1));M('fa_bolt',((.30,.28,.24),.85,.42,1))

NAME='front_ball_joint'
SPEC='front_suspension/ball_joint'
ORIGIN='car origin; built in place on the left side'

def build():
    b=B
    P=[rev([(0,b[2]-1.2),(2.3,b[2]-1.2),(2.5,b[2]-.9),(2.5,b[2]-.5),(2.3,b[2]+4.2),(0,b[2]+4.2)],(b[0],b[1],0),Z,32)]   # housing, pressed into the knuckle boss
    put('front_ball_joint',P,'fa_bolt',ang=35)
    top,bot=b[2]-1.2,ZB[1]+.05
    put('front_ball_joint_boot',[rev([(1.0,bot),(1.7,bot),(2.2,bot+.35),(2.55,(top+bot)/2),(2.3,top-.15),(1.6,top),(1.0,top)],(b[0],b[1],0),Z,28,True)],'fa_rubber',ang=40)
    put('front_ball_joint_stud',[rev([(0,ZB[0]-1.7),(.62,ZB[0]-1.7),(.62,ZB[0]-.1),(1.1,ZB[1]-.6),(1.75,ZB[1]+.4),(1.0,bot+.6),(1.0,top),(0,top)],(b[0],b[1],0),Z,24)],'fa_bolt',ang=35)
    put('front_ball_joint_nut',[prism(hexa(2.1).difference(C((0,0),.62,8)),(b[0],b[1],ZB[0]-1.25),X,Y,1.2,.12)],'fa_bolt',ang=30)

