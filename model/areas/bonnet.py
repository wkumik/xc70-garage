"""Bonnet, shown open: underside (inner frame, insulation pad, clips, striker, washer hose), hinges and gas struts.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. All parts are drawn CLOSED and hung on the empty mesh
'bonnet_pivot'; OPEN_DEG=0 gives the closed bonnet. Must run AFTER 'body' (body.py makes the 'bonnet' object).

SOURCES
 Owner's photos engine/IMG_20261228_1356xx (2026-12-28): 135621 and 135703 open bonnet from front left, 135623 and 135631
 underside and struts from the front, 135706 and 135708 side views. Base mesh: outline and curve of the bonnet itself.
SEEN IN THE PHOTOS
 two gas struts, cylinder on top, thin rod at the bottom, from the inner wing outboard of the strut tower to the bonnet's side;
 flat painted hinge arm at each rear corner with 2 nuts on the bonnet; black felt pad with round hollows over most of the
 underside, its rear edge set back in the middle; painted frame showing round it, wide at the sides and the rear;
 black washer hose on the right side; oval black stoppers in the rear band.
ESTIMATES
 EVERY size and position below, and the opening angle. The hinge line is chosen on the mesh's rear corners (x +-71.5).
 The frame's ribs, cross braces and lightening holes are hidden under the pad: invented, kept plain.
 Clip count (10) and places, striker, hinge brackets on the body and their 2 bolts each, strut ball studs, hose run.
LEFT OUT  seal strips, the hollows' exact shapes, labels, wiring."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,hexbolt,X,Y,Z

OPEN_DEG=55.                 # opening angle, 0 = closed
HINGE=(71.5,26.,90.)         # x (+- for the two hinges), y, z of the hinge line
STRUT_LOW=(66.,-16.,79.)     # ball on the body (left; right mirrored)
STRUT_UP=(72.,7.)            # x, y of the ball on the bonnet, closed
def _pairs(*n):return tuple(q+s for q in n for s in('','_r'))
REPLACES=('bonnet_pivot','bonnet_inner_frame','bonnet_insulation','bonnet_striker','bonnet_washer_hose')+tuple(f'bonnet_insulation_clip_{i}' for i in range(1,11))+_pairs('bonnet_hinge','bonnet_hinge_bracket','bonnet_strut','bonnet_strut_rod','bonnet_strut_mount','bonnet_strut_stud','bonnet_bump_stop')
kit.MAT.setdefault('insulation',((.032,.029,.026),0,.97,1))
kit.MAT.setdefault('chrome',((.6,.6,.6),1,.22,1))
kit.MAT.setdefault('bolt',((.30,.27,.21),.8,.45,1))

def underside():
    """height of the bonnet's inner sheet over (x,y), and its outline in plan"""
    o=bpy.data.objects['bonnet'];me=o.data;V=np.array([v.co[:] for v in me.vertices])*10
    if len(me.materials)>2:me.materials[2]=kit.mat('paint')       # the inner sheet is painted like the car, not black lining
    F=[list(p.vertices) for p in me.polygons if p.material_index==2]
    k=sorted({i for f in F for i in f});a=LinearNDInterpolator(V[k,:2],V[k,2]);b=NearestNDInterpolator(V[k,:2],V[k,2])
    T=BVHTree.FromPolygons(V.tolist(),[list(p.vertices) for p in me.polygons if p.material_index==0])
    def one(x,y):          # never closer to the outer skin than the sheet is meant to be (rear edge, rolled rim)
        h=T.ray_cast(Vector((x,y,300.)),Vector((0,0,-1)))[0];return np.inf if h is None else h.z-1.25
    def s(x,y):
        x,y=np.asarray(x,float),np.asarray(y,float);z=a(x,y);z=np.where(np.isnan(z),b(x,y),z)
        return np.minimum(z,np.array([one(i,j) for i,j in zip(x.ravel(),y.ravel())]).reshape(z.shape))
    P=unary_union([Polygon(V[f][:,:2]).buffer(.05) for f in F]);P=max(getattr(P,'geoms',[P]),key=lambda g:g.area)
    return s,Polygon(P.exterior).simplify(.2)

