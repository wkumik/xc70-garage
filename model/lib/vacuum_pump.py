"""Brake vacuum pump, Volvo 30731825 (ixetic), D5 2.4, driven from the end of a camshaft.
Coordinates cm: x left, y rear, z up. ORIGIN = centre of the drive coupling on the mounting face. Drive axis along x,
the coupling faces +x (into the cylinder head), the body sticks out to -x.

SOURCES (breaker's ad, looked at only; wheels/1107146753 holds the same six pictures)
 olx-parts/engine/oto6151304173/01.jpg side, flange edge and cover edge      02.jpg drive side, outlet in front
                                03.jpg side, ears and ribs                    04.jpg close-up of coupling and seal
                                05.jpg back cover, square on                  06.jpg close-up of the lettering
SEEN IN THE PHOTOS
 Drive coupling: round, two drive dogs, pocket between them, oil tube with O-ring and bore. Ribbed collar with 3 tabs seen.
 Seal ring in a groove round the spigot, extra lobe of the face at one side. 2 mounting ears at the flange and a third
 lug on a long arm set deeper, all with holes, ribs on them. Cover with 4 Torx screws, 4 long raised panels, VOLVO / 30731825 / ixetic Germany.
 Capped stub on a round boss of the cover. Vacuum outlet: thick round housing, fitting with bead and red seal.
ESTIMATES
 EVERY size. Scale: lug holes taken as 8.5 (M8) and Torx heads as about 1 cm (53 px/cm in 05); coupling dia 4.4 from that.
 Depth and heights along x from the side views 01 and 03 (not square on, about +-0.5 cm).
 Ear places fitted from 02, 04 and 05 (about +-1 cm); the ear on the outlet side is hidden behind the cover in 05.
 Turn of the pump about its axis in the car: taken as photo 05 seen from -x with the capped stub on top. Not known.
 Angle of the coupling dogs (it turns). Outlet axis depth.
LEFT OUT  mounting bolts (none in the photos), thread in one ear hole, small casting stamps, date marks, arrow,
 whatever is inside the coupling pocket and the outlet, the fourth side of the collar (hidden, left plain)."""
import numpy as np,bpy,bmesh,shapely
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely import affinity
import kit
from areas.haldex import put,prism,rev,cyl,ring,spline,X,Y,Z

NAME='vacuum_pump'
SPEC='engine_head/vacuum_pump'
ORIGIN='centre of the drive coupling on the mounting face'

M=kit.MAT.setdefault
M('vp_cast',((.19,.182,.165),.55,.52,1));M('vp_cover',((.27,.262,.245),.6,.48,1));M('vp_steel',((.25,.23,.19),.85,.36,1))
M('vp_screw',((.34,.33,.31),.85,.35,1));M('vp_rubber',((.012,.012,.013),0,.55,1));M('vp_red',((.20,.022,.012),0,.45,1))

# ---- places: (u,v) as seen on the back cover in photo 05, u to the right, v up; y = -u, z = v ----
def px(x,y):return ((x-604)/53.,(455-y)/53.)
EARS={'long':px(220,305),'low':px(358,768),'hid':(4.0,2.0)}
SCREWS=[px(657,204),px(256,519),px(952,515),px(556,752)]
COVER=[px(*p) for p in [(600,183),(695,192),(722,240),(800,290),(868,368),(892,448),(955,470),(985,522),(955,562),(898,578),(858,662),(778,730),(690,766),(610,772),(585,792),(530,790),(500,755),(435,728),(360,662),(305,570),(238,552),(222,518),(245,482),(292,470),(302,398),(360,312),(450,240),(560,190)]]
COVER=[tuple(q) for q in spline(COVER+COVER[:2],4)[2:-6]]
BOSS=px(565,250)                      # boss of the capped stub
OD=np.array((.57,-.82))               # outlet direction
O0=np.array((4.9,-2.0));O1=O0+OD*3.4;O2=O1+OD*2.7;OW=3.1     # start, end of housing, tip; depth behind the face

