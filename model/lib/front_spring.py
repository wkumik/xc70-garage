"""Front coil spring, left: between the strut's lower seat and the top mount's upper seat, off-centre inboard,
ends closed and ground.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points in lib front_points).

SOURCES
 catalogue motostacja ktypenr 16845: Eibach R10902 front (OE 30639173) wire 13.2 mm, free length 502, 6 coils;
   KYB RC3463 front wire 13.5, outside diameter 165, length 475
 manual xc70-brochure-my06.pdf p38: front springs mounted off-centre on the strut
 olx 983769232/01, 04 (XC70 I struts with springs): black spring, about six coils, closed ends, colour marks
ESTIMATES  installed length (follows from the hard points, about 21.5, short: the tower top is probably too low);
 inboard offset 4 cm at the bottom, 1.5 at the top."""
import numpy as np
import kit
from areas.haldex import put,sweep,frame
from lib.front_points import *

NAME='front_spring'
SPEC='front_suspension/spring'
ORIGIN='car origin; built in place on the left side'
kit.MAT.setdefault('fs_spring',((.03,.03,.032),.2,.38,1))

def build():
    c,sd,top=spring_ends();L=np.linalg.norm(top-c)
    u,v,w=frame(sd);n=int(TURNS*36)
    t=np.linspace(0,TURNS,n+1)
    e=.85                                                    # closed end, coils touching
    h0,h1=RW+.05,L-RW-.05
    def hz(q):
        if q<e:return h0+q*2*RW*.95
        if q>TURNS-e:return h1-(TURNS-q)*2*RW*.95
        a=h0+e*2*RW*.95;b=h1-e*2*RW*.95;return a+(b-a)*(q-e)/(TURNS-2*e)
    P=np.array([c+w*hz(q)+RC*(np.cos(2*np.pi*q)*u+np.sin(2*np.pi*q)*v) for q in t])
    put(NAME,[sweep(P,RW,12)],'fs_spring',ang=50)
