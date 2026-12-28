"""Common-rail diesel injector Bosch 0 445 110 078 (Volvo D5 2.4), with its forked clamp plate. One of five.
Coordinates cm. ORIGIN = on the injector axis at the bottom face of the nozzle retaining nut (seat in the head).
Axis along z, nozzle down. The high-pressure union points -y (towards the rail); rotate about z at placement if needed.

SOURCES (breaker's ad olx 1107192458, looked at only)
 02 side view, connector up: every step along the axis.  01 other side: union, clamp edge on.
 03, 04 from the nozzle: nozzle, flats on the nut, clamp ears.  05, 06 from the top: connector, leak-off port, angles.
 07 into the plug: mouth, two pins, lugs.  08 union close up.  09 eight injectors: union leans towards the top.
SEEN IN THE PHOTOS
 nozzle with small tip; retaining nut with flats at its lower end, a step and a groove above it; long holder; collar;
 neck with a bent two-eye clamp plate; forged inlet block; angled inlet union (boss, hex, threaded end with cone seat);
 solenoid nut with flats; bright ring; black moulded solenoid cap with a side plug (2 pins, 2 lugs, 1 key peg);
 leak-off port on top with a side window.
ESTIMATES
 EVERY size. Scale: holder shaft taken as 17 mm, which gives a union thread of about 12 to 13 mm (read as M12) and an
 overall length of 19.5 cm. Angles (union 35 deg up, 110 deg round from the plug, clamp ears) read by eye from 01, 03, 05, 09.
 Number of flats on both nuts taken as 6. Clamp eye holes 6.6 mm.
LEFT OUT  laser marking and stamps, moulding dots, the inside of the inlet union and port, the nozzle spray holes,
 copper seat washer, Torx bolt of the clamp, leak-off hose and its clip (not on these photos)."""
import numpy as np,bpy,bmesh
from mathutils import Vector
from shapely.geometry import Point
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,ring,rr,hexa,solid,X,Y,Z

NAME='injector'
SPEC='engine_head/fuel_injector'
ORIGIN='on the injector axis at the bottom face of the retaining nut (seat in the head); nozzle down -z'

M=kit.MAT.setdefault
M('inj_steel',((.14,.122,.105),.75,.45,1));M('inj_dark',((.055,.048,.043),.6,.55,1));M('inj_clamp',((.085,.05,.035),.55,.6,1))
M('inj_bright',((.40,.37,.31),.9,.35,1));M('inj_plastic',((.016,.016,.019),0,.45,1));M('inj_gold',((.75,.52,.16),1,.3,1))

C=(0,0,0)
UA=np.radians(270.);UT=np.radians(35.)       # union: azimuth, lean towards the top
CA=np.radians(20.)                           # plug azimuth
EA=np.radians(80.)                           # clamp ear line