def C(c,r,q=12):return Point(c).buffer(r,quad_segs=q)
def soft(P,r=.3):return P.buffer(r).buffer(-r).buffer(-r*.6).buffer(r*.6)
def flip(P):return affinity.scale(P,-1,1,origin=(0,0))
def slab(P,x0,x1,bev=.14):
    """Outline in (u,v) as a plate from x0 to x1."""
    P=flip(P)
    gs=[P] if P.geom_type=='Polygon' else list(P.geoms)
    return [prism(g,(x0,0,0),Y,Z,x1-x0,bev) for g in gs]
def at(u,v,w):return np.array((-w,-u,v))          # w = depth behind the mounting face
def arm(a,b,ra,rb):return unary_union([C(a,ra),C(b,rb)]).convex_hull

def body():
    cov=soft(Polygon(COVER),.35)
    ears=unary_union([arm(EARS['low'],(-2.6,-3.4),1.02,1.5),arm(EARS['hid'],(2.2,1.0),.9,1.5)])
    holes=unary_union([C(p,.43,8) for p in EARS.values()])
    face=soft(unary_union([C((0,0),4.3,24),C((-3.45,.22),1.85),ears]),.5).difference(holes)
    P=[]
    P+=slab(face,-1.25,0,.14)
    P+=slab(soft(unary_union([C((0,-.35),4.7,24),arm((-2.6,-3.4),(0,0),1.3,3)]),.4).difference(holes.buffer(.45)),-2.6,-1.0,.25)
    # the long arm sits deeper than the flange (side view 03, seen from the front in 04 behind the coupling)
    P+=slab(arm(EARS['long'],(-3.6,1.6),1.0,1.45).difference(holes),-3.7,-2.45,.16)
    deep=soft(unary_union([cov.buffer(-.3)]+[C(s,.82) for s in SCREWS]),.2)
    P+=slab(deep,-4.42,-2.35,.22)
    P+=slab(cov.buffer(-.1),-4.5,-4.2,.04)                                  # joint face under the cover
    # raised rims round the ear holes
    for k,p in EARS.items():
        x1=-2.45 if k=='long' else 0
        x0=-3.95 if k=='long' else -1.5
        P+=slab(C(p,.82).difference(C(p,.43,8)),x0,x0+.35,.08)
    # ribs behind the ears
    for p,q,off,w,sg,H in [(EARS['long'],(-3.9,1.4),(-.55,.55),2.55,-1,1.4),(EARS['low'],(-2.5,-3.1),(-.55,.55),1.1,1,2.0),(EARS['hid'],(2.4,1.2),(0,),1.1,1,1.15)]:
        p=np.array(p);q=np.array(q);d=(q-p)/np.linalg.norm(q-p);n=np.array((-d[1],d[0]))
        for o in off:
            a=p+d*.75+n*o;b=q+n*o;L=np.linalg.norm(b-a)
            ex=at(*d,0)-at(0,0,0);ey=np.array((-sg*1.,0,0));nn=np.cross(ex,ey)
            P.append(prism(Polygon([(0,0),(L,0),(L,H),(L*.8,H*.9),(0,.25)]),at(*a,w)-nn*.14,ex,ey,.28,.07))
    # small round-headed pin by the long arm (side view 03)
    P.append(rev([(.34,0),(.34,.35),(.26,.55),(.12,.66)],at(-5.45,2.25,3.62),(-1,0,0),16))
    # outlet housing
    d=at(*OD,0);P.append(rev([(1.2,-1.6),(1.55,-.2),(1.55,2.5),(1.68,2.65),(1.68,3.25),(1.48,3.4),(.8,3.4)],at(*O0,OW),d,40))
    # boss of the capped stub
    P.append(rev([(1.22,0),(1.22,.95),(1.08,1.1),(.78,1.14),(.74,1.5),(.62,1.6)],at(*BOSS,5.75),(-1,0,0),36))
    # spigot lip inside the seal ring
    P.append(ring(3.5,3.22,-.05,.16,(0,0,0),X,64,.04))
    put(NAME,P,'vp_cast',ang=35)