def hang(s,P,top,thick,bev=.3,step=3.,dent=()):
    """plate that follows the bonnet: its faces lie top and top+thick cm under the inner sheet. dent: (x, y, r, depth)"""
    V,F=prism(P,(0,0,0),X,Y,thick,bev,step);V=np.array(V);x,y,h=V.T.copy();z=s(x,y)-top-thick+h
    for cx,cy,r,d in dent:z=z+np.where(h<thick*.5,1.5*d*np.exp(-(((x-cx)**2+(y-cy)**2)/r**2)**2),0)
    V[:,2]=z;return V,F

def frame(s,O):
    """inner stiffening frame: channel round the edge, a cross member, an X brace, lightening holes"""
    I=O.buffer(-2.)
    band=I.difference(O.buffer(-7.5))
    rear=I.intersection(box(-90,8,90,45)).difference(O.buffer(-11)).union(I.intersection(Polygon([(-34,0),(34,0),(46,40),(-46,40)])).difference(O.buffer(-13)))
    sides=I.intersection(unary_union([box(58,-40,90,45),box(-90,-40,-58,45)]))
    ribs=[LineString([(-62,-58),(60,8)]),LineString([(62,-58),(-60,8)]),LineString([(-74,-28),(74,-28)]),LineString([(0,-74),(0,-28)])]
    P=unary_union([band,rear,sides]+[l.buffer(3.2) for l in ribs]).intersection(I)
    holes=[Point(x,y).buffer(1.7) for x,y in((-40,-46.6),(40,-46.6),(-21,-37.4),(21,-37.4),(-45,-28),(-18,-28),(18,-28),(45,-28),(0,-45),(0,-60))]
    holes+=[rr(1.1,3.2,1.,(sx*68,y)) for sx in(-1,1) for y in(-30,-16,-1)]     # slots in the side rails
    holes+=[Point(x,y).buffer(1.3) for x,y in((-52,13),(-24,6),(24,6),(52,13))]
    P=P.difference(unary_union(holes))
    P=max(getattr(P,'geoms',[P]),key=lambda g:g.area).buffer(1.).buffer(-1.6).buffer(.6)
    put('bonnet_inner_frame',[hang(s,g,-.1,.95,.35,2.5) for g in getattr(P,'geoms',[P])],'paint',ang=45)

def pad(s,O):
    I=O.buffer(-5.5)
    half=[(0,-73),(30,-72),(46,-67),(58,-55),(66,-42),(67,-16),(63,-6),(66,4),(64,16),(55,14),(50,10),(45,12),(38,11),(30,0),(14,-5),(0,-6)]
    P=Polygon(half+[(-x,y) for x,y in half[::-1][1:-1]]).buffer(-2.5).buffer(2.5).intersection(I)
    P=max(getattr(P,'geoms',[P]),key=lambda g:g.area)
    dent=[(x,y,r,d) for x,y,r,d in((0,-58,6,.9),(-30,-52,5,.8),(30,-52,5,.8),(-47,-30,6.5,.9),(47,-30,6.5,.9),(-22,-12,4.5,.8),(22,-12,4.5,.8),(0,-28,9,.7),(-52,-6,4,.8),(52,-6,4,.8),(-40,9,4,.7),(40,9,4,.7))]
    put('bonnet_insulation',[hang(s,P,1.0,2.2,.7,1.8,dent)],'insulation',ang=50)
    C=((-25,-68),(25,-68),(-55,-50),(55,-50),(-62,-24),(62,-24),(-58,10),(58,10),(-18,-9),(18,-9))
    for i,(x,y) in enumerate(C):
        z=float(s(x,y))-3.2
        put(f'bonnet_insulation_clip_{i+1}',[rev([(1.5,0),(1.5,.3),(1.1,.6),(.45,.65)],(x,y,z+.1),-Z,20),cyl(.45,-.9,.1,(x,y,z),-Z,10,.05)],'plastic',ang=40)

