"""Outer track rod end, left: long forged body with a crank, ball housing at the outer end, stud up through the knuckle's
steering arm eye with a nut on top, lock nut on the inner rod's thread, short piece of the inner rod's thread (the rest
of the rod and the rack belong to the steering).
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points from lib front_strut).

SOURCES
 olx 1114493895/01, 02, 05 (XC70 I rack, Volvo 9209982 label): rod end shape (long body, crank about a third of the way in,
   round ball housing, lock nut against the body); 1108087343/01-04 same shape on a later rack
SCALE 1114493895/02: taking the rack boot as 6 cm across gives about 25 px/cm: body 18.5 cm from the ball centre to the
 lock nut, body about 2.3 cm thick, ball housing about 3.4 cm across. All estimates.
ESTIMATES  every size; stud M12 with an 18 mm nut, lock nut 22 mm across flats; the inner rod's direction (toward a rack
 at about x 28, y 17, z 27)."""
import numpy as np
from shapely.geometry import Point
import kit
from areas.haldex import put,prism,rev,cyl,spline,hexa,frame,unit,fix,X,Y,Z
from lib import front_points as FS

NAME='front_tie_rod_end'
SPEC='front_suspension/tie_rod_end'
ORIGIN='car origin; built in place on the left side'

M=kit.MAT.setdefault
M('ft_steel',((.16,.15,.14),.75,.5,1));M('ft_rubber',((.02,.02,.021),0,.8,1));M('ft_zinc',((.40,.38,.33),.85,.4,1))

TR=FS.TR
RACK=np.array((28.,17.,27.))           # where the inner rod points (estimate)
U=unit((RACK-TR)*np.array((1,1,0)))    # along the rod, inboard
N=unit(np.cross(Z,U))                  # sideways in plan
EYE_Z=(TR[2]+1.0,TR[2]+3.4)            # knuckle steering arm eye, bottom and top (lib front_knuckle)
L=18.5                                 # ball centre to the lock nut
ZB=TR[2]-.6                            # body axis height

def vsweep(P,ra,rb,n=20):
    """Tube along P with an elliptic section: ra across in plan, rb up, per point."""
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);V=[];m=len(P)
    for p,t,a,b in zip(P,T,ra,rb):
        u=unit(np.cross(Z,t));w=np.cross(t,u);V+=[p+a*np.cos(q)*u+b*np.sin(q)*w for q in np.arange(n)/n*2*np.pi]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)];V+=[P[0],P[-1]]
    F+=[((j+1)%n,j,m*n) for j in range(n)]+[((m-1)*n+j,(m-1)*n+(j+1)%n,m*n+1) for j in range(n)];return fix(V,F)

def body():
    p=lambda s,n,z:TR+U*s+N*n+Z*(z-TR[2])
    P=spline([p(1.0,0,ZB),p(4.5,.2,ZB),p(7.5,1.2,ZB+.3),p(9.5,1.9,ZB+.5),p(13,2.0,ZB+.5),p(L,2.0,ZB+.5)],6)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=s/s[-1]
    ra=np.interp(t,[0,.3,.5,1],[1.55,1.25,1.05,1.0]);rb=np.interp(t,[0,.3,.5,1],[1.0,.95,1.0,1.0])   # flat and wide at the ball, round at the thread
    parts=[vsweep(P,ra,rb)]
    parts.append(rev([(0,TR[2]-2.0),(1.45,TR[2]-2.0),(1.7,TR[2]-1.6),(1.7,TR[2]+.3),(1.35,TR[2]+.7),(0,TR[2]+.7)],(TR[0],TR[1],0),Z,28))
    put(NAME,parts,'ft_steel',ang=35)
    e=P[-1]
    put(NAME+'_lock_nut',[prism(hexa(2.2).difference(Point(0,0).buffer(.7,quad_segs=8)),e,*frame(U)[:2],.9,.1)],'ft_zinc',ang=30)
    put(NAME+'_inner_rod',[cyl(.7,-.5,3.5,e,U,18,.05)],'ft_zinc',ang=30)   # threaded end of the inner rod, cut where the steering takes over
    return e

def stud():
    c=(TR[0],TR[1],0)
    put(NAME+'_boot',[rev([(.75,TR[2]+.65),(1.35,TR[2]+.7),(1.45,(TR[2]+.7+EYE_Z[0])/2),(1.0,EYE_Z[0]),(.75,EYE_Z[0])],c,Z,24)],'ft_rubber',ang=40)
    put(NAME+'_stud',[rev([(0,TR[2]),(.85,TR[2]),(.85,TR[2]+.6),(.74,EYE_Z[0]),(.6,EYE_Z[1]),(.55,EYE_Z[1]+1.3),(.45,EYE_Z[1]+1.4),(0,EYE_Z[1]+1.4)],c,Z,18)],'ft_zinc',ang=30)
    put(NAME+'_nut',[prism(hexa(1.8).difference(Point(0,0).buffer(.55,quad_segs=8)),(TR[0],TR[1],EYE_Z[1]),X,Y,.95,.1)],'ft_zinc',ang=30)

def build():
    body();stud()
