"""Dashboard, P2 Volvo XC70 2004, left-hand drive, automatic, facelift trim (wood round the centre stack).
Built directly in car coordinates. Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's (driver = left = +x).

SOURCES (other people's ad photos in olx-parts/interior/, looked at only, never copied)
 1109558630/01 (whole dash from the open driver door; the camera was fitted to it), 02 (cluster, radio, climate, from the
 driver's seat), 03 (passenger side from the open passenger door; second fitted view). 636968083/01-02 (same shell, earlier
 trim), 666663048/01 (passenger side, glovebox, airbag area, outlets), oto6119347398/01 (climate panel and switch row),
 oto6138033871/01 (cluster on its own). 1079081141 looked at. Later-model photos (959170458, 1039050423, 1084057689,
 1084057722, 1071216017, 1116420251, 518531651) not used.
 Car: windscreen, cabin_bulkhead and door_front from model/xc70_work.blend (glass underside and bulkhead sampled by ray,
 written into the functions zglass, yb, yk below).
SEEN IN THE PHOTOS
 one soft top pad from the windscreen to a rounded rear edge, dropping a little at both ends; a deep hood over the cluster
 that rises out of the pad and comes down at both ends; the hood's lip line runs on over the centre vents as a brow and
 turns down into the stack sides ("waterfall"); passenger face a big smooth convex surface down to a curved wood strip;
 glovebox lid under it with its handle and lock at the upper inboard corner; trapezoid centre speaker grille on the pad;
 two long demister slots at the glass with a sensor between; small side-window outlets on top at both ends; four
 rectangular face vents with horizontal louvres, a centre tab and thumb wheels (two in the middle, hazard switch between
 them); cluster with temperature, speedometer, tachometer and fuel gauges, silver rings, four displays; wood frame round
 the radio, climate panel and switch row; radio with a pocket on the driver side, display, buttons and two knobs;
 climate panel with fan and two temperature knobs, AUTO, three air distribution buttons, four buttons each side;
 row of 7 rocker switches and the lighter; light switch panel under the driver's end vent; knee panel seam under the cluster.
ESTIMATES
 EVERY size and position. Scaled from the 1-DIN radio (18 cm wide; frame 25.8 cm), steering wheel about 38 cm (photo
 only), stack on x 0, cluster centre x +39.5 (brief said about +37; the photo fit moved it 2.5 cm out and 4 cm deeper).
 Width: the dash ends at x +-73, not +-60. In the model the door skin is at x 88, the windscreen glass reaches x +-74 at
 its bottom edge, the front seats span x +-65, and the photo fit puts the end vents at about x +-65; the +-61 figure is the
 top of the window frame. Depths and heights: cameras fitted to 1109558630/01 and /03 (least squares on 21 and 14 marked
 points, lens 24 mm equivalent, camera height fixed by hand), then the shape changed until the outlines lined up
 (overlays in parts-out/dashboard/fit/, rounds r1 to r5).
 The pad's front edge follows the glass underside 0.2 cm below it; the hidden underside rests 0.6 cm off the bulkhead
 (cabin_bulkhead in xc70_work.blend, sampled by ray); the pad ends stay above the bulkhead's top shelf (z 95-96).
LEFT OUT  steering wheel, column and stalks, pedals, gear selector, console, all lettering and icons, the inside and hinges
 of the glovebox, the hidden underside and front of the dash (kept plain, sitting on the bulkhead), wiring, labels,
 ignition switch, the clear lens over the cluster."""
import numpy as np,bpy,bmesh,shapely
import shapely.validation
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit
from areas import haldex as hx
from areas.haldex import put,rev,cyl,ring,prism,rr,fix,solid,X,Y,Z

NAME='dashboard'
SPEC='interior/dashboard'
ORIGIN='car origin (ground under the middle of the front axle): built in car coordinates, place at (0,0,0)'