def fittings(s):
    # striker: plate with 2 bolts and a wire loop that drops onto the latch (bonnet_latch at x0 y-76, pin top z 77)
    u=float(s(0,-74.5));P=[(-2.4,-76,float(s(-2.4,-76))),(-2.4,-76,73.8),(-1.5,-76,73.),(1.5,-76,73.),(2.4,-76,73.8),(2.4,-76,float(s(2.4,-76)))]
    plate=hang(s,rr(4.6,2.,1.,(0,-74.5)),.0,.45,.15,1.5)
    bolts=[q for sx in(-1,1) for q in hexbolt((sx*3.5,-73.8,float(s(sx*3.5,-73.8))-.45),-Z,1.,.6,.8,.25)]
    put('bonnet_striker',[plate,sweep(np.array(P),.42,10)]+[(V,F,1) for V,F in bolts],['steel','bolt'],ang=40)
    # washer hose: from beside the right hinge along the rear band to both jets
    Q=[(-66,18.5),(-62,17),(-52,14),(-40,10),(-30,7),(-28.4,5)]
    H=spline([(x,y,float(s(x,y))-1.75) for x,y in Q],8)
    Q2=[(-40,10),(-30,5),(-18,3.5),(0,3),(18,3.5),(28.4,5)]
    H2=spline([(x,y,float(s(x,y))-1.75) for x,y in Q2],8)
    clips=[cyl(.75,-.6,.6,(x,y,float(s(x,y))-1.75),X,12,.1) for x,y in((-52,14),(0,3))]
    put('bonnet_washer_hose',[sweep(H,.45,8),sweep(H2,.45,8)]+[(V,F,1) for V,F in clips],['rubber','plastic'],ang=40)
    z=float(s(33,8))
    put('bonnet_bump_stop',[prism(rr(3.2,1.4,1.3,(33,8)),(0,0,z-1.9),X,Y,1.9,.45)],'rubber',True,ang=40)

def hinges(s):
    x,y,z=HINGE
    u=lambda q:float(s(x-1.5,q))
    # moving arm: web from the pivot forward to the bonnet's side rail, flange under the rail with 2 nuts
    W=unary_union([Point(y,z).buffer(1.7),Polygon([(y+.8,z-1.5),(y+1,z+1.2),(19,u(19)-.1),(5,u(5)-.1),(5,u(5)-1.3),(16,u(16)-3.4)])]).buffer(-.3).buffer(.3)
    W=W.difference(unary_union([rr(1.3,.35,.3,(q,u(q)-1.9)) for q in(12.,17.)]))
    flange=hang(s,box(x-4.2,4.5,x+.1,19.5).buffer(-.8).buffer(.8),.9,.55,.15,2.)
    nuts=[]
    for q in(8.,16.):
        p=(x-2.2,q,float(s(x-2.2,q))-1.45);nuts+=[rev([(1.25,0),(1.25,.22),(1.,.3)],p,-Z,20),rev([(.8,.2),(.8,1.),(.55,1.2)],p,-Z,6),cyl(.4,1.1,1.8,p,-Z,10,.08)]
    pin=[cyl(.85,-1.5,.85,(x,y,z),X,20,.15),cyl(1.2,.3,.75,(x,y,z),X,20,.12)]
    put('bonnet_hinge',[prism(W,(x-.3,0,0),Y,Z,.6,.15),flange]+[(V,F,1) for V,F in nuts+pin],['paint','bolt'],True,ang=35)
    # fixed half on the body: upright ear behind the arm and a foot with 2 bolts
    ear=unary_union([Point(y,z).buffer(1.8),box(y-2.5,z-6.5,y+4,z-1)]).convex_hull
    foot=box(x-5.5,y-3.5,x-.4,y+5)
    bolts=[q for dy in(-1.8,3.2) for q in hexbolt((x-3.4,y+dy,z-5.9),Z,1.3,1.6,1.1,.45)]
    put('bonnet_hinge_bracket',[prism(ear,(x-1.1,0,0),Y,Z,.6,.15),prism(foot,(0,0,z-6.5),X,Y,.6,.15)]+[(V,F,1) for V,F in bolts],['paint','bolt'],True,ang=35)

