"""Small parts on the back of the headlamp: levelling motor, indicator bulb holder with its lead, main plug, adjuster, knob.
SOURCES  headlamp_points: positions from four ad photos.
SEEN     1109606716/04, oto6147380389/05: rounded motor box with an open socket on its face (three pins, wire bail); grey quarter-turn
         holder with a pale two-pole connector; corrugated lead down to the grey main plug; white hex on the adjuster; ribbed round knob.
ESTIMATES depths, connector details, lead's path, everything behind the housing wall.
LEFT OUT the car's own cables, the motor's rod into the reflector, the xenon ballast (never seen on a photo of this lamp)."""
import numpy as np,kit
from shapely.geometry import Polygon,Point,box
from areas.haldex import put,prism,rev,ring,cyl,sweep,spline,rr,hexa,frame,unit,X,Y,Z
from lib import headlamp_points as P
NAME='headlamp_extras';SPEC='lights/headlamp_extras';ORIGIN='car zero; left lamp where it is fitted'
kit.MAT.setdefault('greyplug',((.42,.42,.38),0,.5,1));kit.MAT.setdefault('label',((.80,.80,.76),0,.6,1));kit.MAT.setdefault('clip',((.55,.53,.48),.9,.35,1))
def motor():
    m=P.MOTOR+X*.4;c=(m[0],m[2]);y=m[1]-.7;q=[prism(rr(2.1,2.95,.75,c),Y*y,X,Z,3.7,.18),prism(rr(2.2,3.05,.8,c),Y*(y-1.5),X,Z,.35,.08)]
    k=(m[0]+.35,m[2]+.1);so=rr(1.0,2.2,.15,k).difference(rr(.8,1.0,.1,(k[0],k[1]-1.0)));q+=[prism(so,Y*(y+.75),X,Z,.9,.06),prism(rr(1.1,.5,.1,(k[0],k[1]+.35)),Y*(y+1.0),X,Z,.9,.06),prism(rr(.75,.8,.1,(k[0],k[1]+1.35)),Y*(y+1.05),X,Z,.5,.06)]
    q+=[(*prism(box(k[0]+i*.45-.09,k[1]-1.7,k[0]+i*.45+.09,k[1]-.4),Y*(y+.55),X,Z,.7,.02),1) for i in(-1,0,1)]
    w=[(k[0]-1.12,y+.6,k[1]+.1),(k[0]-1.1,y+1.08,k[1]+.1),(k[0]-.45,y+1.1,k[1]+.12),(k[0],y+1.12,k[1]+.55),(k[0]+.45,y+1.1,k[1]+.12),(k[0]+1.1,y+1.08,k[1]+.1),(k[0]+1.12,y+.6,k[1]+.1)]
    q.append((*sweep(w,.05,6),2));return put('headlamp_level_motor',q,['black','steel','clip'])
def holder():
    a,d=P.IND_AXIS,-unit(P.IND_FRONT-P.IND_AXIS);u,v,d=frame(d);q=[rev([(1.35,-1.6),(1.4,-.05),(1.75,0),(1.78,.08),(1.78,.4),(1.7,.48),(1.2,.5),(1.15,.9)],a,d,36)]
    for s in(-1,1):q.append(prism(box(-.18,.3,.18,1.7),a+d*.45,u*s,v*s,.35,.04))
    q.append((*prism(rr(.95,.75,.12),a+d*.85,u,v,1.5,.06),1));q.append((*prism(rr(.6,.9,.1,(0,.2)),a+d*2.2,u,v,.5,.05),1));return put('turn_signal_holder',q,['greyplug','label'])
def plug():
    s=P.SOCKET;c=(s[0],s[2]);q=[prism(rr(1.25,.8,.15,c),Y*(s[1]+1.4),X,Z,1.8,.08),prism(rr(1.35,.35,.1,(c[0],c[1]+.2)),Y*(s[1]+1.0),X,Z,.7,.06),cyl(.42,.0,1.0,(s[0]+1.1,s[1]+.9,s[2]+.25),X,16,.06)]
    q.append((*sweep([(s[0]-1.42,s[1]+.2,s[2]+.5),(s[0]-1.42,s[1]+.8,s[2]-.95),(s[0]+1.42,s[1]+.8,s[2]-.95),(s[0]+1.42,s[1]+.2,s[2]+.5)],.05,6),1));return put('headlamp_plug',q,['greyplug','clip'])
def lead():
    d=-unit(P.IND_FRONT-P.IND_AXIS);a=P.IND_AXIS+d*2.35-Z*.55;s=P.SOCKET;L=spline([a,a+d*.6-Z*.5,a+d*.5-Z*2.0-X*.6,(s[0]+3.1,s[1]+1.5,s[2]+.7),(s[0]+1.9,s[1]+.95,s[2]+.25)],14);T=np.arange(len(L));q=sweep(L,.30,10)
    V=q[0];t=np.array([np.linalg.norm(L-p,axis=1).argmin() for p in V]);V=L[t]+(V-L[t])*(1+.18*(t%2))[:,None];return put('headlamp_lead',[(V,q[1])],'black')
def adjusters():
    a=P.ADJUSTER;c=np.array((a[0]-.3,a[1],a[2]-1.6));q=[ring(.95,.35,-.9,.35,c,Y,28,.1),cyl(.37,-.9,.1,c,Y,16,.03),prism(box(-1.2,-1.2,1.2,1.1),c-Y*.35,X,Z,.6,.08)];z=a[2]-.75
    q+=[(*prism(hexa(.7),np.array((a[0],a[1]-.1,z)),X,Y,.95,.06),1),(*cyl(.2,-1.2,.1,(a[0],a[1]-.1,z),Z,12,.03),1)];return put('headlamp_adjuster',q,['black','white'])
def knob():k=P.KNOB;return put('headlamp_adjuster_inner',[rev([(.4,-3.4),(.4,-.6),(.85,-.55),(.9,-.48),(.9,-.06),(.84,0),(.3,.02)],k,Y,30)],'greyplug')
def build():return [motor(),holder(),plug(),lead(),adjusters(),knob()]