M=kit.MAT.setdefault
M('dash_pad',((.052,.054,.058),0,.78,1));M('dash_bezel',((.022,.023,.025),0,.5,1));M('dash_black',((.006,.006,.007),0,.6,1))
M('dash_button',((.030,.031,.034),0,.4,1));M('dash_wood',((.16,.035,.012),0,.1,1));M('dash_silver',((.55,.56,.58),.9,.25,1))
M('dash_red',((.55,.02,.012),0,.35,1));M('dash_dial',((.035,.036,.04),.2,.5,1));M('dash_lcd',((.10,.13,.02),0,.15,1))
M('dash_mark',((.75,.75,.72),0,.5,1));M('dash_grille',((.03,.031,.034),0,.7,1))

def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
# ---- the car round the dash (sampled from xc70_work.blend) ----
XE=73.                                                                  # dash ends at x +-XE
def yb(x):return 24.4+10.9*(np.minimum(abs(x),74)/60.)**2            # windscreen bottom edge
def zdrop(x):return .0062*np.maximum(abs(x)-55,0)**2                   # glass curves down near the pillars
def zglass(x,y):return 97.3+.57*(y-yb(x))-zdrop(x)                      # underside of the glass
def yg(x):return yb(x)+(98.75-97.3+zdrop(x))/.57                        # where the pad's front edge sits, 0.2 under the glass
_K=np.array([(40,44.9),(48,48.7),(56,52.8),(64,59.4),(72,66.0),(80,68.3),(88,69.4),(92,70.2)])
def yk(z,x):return float(np.interp(z,_K[:,0],_K[:,1]))+2.4*(min(abs(x),XE)/55.)**2+.6   # bulkhead face, 0.6 behind it
def ysh(x):return 63.5+8.5*(min(abs(x),62)/61.)**2                      # rear edge of the bulkhead's top shelf (z 95)
ZSH=96.25                                                               # underside of the dash on the shelf
# ---- the shell: a cage of hand-written sections, smoothed by subdivision ----
CL=39.5                                                                  # cluster centre x
def face(u):return -8.5*np.clip((u-15)/55.,0,1)**1.3                    # face moves forward towards the ends
def zlip(u):return -3.8*ss((u-45)/27.)                                  # rear edge drops towards the ends
def zcrest(u):return -4.5*ss((u-30)/42.)                                # top drops towards the ends
def back(x):
    """the hidden side, along the bulkhead and its shelf (points 13, 14, 15)"""
    return [(yk(60,x)+1.5,60.),(yk(89,x)+1.5,89.),(ysh(x)+3,ZSH)]
def front(x,zc):
    g=yg(x);return [(g+1.2,ZSH),(g,98.55),(g+12,100.6+.8*zc)]
def SIDE(x):
    """passenger face and the driver's outer end: pad, rounded rear edge, one big convex face down to z 61"""
    u=abs(x);f=face(u);zl=zlip(u);zc=zcrest(u)
    return front(x,zc)+[(58+.3*f,102.0+zc),(76+.6*f,101.0+.9*zc),(85.5+f,99.6+zl),(88.5+f,96.5+zl),(89.3+f,92+.6*zl),
        (89.8+f,86),(90.5+f,79),(89.5+f,70),(86.5+f,63),(80+f,61)]+back(x)
def HOOD(x):
    """driver: the hood over the cluster, the cluster face set back under it, the knee panel below"""
    t=(x-CL)/17.5
    return front(x,0)+[(60,103.0),(79,104.2-t*t),(88.5-t*t,103.2-1.2*t*t),(92-1.5*t*t,100.6-t*t),(89,97.6),
        (82.8,96.4),(82.8,85.2),(88.6,82.6),(89.4,72),(86.8,60)]+back(x)
def STACK(x):
    """centre: brow over the vents, then the stack face leaning back down to the console"""
    return front(x,0)+[(58,101.8),(76,100.8),(84.5,99.4),(87.8,97.2),(88.6,94.8),(89.2,88.5),(89.8,86.6),(90.8,70),
        (93.5,52),(88.5,49.5)]+[(yk(52,x)+2,52.),(yk(89,x)+1.5,89.),(ysh(x)+3,ZSH)]