def cover():
    cov=soft(Polygon(COVER),.35);P=[]
    P+=slab(cov,-5.75,-4.5,.2)
    inner=cov.buffer(-.55).difference(unary_union([C(s,.95) for s in SCREWS]+[C(BOSS,1.55)]))
    P+=slab(cov.difference(cov.buffer(-.38)),-5.98,-5.7,.09)             # outer rim
    for x0,x1,v0,v1 in [(-4.9,-2.68,-3.5,2.3),(-2.45,-.52,-4.6,3.1),(-.29,1.45,-4.9,3.5),(1.68,3.72,-4.4,3.5)]:
        g=box(x0,v0,x1,v1).intersection(inner)
        if g.geom_type!='Polygon':g=max(g.geoms,key=lambda q:q.area)
        P+=slab(soft(g,.45),-6.0,-5.7,.09)
    for s in SCREWS:P+=slab(C(s,.82),-6.02,-5.7,.1)
    P+=slab(C(px(300,465),.3),-6.0,-5.7,.08)
    put(NAME+'_cover',P,'vp_cover',ang=35)

def lettering():
    """Raised letters on the panels, read top to bottom."""
    out=[]
    for i,(t,u,v,L,h) in enumerate([('VOLVO',2.68,-.4,5.0,1.2),('30731825',.58,-.8,4.6,1.05),('ixetic Germany',-1.48,-1.0,5.3,.98)]):
        cu=bpy.data.curves.new('vp_t','FONT');cu.body=t;cu.size=1;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.04;cu.resolution_u=5
        o=bpy.data.objects.new('vp_t',cu);kit.coll().objects.link(o);bpy.context.view_layer.update()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);bpy.data.curves.remove(cu)
        co=np.array([q.co for q in me.vertices]);lo=co.min(0);hi=co.max(0);mid=(lo+hi)/2
        sx=L/(hi[0]-lo[0]);sy=h/(hi[1]-lo[1])
        V=[at(u,v,6.04)+np.array((0,0,-1.))*(q[0]-mid[0])*sx+np.array((0,-1.,0))*(q[1]-mid[1])*sy+np.array((-1.,0,0))*q[2] for q in co]
        b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.recalc_face_normals(b,faces=b.faces)
        b.verts.ensure_lookup_table();b.to_mesh(me);co2=np.array([q.co for q in me.vertices]);b.free()
        V=[at(u,v,6.04)+np.array((0,0,-1.))*(q[0]-mid[0])*sx+np.array((0,-1.,0))*(q[1]-mid[1])*sy+np.array((-1.,0,0))*q[2] for q in co2]
        out.append((V,[tuple(p.vertices) for p in me.polygons]));bpy.data.meshes.remove(me)
    put(NAME+'_lettering',out,'vp_screw',ang=30)

def screws():
    t=np.linspace(0,2*np.pi,48,endpoint=False);r=.24+.045*np.cos(6*t);star=Polygon(np.c_[r*np.cos(t),r*np.sin(t)])
    for i,(u,v) in enumerate(SCREWS):
        p=at(u,v,6.0);d=(-1,0,0)
        P=[rev([(.58,0),(.58,.12),(.5,.18),(.47,.2)],p,d,28)]
        P.append(prism(C((0,0),.47,8).difference(star),p+np.array((-.15,0,0)),-Y,Z,.33,.05))
        P.append(cyl(.34,.1,.24,p,d,16,.02))
        put(f'{NAME}_screw_{i+1}',P,'vp_screw',ang=30)

