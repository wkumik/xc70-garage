"""The two round bayonet caps on the back of the headlamp (bulbs are changed through them).
SOURCES  headlamp_points: cap axes and rim radius from four ad photos.
SEEN     1109606716/04, oto6147380389/05: thin rim, stepped dome, six fins, raised panel with a straight top and a round bottom, step
         across it, dimple, peg, notched band round the shoulder.
ESTIMATES height of the dome (2.3 cm), fin and panel heights, wall 2 mm, bayonet lugs.
LEFT OUT sealing ring, lettering."""
import numpy as np,kit
from shapely.geometry import Polygon,Point,box
from areas.haldex import put,prism,rev,cyl,X,Y,Z
from lib import headlamp_points as P
NAME='headlamp_covers';SPEC='lights/headlamp_covers';ORIGIN='car zero; left lamp where it is fitted'
kit.MAT.setdefault('capshell',((.034,.034,.036),0,.48,1))
def cap(c,name):
    pr=[(0,2.72),(2.7,2.72),(3.1,2.62),(3.45,2.35),(3.75,1.85),(3.95,1.2),(4.1,.95),(4.5,.85),(4.62,.72),(4.68,.2),(4.95,.12),(5.,.05),(5.,-.38),(4.95,-.44),(4.24,-.44),(4.2,-1.2),(4.,-1.2),(4.,-.3),(4.4,0),(4.4,.6),(3.85,.75),(3.6,1.6),(3.2,2.2),(2.8,2.48),(0,2.5)]
    q=[rev(pr[::-1],c,Y,64)]
    for a in(180,-3,125,60,-50,-125):                                       # as seen from behind: 0 is to the right
        a=np.radians(a);u=-X*np.cos(a)+Z*np.sin(a);w=np.cross(u,Y);q.append(prism(Polygon([(3.3,.6),(4.93,.06),(4.93,.5),(4.55,1.15),(4.2,1.35),(3.95,2.0),(3.3,2.35)]),c-w*.1*1,u,Y,.2,.03))
    p=box(-2,.5,2,3.2).union(Point(0,.5).buffer(2,quad_segs=10));q.append(prism(p,c+Y*2.92,X,Z,1.9,.06))
    q.append(prism(p.buffer(-.14).intersection(box(-9,-9,9,1.3)),c+Y*2.98,X,Z,.2,.03));q.append(cyl(.55,2.9,3.03,c+Z*.55,Y,24,.04));q.append(cyl(.2,1.6,2.75,c-X*2.75+Z*1.9,Y,12,.04))
    for a in np.radians(np.arange(0,360,6)):
        if not 40<np.degrees(a)<130:u=-X*np.cos(a)+Z*np.sin(a);w=np.cross(u,Y);q.append(prism(box(3.95,.55,4.3,1.05),c-w*.09,u,Y,.18,0))
    q.append(prism(box(-1.3,-.18,1.3,.1),c-Z*5.02+Y*-.02,X,Z,.36,.04));q.append(cyl(.12,-.4,-.05,c-Z*4.9,Y,8,.02))
    for a in np.radians((30,150,270)):u=X*np.cos(a)+Z*np.sin(a);w=np.cross(u,Y);q.append(prism(box(4.0,-1.15,4.6,-.9),c-w*.6,u,Y,1.2,.03))
    k=.78;return put(name,[(np.c_[v[0][:,0],np.where(v[0][:,1]>c[1],c[1]+(v[0][:,1]-c[1])*k,v[0][:,1]),v[0][:,2]],v[1]) for v in q],'capshell',ang=30)
def build():return [cap(P.CAP_LOW,'headlamp_cap_low'),cap(P.CAP_HIGH,'headlamp_cap_high')]