KIND={'S':SIDE,'H':HOOD,'C':STACK}
COLS=[(73,'E'),(72.2,'S',0),(68,'S',0),(62.5,'S',0),(59.5,'H',.35),(57,'H',1),(50,'H',1),(43,'H',1),(36,'H',1),(29,'H',1),
      (22.5,'H',1),(19.8,'H',.35),(16.5,'S',0),(14.4,'S',0),(13.5,'C',.85),(12.7,'C',1),(8,'C',1),(0,'C',1),(-8,'C',1),
      (-12.7,'C',1),(-13.5,'C',.85),(-14.4,'S',0),(-18,'S',0),(-28,'S',0),(-40,'S',0),(-52,'S',0),(-62,'S',0),(-68,'S',0),
      (-72.2,'S',0),(-73,'E')]

def section(x,k,w=0):
    s=np.array(SIDE(x));return s if k=='S' else (1-w)*s+w*np.array(KIND[k](x))

def cage():
    R=[]
    for c in COLS:
        if c[1]=='E':                                                  # end: the last section drawn in, so the end rounds off
            p=section(np.sign(c[0])*72.2,'S');p=p.mean(0)+.9*(p-p.mean(0))
        else:p=section(*c)
        R.append(np.c_[np.full(len(p),c[0]),p])
    n=len(R);m=len(R[0]);V=np.concatenate(R)
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]
    F+=[tuple(range(m))[::-1],tuple((n-1)*m+j for j in range(m))]
    return V,F

def subd(V,F,lv=3):
    """Catmull-Clark through Blender's own modifier; returns the smoothed mesh in cm"""
    b=bmesh.new();vv=[b.verts.new(v/10) for v in V]
    for f in F:b.faces.new([vv[i] for i in f])
    bmesh.ops.recalc_face_normals(b,faces=b.faces);me=bpy.data.meshes.new('dash_cage');b.to_mesh(me);b.free()
    o=bpy.data.objects.new('dash_cage',me);kit.coll().objects.link(o)
    s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=lv;bpy.context.view_layer.update()
    ev=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    V2=np.array([v.co for v in ev.vertices])*10;F2=[tuple(p.vertices) for p in ev.polygons]
    bpy.data.objects.remove(o);bpy.data.meshes.remove(me);bpy.data.meshes.remove(ev);return V2,F2

def shell():return subd(*cage())

# ---- placing things on the shell ----
class Surf:
    def __init__(s,V,F):s.b=BVHTree.FromPolygons([Vector(v) for v in V],[list(f) for f in F])
    def fy(s,x,z):
        h=s.b.ray_cast(Vector((x,140,z)),Vector((0,-1,0)))
        return h[0].y if h[0] else s.b.find_nearest(Vector((x,110,z)))[0].y
    def tz(s,x,y):
        h=s.b.ray_cast(Vector((x,y,140)),Vector((0,0,-1)))
        return h[0].z if h[0] else s.b.find_nearest(Vector((x,y,105)))[0].z
    def ny(s,x,z):
        h=s.b.ray_cast(Vector((x,140,z)),Vector((0,-1,0)));return np.array(h[1]) if h[0] else Y
    def onface(s,VF,ys=1.):
        V,F=VF;V=np.array(V,float);V[:,1]=V[:,1]*ys+np.array([s.fy(x,z) for x,_,z in V]);return V,F
    def ontop(s,VF):
        V,F=VF;V=np.array(V,float);V[:,2]+=np.array([s.tz(x,y) for x,y,_ in V]);return V,F
def _pr(P,o,u,v,h,bev,step):
    V=[];F=[]
    for g in (P.geoms if hasattr(P,'geoms') else [P]):
        a,f=prism(g,o,u,v,h,bev,step);k=len(V);V+=list(a);F+=[tuple(i+k for i in q) for q in f]
    return np.array(V),F
def fp(P,front,depth,bev=.15,step=0):
    """outline P in (x,z), from y=front (towards the cabin, relative to the surface) back by depth"""
    return _pr(P,(0,front,0),X,Z,depth,bev,step)