def seal():
    t=np.linspace(0,2*np.pi,97)[:-1]
    P=[rev([(3.67+.17*np.cos(a),.03+.17*np.sin(a)) for a in np.linspace(0,2*np.pi,10,endpoint=False)],(0,0,0),X,96,True)]
    # groove walls round the ring and round the side lobe
    groove=[ring(3.99,3.86,-.05,.1,(0,0,0),X,72,.03)]
    lobe=unary_union([C((-4.45,.25),.72)]);rim=lobe.difference(lobe.buffer(-.16)).difference(C((0,0),3.95,32))
    put(NAME+'_seal',P,'vp_rubber',ang=40)
    put(NAME+'_seal_land',groove+slab(rim,-.05,.1,.03),'vp_cast',ang=35)

def coupling():
    P=[]
    # collar with three tabs (stays with the body)
    P.append(ring(2.98,2.3,-.02,.55,(0,0,0),X,56,.08))
    P.append(ring(2.82,2.3,.45,.92,(0,0,0),X,56,.07))
    for a in (-135,-15,105):            # as photo 04
        a=np.radians(a);e=np.array((0,-np.cos(a),np.sin(a)));s=np.cross(X,e)
        P.append(prism(box(2.55,-.5,3.22,.5),(0,0,0),e,s,1.12,.1) if np.cross(e,s)@X>0 else prism(box(2.55,-.5,3.22,.5),(0,0,0),e,-s,1.12,.1))
    put(NAME+'_collar',P,'vp_cast',ang=35)
    P=[]
    a=np.radians(20);e=np.array((0,-np.cos(a),np.sin(a)));s=np.cross(X,e)          # e: towards one dog
    disc=C((0,0),2.2,18)
    P.append(cyl(2.2,.0,1.72,(0,0,0),X,72,.16))
    P.append(prism(disc.difference(box(-.98,-.85,.98,.85)),(1.6,0,0),e,s,.55,.1))
    for k in (-1,1):
        g=box(1.05,-.68,2.4,.68) if k>0 else box(-2.4,-.68,-1.05,.68)
        P.append(prism(g.intersection(C((0,0),2.12,18)),(2.05,0,0),e,s,1.08,.13))
    P.append(ring(.92,.5,1.65,1.98,(0,0,0),X,40,.09))                              # washer
    P.append(rev([(.22,1.7),(.54,1.7),(.54,2.05),(.49,2.1),(.49,3.25),(.6,3.3),(.6,3.38),(.45,3.4),(.45,3.62),(.6,3.66),(.6,3.86),(.54,3.92),(.24,3.92),(.22,3.88)],(0,0,0),X,32,True))
    put(NAME+'_coupling',P,'vp_steel',ang=35)
    put(NAME+'_oring',[rev([(.55+.11*np.cos(t),3.51+.11*np.sin(t)) for t in np.linspace(0,2*np.pi,10,endpoint=False)],(0,0,0),X,32,True)],'vp_rubber',ang=40)

def outlet():
    d=at(*OD,0);L=float(np.linalg.norm(O2-O1))
    prof=[(.78,-.4),(1.14,-.4),(1.14,1.35),(1.08,L-1.05),(.94,L-.9),(.94,L-.7),(1.14,L-.55),(1.14,L-.34),(.98,L-.22),(.98,L-.05),(.94,L),(.8,L),(.78,L-.06)]
    put(NAME+'_outlet',[rev(prof,at(*O1,OW),d,40,True)],'vp_cast',ang=35)
    put(NAME+'_outlet_seal',[ring(.8,.6,L-.7,L+.07,at(*O1,OW),d,32,.04)],'vp_red',ang=35)

def cap():
    p=at(*BOSS,7.25);d=(-1,0,0)
    put(NAME+'_cap',[rev([(.62,0),(.66,.15),(.6,.5),(.56,1.5),(.6,1.75),(.58,2.0),(.48,2.22),(.3,2.36),(.1,2.42)],p,d,32)],'vp_rubber',ang=40)

def build():
    body();cover();lettering();screws();seal();coupling();outlet();cap()
    return [o for o in bpy.data.objects if o.name.startswith(NAME)]
