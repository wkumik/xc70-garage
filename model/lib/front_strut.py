"""Front McPherson strut damper, left: tube with the lower spring seat, the anti-roll bar link bracket and the label
band, and the piston rod. Spring, top mount and boot are their own parts (front_spring, front_strut_mount,
front_strut_boot); hard points in lib front_points.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT, the area script mirrors it (_r).

SOURCES
 catalogue motostacja ktypenr 16845 (XC70 I 295 D5 AWD), 2026-12-28:
   TRW JGM877T front damper: tube 52 mm, rod 22 mm, extended 529, compressed 355, top stem, twin tube gas
   Magneti Marelli 357520070000 front: 559 / 383, lower end held in a clamp (knuckle pinch clamp), top stem
 manual xc70-brochure-my06.pdf p38: McPherson struts, coil springs mounted off-centre
 olx 983769232 (XC70 I front strut, label VOLVO 30645640A SACHS): 04 strut, link bracket on the tube below the lower seat,
   tube into the knuckle clamp; 03 the blue label
 olx 900700502/06, 1105744960/03: strut and knuckle, clamp and link bracket from the side
ESTIMATES  tube length 31 (from the hard points), seat diameter and dish, link bracket shape, label band place;
 all positions (see front_points)."""
import numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,sweep,frame,hexa,bellows,unit,X,Y,Z
from lib.front_points import *

NAME='front_strut'
SPEC='front_suspension/strut'
ORIGIN='car origin (ground under the middle of the front axle); built in place on the left side'

M=kit.MAT.setdefault
M('fs_black',((.025,.025,.027),.3,.45,1));M('fs_spring',((.03,.03,.032),.2,.38,1));M('fs_chrome',((.62,.62,.64),1,.12,1))
M('fs_rubber',((.02,.02,.021),0,.75,1));M('fs_zinc',((.42,.40,.34),.85,.4,1));M('fs_label',((.05,.35,.45),0,.5,1))
M('fs_steel',((.20,.20,.20),.8,.45,1));M('fs_alu',((.42,.42,.41),.6,.5,1));M('fs_subframe',((.26,.26,.25),.5,.55,1))

def frame_s(s):
    u,v,_=frame(D);return u,v

def tube():
    a,b=S_TUBE
    P=[rev([(RR+.05,a),(RT-.35,a),(RT,a+.4),(RT,b-.3),(RT-.3,b),(0,b)],T,D,40)]
    put(NAME+'_tube',P,'fs_black',ang=35)
    # lower spring seat: dished plate, off-centre inboard, welded to the tube
    c=ax(S_SEAT)+SPRING_OFF[0]*np.array((1,0,0))
    sd=unit(ax(S_UPPER)+SPRING_OFF[1]-c)                 # spring axis, upwards
    seat=rev([(RT*1.3,-1.6),(RT+.6,-1.2),(6.4,-.35),(8.6,-.25),(9.3,.35),(9.6,1.0),(9.35,1.0),(9.0,.45),(8.4,.18),(6.3,.1),(RT+.3,-.8),(RT*1.2,-1.2)],c,sd,48,True)
    put(NAME+'_spring_seat',[seat],'fs_black',ang=35)
    # label band (blue Sachs label in olx 983769232/03)
    put(NAME+'_label',[ring(RT+.03,RT-.2,S_LABEL[0],S_LABEL[1],T,D,40,.02)],'fs_label',ang=35)
    # link bracket: plate on the rear of the tube, hole for the link stud along x
    p=ax(S_LINK);y0=p[1]+.5
    plate=box(y0,p[2]-2.2,LINK_TOP[1]+1.4,p[2]+2.2).buffer(.6).buffer(-.6).difference(Point(LINK_TOP[1],LINK_TOP[2]).buffer(.55,quad_segs=6))
    put(NAME+'_link_bracket',[prism(plate,(BRACKET_X[0],0,0),Y,Z,BRACKET_X[1]-BRACKET_X[0],.1),
                              prism(box(y0-1.2,p[2]-2.2,y0+.4,p[2]+2.2),(p[0]-.2,0,0),Y,Z,BRACKET_X[1]-p[0]+.2,.1)],'fs_black',ang=35)
    return c,sd

def rod():
    put(NAME+'_rod',[cyl(RR,-1.6,S_TUBE[0]+1,T,D,28,.08)],'fs_chrome',ang=40)

def build():
    tube();rod()