def tp(P,low,h,bev=.15,step=0):
    """outline P in (x,y), from z=low (relative to the surface) up by h"""
    return _pr(P,(0,0,low),X,Y,h,bev,step)
def rbox(x0,x1,z0,z1,r,q=6):return rr((x1-x0)/2,(z1-z0)/2,r,((x0+x1)/2,(z0+z1)/2),q)
def band(L,w):return L.buffer(w/2,cap_style=2,join_style=1)
def trap(cx,cy,wf,wr,y0,y1,r):
    """trapezoid on the top: width wf at y0 (front), wr at y1"""
    return rnd(Polygon([(cx-wf/2,y0),(cx+wf/2,y0),(cx+wr/2,y1),(cx-wr/2,y1)]),r)
def rnd(P,r):return P.buffer(-r).buffer(r,quad_segs=6)

# ---- vents ----
def vent(S,name,cx,cz,w,ht,r,wheel=None,n=6):
    """face vent: bezel lining a pocket, dark back, louvres, tab, thumb wheel at x=wheel"""
    O=rbox(cx-w/2,cx+w/2,cz-ht/2,cz+ht/2,r);I=rbox(cx-w/2+.9,cx+w/2-.9,cz-ht/2+.9,cz+ht/2-.9,max(r-.8,.3))
    parts=[(*S.onface(fp(O.difference(I),.55,5.0,.25)),0),(*S.onface(fp(I.buffer(.1),-4.2,.6,.1)),1)]
    x0,x1=cx-w/2+.9,cx+w/2-.9
    for k in range(n):
        z=cz-ht/2+.9+(ht-1.8)*(k+.5)/n
        parts.append((*S.onface(fp(rbox(x0,x1,z-.08,z+.08,.05,2),-.6,2.4,.03)),0))
    tab=rbox(cx-1.1,cx+1.1,cz-.45,cz+.45,.3);parts.append((*S.onface(fp(tab,-.1,1.6,.15)),0))
    if wheel is not None:
        parts.append((*S.onface(fp(rbox(wheel-.35,wheel+.35,cz-1.6,cz+1.6,.3),.05,3.0,.1)),1))
    return put(name,parts,['dash_bezel','dash_black'],ang=40)
def cutvent(cx,cz,w,ht,r):return rbox(cx-w/2,cx+w/2,cz-ht/2,cz+ht/2,r)