def turn(p):
    """closed position -> open position"""
    a=np.radians(OPEN_DEG);x,y,z=p;dy,dz=y-HINGE[1],z-HINGE[2]
    return np.array((x,HINGE[1]+dy*np.cos(a)+dz*np.sin(a),HINGE[2]-dy*np.sin(a)+dz*np.cos(a)))

def struts(s):
    x,y=STRUT_UP;top=np.array((x,y,float(s(x,y))-2.6));low=np.array(STRUT_LOW)
    # ball on the bonnet (moves), ball on the inner wing (fixed)
    zt=float(s(x-2.2,y))
    put('bonnet_strut_stud',[hang(s,rr(2.6,1.8,.7,(x-1.8,y)),.0,.5,.15,1.5),sweep(np.array([(x-2.6,y,zt-.3),(x-2.6,y,top[2]),(x,y,top[2])]),.45,10),rev([(.3,-.8),(.8,-.4),(.8,.4),(.3,.8)],top,X,16)],'bolt',True,ang=40)
    lx,ly,lz=low
    put('bonnet_strut_mount',[prism(box(lx-6,ly-2,lx-1,ly+2).buffer(-.5).buffer(.5),(0,0,73.),X,Y,3.6,.3),cyl(.45,-3,0,low,X,10,.05),rev([(.3,-.8),(.8,-.4),(.8,.4),(.3,.8)],low,X,16)],'bolt',True,ang=40)
    T=turn(top);d=T-low;L=float(np.linalg.norm(d));d=d/L
    Lc=float(np.linalg.norm(top-low))-3.              # tube and rod are this long, so they also fit when closed
    eye=lambda p,e:cyl(1.15,-.9,.9,p,X,16,.3)
    put('bonnet_strut',[eye(T,0),cyl(.75,-2.6,-.6,T,d,16,.1),cyl(1.25,-Lc,-2.4,T,d,24,.25),ring(1.35,.4,-Lc-.5,-Lc+.6,T,d,24,.15)],'cover_black',True,ang=40)
    rod=[eye(low,0),cyl(.7,.5,2.8,low,d,14,.1),(*cyl(.5,2.6,max(L-Lc+2.,Lc),low,d,14,.05),1)]
    put('bonnet_strut_rod',[rod[0],rod[1],rod[2]],['plastic','chrome'],True,ang=40)
    print('BONNET strut length closed %.1f open %.1f tube %.1f'%(Lc+3,L,Lc))

def pivot():
    p=bpy.data.objects.new('bonnet_pivot',bpy.data.meshes.new('bonnet_pivot'));p.show_axis=True;kit.coll().objects.link(p);p.location=(0,HINGE[1]/10,HINGE[2]/10)
    moving=['bonnet','washer_nozzle','washer_nozzle_r','bonnet_inner_frame','bonnet_insulation','bonnet_striker','bonnet_washer_hose']+[f'bonnet_insulation_clip_{i}' for i in range(1,11)]+list(_pairs('bonnet_hinge','bonnet_strut_stud','bonnet_bump_stop'))
    inv=Matrix.Translation(p.location).inverted()
    for n in moving:
        o=bpy.data.objects.get(n)
        if o:o.parent=p;o.matrix_parent_inverse=inv
    p.rotation_euler.x=-np.radians(OPEN_DEG)

def build():
    for n in REPLACES:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
    s,O=underside()
    frame(s,O);pad(s,O);fittings(s);hinges(s);struts(s);pivot()