def work(V,F,how,tool):
    """A closed shape cut or joined with others; returns (V,F)."""
    o=kit.obj('inj_tmp',V,F,'inj_steel')
    for s in tool:solid(o,how,[s])
    me=o.data;r=([tuple(np.array(v.co)*10) for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
    bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return r

def hexprism(af,z0,z1,turn=0.):
    a=np.radians(turn);u=np.array([np.cos(a),np.sin(a),0]);v=np.array([-np.sin(a),np.cos(a),0])
    return prism(hexa(af),(0,0,z0),u,v,z1-z0,0)

def body():
    # nozzle
    noz=rev([(.07,-1.8),(.12,-1.72),(.25,-1.69),(.34,-1.5),(.34,-.3),(.37,-.22),(.37,.3)],C,Z,28)
    # lower end of the retaining nut: chamfer and flats
    flats=rev([(.44,.16),(.48,0),(.66,0),(.84,.24),(.84,.72)],C,Z,48)
    flats=work(*flats,'INTERSECT',[hexprism(1.52,-.2,.9)])
    # nut, holder, collar, neck, inlet block
    stack=rev([(.79,.66),(.81,.7),(.81,1.56),(.845,1.62),(.845,3.27),(.81,3.31),(.74,3.33),(.74,3.53),(.81,3.54),(.85,3.6),
               (.85,10.3),(.82,10.36),(1.03,10.37),(1.075,10.42),(1.075,10.79),(1.03,10.84),(.85,10.86),(.85,11.86),
               (1.08,11.9),(1.18,12.02),(1.18,13.95),(1.11,14.06),(1.0,14.08),(1.0,14.2)],C,Z,48)
    # solenoid nut with flats
    top=rev([(1.11,14.15),(1.28,14.3),(1.28,15.27),(1.13,15.42)],C,Z,48)
    top=work(*top,'INTERSECT',[hexprism(2.38,14.0,15.6,20)])
    V,F=work(*stack,'UNION',[flats,top])
    core=rev([(.8,15.6),(.8,16.5)],C,Z,32)
    ringb=rev([(1.08,15.38),(1.1,15.42),(1.1,15.6),(1.04,15.66),(1.1,15.69),(1.1,15.74),(1.07,15.76)],C,Z,40)
    # inlet union
    d=np.array([np.cos(UT)*np.cos(UA),np.cos(UT)*np.sin(UA),np.sin(UT)]);c=np.array([0,0,12.65])
    boss=rev([(.98,.2),(.98,1.55),(.84,1.9),(.84,2.55),(.8,2.62),(.68,2.66),(.68,2.85)],c,d,32)
    uh=rev([(.7,2.8),(.81,2.92),(.81,3.38),(.7,3.5)],c,d,48)
    u=np.cross(Z,d);u/=np.linalg.norm(u);uh=work(*uh,'INTERSECT',[prism(hexa(1.42),c+d*2.7,u,np.cross(d,u),.9,0)])
    p=[(.63,3.45),(.63,3.55),(.5,3.58),(.5,3.72)]
    for k in range(6):s=3.72+k*.13;p+=[(.54,s),(.62,s+.045),(.62,s+.075),(.54,s+.12)]
    p+=[(.55,4.52),(.5,4.56),(.4,4.56),(.17,4.3),(.17,3.9),(0,3.9)]
    thr=rev(p,c,d,32)
    # leak-off port through the cap, with a window in its side
    port=ring(.53,.28,16.4,17.88,C,Z,32,.06)
    r=np.array([np.cos(CA),np.sin(CA),0]);t=np.cross(Z,r)
    port=work(*port,'DIFFERENCE',[prism(rr(.16,.11,.07,(0,17.63)),r*.1,t,Z,.7,0)])
    return put(NAME,[(noz[0],noz[1],1),(V,F,0),core,ringb+(2,),boss,uh,thr,port+(2,)],['inj_steel','inj_dark','inj_bright'],ang=34)

def cap():
    r=np.array([np.cos(CA),np.sin(CA),0]);t=np.cross(Z,r);zc=16.58
    V,F=rev([(.5,15.74),(1.1,15.74),(1.2,15.84),(1.2,16.0),(1.17,16.03),(1.2,16.06),(1.2,17.26),(1.08,17.38),(.5,17.38)],C,Z,48,True)
    tower=prism(rr(.8,.67,.3,(0,zc)),r*.75,t,Z,1.75,.06)
    mouth=prism(rr(.9,.72,.32,(0,zc)),r*2.35,t,Z,.8,.08)
    V,F=work(V,F,'UNION',[tower,mouth])
    V,F=work(V,F,'DIFFERENCE',[prism(rr(.72,.54,.26,(0,zc)),r*2.05,t,Z,1.4,0)])
    parts=[(V,F)]
    for s in(-1,1):                                  # lugs on the two faces along the axis
        parts.append(rev([(.13,-.04),(.13,.17),(.09,.22)],r*2.75+Z*(zc+s*.7),Z*s,16))
    parts.append(rev([(.11,0),(.11,.95),(.07,1.02)],r*2.35-t*.93+Z*zc,r,16))          # key peg on the union side
    parts.append(prism(rr(.1,.2,.04,(-.87,zc)),r*2.35,t,Z,.45,.02))              # its foot
    for s in(-1,1):parts.append(prism(rr(.045,.15,.02,(s*.23,zc)),r*1.98,t,Z,.82,.015)+(1,))   # pins
    return put(NAME+'_connector_cap',parts,['inj_plastic','inj_gold'],ang=34)

def clamp():
    e=np.array([np.cos(EA),np.sin(EA)])
    L=[Point(0,0).buffer(1.27,quad_segs=12)]
    for s in(-1,1):L.append(unary_union([Point(0,0).buffer(1.08,quad_segs=12),Point(*(e*s*2.45)).buffer(.6,quad_segs=10)]).convex_hull)
    P=unary_union(L).buffer(.25,quad_segs=6).buffer(-.25,quad_segs=6)
    P=P.difference(unary_union([Point(0,0).buffer(.845,quad_segs=12)]+[Point(*(e*s*2.45)).buffer(.33,quad_segs=8) for s in(-1,1)]))
    V,F=prism(P,(0,0,11.45),X,Y,.45,.09)
    b=bmesh.new();vs=[b.verts.new(v) for v in V]
    for f in F:b.faces.new([vs[i] for i in f])
    n=Vector((*e,0))
    for d in np.concatenate([np.linspace(-2.0,-.9,6),np.linspace(.9,2.0,6)]):      # slices, so the bend is smooth
        bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),plane_co=n*d,plane_no=n,dist=1e-4)
    b.verts.index_update();V=np.array([v.co for v in b.verts]);F=[[v.index for v in f.verts] for f in b.faces];b.free()
    a=np.clip((np.abs(V[:,:2]@e)-.9)/1.1,0,1);V[:,2]+=.3*a*a*(3-2*a)                  # the bend: eyes sit higher
    return put(NAME+'_clamp',[(V,F)],'inj_clamp',ang=34)

def build():
    return [body(),cap(),clamp()]