def build():
    V,F=shell();S=Surf(V,F)
    sh=put('dashboard',[(V,F)],'dash_pad',ang=50)
    objs=[sh];cut=[]
    def C_face(P,depth=4.5):cut.append(S.onface(fp(P,3.,3.+depth,0)))
    def C_top(P,depth):cut.append(S.ontop(tp(P,-depth,depth+3.,0)))
    # face vents: driver end, centre driver, centre passenger, passenger end (x, z, width, height, corner, thumb wheel x)
    VE=[(65.5,86.5,12.,9.,1.8,60.2),(7.2,90.8,9.8,6.2,1.0,12.2),(-7.2,90.8,9.8,6.2,1.0,-12.2),(-65.5,86.5,12.,9.,1.8,-60.2)]
    for i,(cx,cz,w,ht,r,wh) in enumerate(VE):objs.append(vent(S,f'dashboard_vent_{i+1}',cx,cz,w,ht,r,wh));C_face(cutvent(cx,cz,w,ht,r))
    # side window outlets on top, near the ends
    for i,s in enumerate((1,-1)):
        y0,y1=67.4,70.9;O=trap(68.5*s,0,9.,7.6,y0,y1,1.0);I=O.buffer(-.7)
        parts=[(*S.ontop(tp(O.difference(I),-1.2,1.55,.2)),0),(*S.ontop(tp(I.buffer(.1),-1.3,.4,.05)),1)]
        for k in range(4):
            y=y0+.7+(y1-y0-1.4)*(k+.5)/4;parts.append((*S.ontop(tp(box(68.5*s-4.2,y-.09,68.5*s+4.2,y+.09).intersection(I.buffer(.05)),-1.0,.95,.02)),0))
        objs.append(put(f'dashboard_vent_{5+i}',parts,['dash_bezel','dash_black'],ang=40));C_top(O,1.2)
    # demister slots at the windscreen
    for i,s in enumerate((1,-1)):
        xx=np.linspace(4.5,44,34)*s;L=LineString([(x,yg(x)+3.6) for x in xx]);O=band(L,1.6);I=O.buffer(-.3)
        parts=[(*S.ontop(tp(O.difference(I),-1.8,2.0,.08)),0),(*S.ontop(tp(I.buffer(.05),-1.9,.3,0)),1)]
        for k in range(1,33):
            x=xx[0]+(xx[-1]-xx[0])*k/33;y=yg(x)+3.6;parts.append((*S.ontop(tp(box(x-.1,y-.75,x+.1,y+.75),-1.2,1.05,.02)),0))
        objs.append(put(f'dashboard_vent_{7+i}',parts,['dash_bezel','dash_black'],ang=40));C_top(O,1.8)
    # sensor between the demister slots
    p=(0,yg(0)+3.6);objs.append(put('dashboard_sun_sensor',[S.ontop(tp(Point(p).buffer(1.1,quad_segs=8),-.6,.85,.3)),
        S.ontop(tp(Point(p).buffer(.55,quad_segs=6),.2,.3,.12))],'dash_black',ang=40));C_top(Point(p).buffer(1.1,quad_segs=8),.6)
    # speaker grille
    G=trap(7.0,0,21.5,26.5,57.5,82.0,2.4);gh=[box(x-.22,y-.22,x+.22,y+.22) for x in np.arange(-6.5,20.5,.95) for y in np.arange(58.4,81.5,.95)]
    gh=[q for q in gh if G.buffer(-.7).contains(q)];GP=G.difference(unary_union(gh))
    objs.append(put('dashboard_speaker_grille',[(*S.ontop(tp(GP,-.25,.33,0)),0),(*S.ontop(tp(G.buffer(-.2),-.75,.3,.05)),1)],
        ['dash_grille','dash_black'],ang=40));C_top(G.buffer(.12),.5)
    # instrument cluster in the hood
    objs.append(cluster(S))
    # centre stack: wood frame, radio and climate in a pocket
    FR=rbox(-12.9,12.9,61.2,86.6,1.4);IN=rbox(-10.25,10.25,62.4,85.2,.5)
    objs.append(put('dashboard_trim_1',[S.onface(fp(FR.difference(IN),.55,1.4,.3))],'dash_wood',ang=40));C_face(FR.buffer(.05),.85)
    C_face(IN,3.4);objs+=stack(S)
    # hazard switch between the centre vents
    HZ=rbox(-1.7,1.7,92.0,94.8,.6);tri3=Polygon([(-1.1,92.7),(1.1,92.7),(0,94.3)]).buffer(.15)
    objs.append(put('hazard_switch',[(*S.onface(fp(HZ,.35,3.,.25)),0),(*S.onface(fp(tri3,.6,.4,.1)),1)],['dash_button','dash_red'],ang=40))
    C_face(HZ.buffer(.12),2.5)
    # light switch panel under the driver's end vent: rotary switch outboard, thumb wheel and two buttons inboard
    LP=rbox(59.2,71.6,72.4,80.2,1.2);C_face(LP.buffer(.12),1.2)
    lp=[(*S.onface(fp(LP,.35,1.5,.3)),0)]
    for bx in (61.9,64.7):lp.append((*S.onface(fp(rbox(bx-1.2,bx+1.2,73.3,75.1,.4),.75,.6,.15)),1))
    lp.append((*S.onface(fp(rbox(60.4,61.4,76.4,79.4,.45),.85,.8,.2)),1))
    objs.append(put('light_switch_panel',lp,['dash_bezel','dash_button'],ang=40))
    c=np.array([67.8,0,76.3]);c[1]=S.fy(c[0],c[2])+.35;d=S.ny(c[0],c[2])
    kn=[rev([(2.0,0),(2.0,.5),(1.9,1.3),(1.65,1.55),(0,1.6)],c,d,40)]
    kn.append(prism(rr(.25,1.45,.2),c+d*1.4,np.cross(d,Z)/np.linalg.norm(np.cross(d,Z)),Z,.5,.08))
    objs.append(put('light_switch_panel_knob',kn,'dash_button',ang=35))
    # wood strip over the glovebox and the lid
    sx=np.linspace(-16.6,-68.,48);sz=82.6+.9*np.sin(np.clip((sx+16.6)/46.,0,1)*np.pi)**.8-4.8*ss((-sx-46)/22)
    top_=[(x,z+1.05-.35*ss((-x-56)/12)) for x,z in zip(sx,sz)];bot=[(x,z-1.05+.35*ss((-x-56)/12)) for x,z in zip(sx,sz)]
    W=rnd(Polygon(top_+bot[::-1]),.5)
    objs.append(put('dashboard_trim_2',[S.onface(fp(W,.6,1.5,.4,.8))],'dash_wood',ang=40));C_face(W.buffer(.05),.9)
    lt=[(x,z-.5) for x,z in bot];GL=rnd(Polygon(lt+[(-61.,68.5),(-58.,63.5),(-19.2,63.0),(-17.4,64.4)]),1.2)
    GL=GL.intersection(box(-60,0,-17.4,100));GL=rnd(GL,1.0)
    C_face(GL.buffer(.3),2.2)
    hd=rbox(-28.4,-22.4,75.4,78.4,.7);lk=Point(-30.9,76.9).buffer(.75,quad_segs=8)
    gl=[(*S.onface(fp(GL.difference(hd),-.05,2.0,.3,.9)),0),(*S.onface(fp(hd,-1.0,1.0,.1)),1),(*S.onface(fp(rbox(-27.8,-23.0,76.4,77.8,.35),-.5,.6,.1)),1),
        (*S.onface(fp(lk,.2,.6,.15)),2),(*S.onface(fp(rr(.12,.5,.05,(-30.9,76.9)),.35,.2,.02)),1)]
    objs.append(put('glovebox_lid',gl,['dash_pad','dash_bezel','dash_silver'],ang=40))
    solid(sh,'DIFFERENCE',cut,ang=50)
    return objs

def cluster(S):
    """instrument cluster: dark face in the hood's back wall, four dials with silver rings, marks, needles, displays"""
    O=rnd(Polygon([(CL+16.4,85.0),(CL-16.4,85.0),(CL-16.4,93.0),(CL-11.5,95.3),(CL-4,96.2),(CL+4,96.2),(CL+11.5,95.3),(CL+16.4,93.0)]),1.2)
    yw=lambda VF:S.onface(VF)
    DI=((5.5,4.75,91.0),(-5.5,4.75,91.0),(12.9,2.35,91.3),(-12.9,2.35,91.3))
    parts=[(*yw(fp(O.difference(unary_union([Point(CL+dx,dz).buffer(r,quad_segs=16) for dx,r,dz in DI])),.15,1.0,.1)),0)]
    for dx,r,dz in DI:
        c=(CL+dx,dz)
        parts.append((*yw(fp(Point(c).buffer(r+.45,quad_segs=16).difference(Point(c).buffer(r,quad_segs=16)),.6,.6,.12)),1))
        parts.append((*yw(fp(Point(c).buffer(r,quad_segs=16),.0,.4,.0)),2))
        nt=27 if r>3 else 9;a0,a1=np.radians(225),np.radians(-45)
        for k in range(nt):
            a=a0+(a1-a0)*k/(nt-1);L=.9 if k%2==0 else .5
            p0=np.array(c)+(r-.25)*np.array([-np.cos(a),np.sin(a)]);p1=np.array(c)+(r-.25-L)*np.array([-np.cos(a),np.sin(a)])
            parts.append((*yw(fp(LineString([p0,p1]).buffer(.07,cap_style=2),.08,.12,0)),3))
        a=np.radians(212);tip=np.array(c)+(r-.6)*np.array([-np.cos(a),np.sin(a)])
        parts.append((*yw(fp(LineString([c,tip]).buffer(.13,cap_style=1),.4,.15,0)),4))
        parts.append((*yw(fp(Point(c).buffer(.75 if r>3 else .45,quad_segs=10),.6,.5,.15)),0))
        parts.append((*yw(fp(rbox(c[0]-1.6,c[0]+1.6,c[1]-3.3,c[1]-2.3,.15) if r>3 else rbox(c[0]-2.6,c[0]+2.6,85.7,87.0,.2),.22,.15,0)),5))
    return put('instrument_cluster',parts,['dash_bezel','dash_silver','dash_dial','dash_mark','dash_red','dash_lcd'],ang=40)

def stack(S):
    """radio, climate panel and switch row in the wood frame, and their knobs"""
    on=lambda P,f,d,b=.1:S.onface(fp(P,f,d,b))
    P=[(*on(rbox(-10.1,10.1,74.8,85.05,.3),-.55,2.9,.15),0),(*on(rbox(-10.1,10.1,66.7,74.65,.3),-.55,2.9,.15),0),
       (*on(rbox(-10.1,10.1,62.55,66.55,.3),-.55,2.9,.15),0)]
    pk=rbox(3.6,9.4,77.6,84.4,.4)
    P.append((*on(pk,-2.3,.4,.05),1))                                                # radio pocket floor
    P.append((*on(pk.buffer(.35).difference(pk),-.55,2.0,0),0))
    P.append((*on(rbox(-8.6,2.4,81.6,83.8,.2),-.45,.2,0),2))                          # display
    P.append((*on(rbox(-8.6,2.4,84.2,84.45,.05),-.45,.2,0),1))                        # CD slot
    for k in range(6):x=-8.0+k*1.9;P.append((*on(rbox(x-.75,x+.75,79.6,80.8,.25),-.2,.4),3))
    for k in range(4):x=-4.6+k*1.9;P.append((*on(rbox(x-.75,x+.75,77.4,78.4,.25),-.2,.4),3))
    for y,(x0,x1) in ((73.3,(5.6,9.6)),(71.5,(5.6,9.6)),(73.3,(-9.6,-7.8)),(73.3,(-7.6,-5.8)),(71.5,(-9.6,-7.8)),(71.5,(-7.6,-5.8))):
        P.append((*on(rbox(x0,x1,y-.75,y+.75,.35),-.2,.45),3))
    P.append((*on(rbox(-1.7,1.7,73.2,74.3,.45),-.2,.45),3))                         # AUTO
    for z in (71.9,70.6,69.3):P.append((*on(rbox(-1.9,1.9,z-.55,z+.55,.3),-.2,.4),3))   # air distribution
    for k in range(7):x=8.6-k*2.45;P.append((*on(rbox(x-1.05,x+1.05,63.2,65.6,.35),-.2,.55),3))
    P.append((*on(Point(-7.8,64.4).buffer(1.25,quad_segs=12).difference(Point(-7.8,64.4).buffer(.95,quad_segs=12)),-.25,.5,.05),4))
    P.append((*on(Point(-7.8,64.4).buffer(1.0,quad_segs=12),-1.2,.6,.05),1))
    objs=[put('centre_stack',P,['dash_bezel','dash_black','dash_lcd','dash_button','dash_silver'],ang=40)]
    for i,(x,z,r,h) in enumerate(((6.5,76.3,1.15,1.5),(-8.7,76.3,.95,1.3),(7.6,68.6,1.1,1.3),(3.6,70.4,1.1,1.3),(-3.6,70.4,1.1,1.3))):
        c=np.array([x,S.fy(x,z)-.4,z]);d=S.ny(x,z)
        objs.append(put(f'centre_stack_knob_{i+1}',[rev([(r*.95,0),(r,.15),(r,h*.75),(r*.92,h),(0,h)],c,d,32)],'dash_button',ang=35))
    return objs
