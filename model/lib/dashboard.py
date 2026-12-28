"""Dashboard, P2 Volvo XC70 2004, left-hand drive, automatic, facelift trim. Built directly in car coordinates.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. All sizes and positions are ESTIMATES.

SOURCES (other people's ad photos in olx-parts/interior/, looked at only)
 1109558630/01-03 (the version followed: facelift, automatic, wood trim), 636968083/01-02 (earlier dash, same shell),
 666663048/01, 03 (passenger side, centre stack), oto6119347398/01 (climate panel), 1079081141/01, oto6138033871/01-02 (cluster).
 959170458, 1039050423, 1084057689, 1084057722, 518531651 show the NEXT generation dash: not used. 1071216017, 1116420251:
 also later-model centre panels, not used.
SEEN IN THE PHOTOS
 one-piece pad with a raised hood over the cluster; trapezoid speaker grille with a round sensor on it; two long demister
 slots at the windscreen; side window outlets on top at both ends; rectangular vents (not round): one each end, two in
 the centre with the hazard triangle between them; thumb wheels beside the vents; cluster with speedometer, tachometer,
 two small gauges, four displays; wood U frame round the centre stack; radio with a pocket on its driver side, CD slot,
 display, 4 knobs; climate panel with 3 knobs, AUTO, air distribution pad, 7 rocker switches and blanks, lighter socket; light
 switch panel under the left vent; glovebox lid with the curved wood strip and lock.
 EARLIER DASH differs: no wood round the stack, darker red strip, black cluster rings, other radio face.
ESTIMATES
 EVERY size and position. Scaled from: cabin width 120 cm (ends at x +-60), 1-DIN radio 18 cm, cluster to centre
 distance 37 cm. Windscreen edge y 60 (middle) to 76 (ends), z 96. Depth and heights judged by eye from the photos.
LEFT OUT  steering wheel, column and stalks, pedals, gear selector, console, wiring, all lettering and icons, the
 mechanism and inside of the glovebox, the underside and back of the dash (not seen), ignition switch, labels, clock/RTI."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
import kit
from areas import haldex as hx
from areas.haldex import put,rev,cyl,sweep,rr,walls,offs,fix,solid,X,Y,Z

NAME='dashboard'
SPEC='interior/dashboard'
ORIGIN='car origin (ground under the middle of the front axle): built in car coordinates, place at (0,0,0)'

M=kit.MAT.setdefault
M('dash_pad',((.075,.078,.083),0,.85,1));M('dash_low',((.048,.050,.055),0,.8,1));M('dash_bezel',((.026,.027,.030),0,.6,1))
M('dash_black',((.008,.008,.009),0,.5,1));M('dash_button',((.052,.054,.060),0,.45,1));M('dash_wood',((.145,.030,.008),0,.12,1))
M('dash_silver',((.45,.46,.48),.9,.25,1));M('dash_red',((.45,.012,.008),0,.35,1));M('dash_dial',((.12,.125,.13),.3,.5,1))
M('dash_lcd',((.020,.035,.012),0,.1,1));M('dash_mark',((.55,.56,.55),0,.5,1))

# ---------- shell profile ----------
# x, lip y, lip z, under-lip (y,z), face (y,z), low face (y,z), bottom (y,z)
KEYS=[(-60,99,88,(100,83),(103,75),(101,65),(96,60)),
      (-57,101,91.5,(104,85),(107.5,76),(104,63),(99,56.5)),
      (-50,101.5,93.5,(103.5,88),(105.5,79),(103.5,65),(99,55)),
      (-34,99,95,(102,89),(105.5,80),(103,65),(99,55)),
      (-19,99,94.5,(101.5,88.5),(103.5,80),(102,66),(99,55)),
      (-13,102,92.5,(101,89.5),(100.5,82),(102,66),(100,55)),
      (13,102,92.5,(101,89.5),(100.5,82),(102,66),(100,55)),
      (18,103.5,96,(101,92),(100,80),(102,68),(98,56)),
      (24,104.5,99.8,(102,97.3),(100.5,80),(103.5,68),(99,56)),
      (37,105.5,101.3,(102.8,98.6),(101,80),(104,68),(99.5,56)),
      (49,104.5,99.8,(102.3,96.5),(102,80),(104,68),(99.5,56)),
      (55,103.5,95,(104.5,89),(104.5,80),(103,66),(99,56)),
      (58,102,93,(104,87),(104.5,78),(102,66),(98,57)),
      (60,99,89,(100.5,84),(101,76),(99,67),(95,61))]
def yfront(x):return 60+16*(x/60.)**2
def profile(x):
    xs=[k[0] for k in KEYS]
    def I(f):return float(np.interp(x,xs,[f(k) for k in KEYS]))
    yl,zl=I(lambda k:k[1]),I(lambda k:k[2]);P=[(I(lambda k:k[j][0]),I(lambda k:k[j][1])) for j in (3,4,5,6)];yf=yfront(x)
    ctl=[(yf,96.2),(yf+.42*(yl-yf),97.3),(yl-7,zl+1.3),(yl-1.6,zl+.1),(yl,zl-2.2),P[0],P[1],P[2],P[3]]
    q=np.r_[[2*np.array(ctl[0])-ctl[1]],ctl,[2*np.array(ctl[-1])-ctl[-2]]];o=[]
    for i,n in zip(range(1,len(q)-2),(6,8,4,4,3,6,5,4)):
        a,b,c,d=q[i-1:i+3];m1=(c-a)/2;m2=(d-b)/2;L=np.linalg.norm(c-b)
        m1=m1*min(1,L/(np.linalg.norm(m1)+1e-9));m2=m2*min(1,L/(np.linalg.norm(m2)+1e-9))     # no overshoot
        for t in np.arange(n)/n:t2,t3=t*t,t*t*t;o.append((2*t3-3*t2+1)*b+(t3-2*t2+t)*m1+(-2*t3+3*t2)*c+(t3-t2)*m2)
    y7,z7=P[3];o+=[q[-2]]
    o+=[np.array(p) for p in ((yf+.78*(y7-yf),z7+.2),(yf+.45*(y7-yf),z7+4),(yf+.2*(y7-yf),72),(yf+.04*(y7-yf),85),(yf,92))]
    return np.array(o)
def shell():
    xs=sorted(set([-60,-59.3,-58,58,59.3,60]+[float(v) for v in np.arange(-57,57.1,1.5)]))
    S=[]
    for x in xs:
        p=profile(x);e=max(0,abs(x)-58)/2.          # round the two ends
        if e:c=p.mean(0);d=c-p;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;p=p+d*(1.3*e*e+.2*e)
        S.append([(x,y,z) for y,z in p])
    S=np.array(S);n,m,_=S.shape;V=list(S.reshape(-1,3))
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]
    for i in (0,n-1):
        g=Polygon(S[i][:,1:]);assert g.is_valid,'end profile crosses itself'
        v2,f=cdt(g);idx=[i*m+int(((S[i][:,1:]-p)**2).sum(1).argmin()) for p in v2]
        F+=[tuple(idx[k] for k in (q if i else q[::-1])) for q in f]
    return fix(V,F)

# ---------- helpers ----------
class Fr:
    """Local frame: a to the viewer's right, b up the face, c out of the face."""
    def __init__(s,o,n,up=(0,0,1)):
        n=np.array(n,float);n/=np.linalg.norm(n);v=np.array(up,float);v-=n*(v@n);v/=np.linalg.norm(v)
        s.o=np.array(o,float);s.n=n;s.v=v;s.u=np.cross(v,n)
    def p(s,a,b,c=0):return s.o+s.u*a+s.v*b+s.n*c
def cdt(P,step=0):
    """Triangles inside a polygon with holes; its outline points are the first ones and stay exact."""
    uv=[];E=[];loops=[]
    for L in [P.exterior]+list(P.interiors):
        c=list(L.coords)[:-1];k=len(uv);uv+=c;loops.append(list(range(k,k+len(c))));E+=[(k+i,k+(i+1)%len(c)) for i in range(len(c))]
    if step:
        x0,y0,x1,y1=P.bounds;a,b=[q.ravel() for q in np.meshgrid(np.arange(x0+step/2,x1,step),np.arange(y0+step/2,y1,step))];I=P.buffer(-step*.4)
        if not I.is_empty:k=shapely.contains_xy(I,a,b);uv+=list(zip(a[k],b[k]))
    v,_,f,ov,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,loops,2,1e-6,True)
    v=[tuple(q) for q in v]
    for i,o in enumerate(ov):
        if o:v[i]=tuple(uv[o[0]])
    g=[list(q) for q in f]
    a=sum((v[q[1]][0]-v[q[0]][0])*(v[q[2]][1]-v[q[0]][1])-(v[q[1]][1]-v[q[0]][1])*(v[q[2]][0]-v[q[0]][0]) for q in g)
    return np.array(v),(g if a>0 else [q[::-1] for q in g])
def slab(P,pt,c0,c1,bev=.2,step=0,m=0):
    """Outline P (in a,b) between depths c0 and c1; pt(a,b,c) -> point. Bevelled edges."""
    P=shapely.simplify(P,.02)
    if step:P=shapely.segmentize(P,step)
    bev=min(bev,(c1-c0)*.45)
    while bev>.02 and not offs(P,bev).is_valid:bev*=.5          # tight corners: smaller bevel, never a crossed outline
    bev=bev if bev>.02 else 0;A=offs(P,bev) if bev else P
    f=lambda p,t:[pt(a,b,t) for a,b in p]
    V,F=walls([(A,c0),(P,c0+bev),(P,c1-bev),(A,c1)] if bev else [(P,c0),(P,c1)],f);p,g=cdt(A,step)
    for t,s in ((c0,-1),(c1,1)):k=len(V);V=V+f(p,t);F=F+[tuple(k+i for i in q[::s]) for q in g]
    V,F=fix(V,F);return (V,F,m)
def pl(fr,P,c0,c1,bev=.15,m=0):return slab(P,fr.p,c0,c1,bev,0,m)
def R(w,h,r,c=(0,0)):return rr(w/2,h/2,min(r,w*.49,h*.49),c,5)
def disc(r,c=(0,0),q=8):return Point(c).buffer(r,quad_segs=q)
def turned(fr,a,b,prof,n=24,m=0):
    V,F=rev(prof,fr.p(a,b,0),fr.n,n);return (V,F,m)
def carve(o,c):
    """cut (V,F) out of an object, exact solver (the manifold one refuses this shell and does nothing)"""
    me=bpy.data.meshes.new('cut');me.from_pydata((np.asarray(c[0])/10).tolist(),[],[tuple(map(int,f)) for f in c[1]]);t=bpy.data.objects.new('cut',me);kit.coll().objects.link(t)
    d=o.modifiers.new('b','BOOLEAN');d.operation='DIFFERENCE';d.object=t;d.solver='EXACT';v0=hx.volume(o.data);bpy.context.view_layer.update()
    new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();old=o.data;n=old.name;o.data=new;bpy.data.meshes.remove(old);new.name=n
    bpy.data.objects.remove(t);bpy.data.meshes.remove(me)
    assert v0*.5<hx.volume(o.data)<v0-1e-4,'cut failed'
    hx.sharp(o.data,40)
def obj(name,parts,mats,ang=34):
    o=put(name,parts,mats[0],ang=ang)
    for k in mats[1:]:o.data.materials.append(kit.mat(k))
    mi=[]
    for p in parts:mi+=[p[2] if len(p)>2 else 0]*len(p[1])
    if len(mi)==len(o.data.polygons):o.data.polygons.foreach_set('material_index',mi)
    return o

# ---------- build ----------
def build():
    out=[]
    V,F=shell()
    bvh=BVHTree.FromPolygons([tuple(v) for v in V],[list(f) for f in F])
    def yf_(x,z):
        h=bvh.ray_cast(Vector((x,200,z)),Vector((0,-1,0)))[0];return h.y if h else 100.
    def zt(x,y):
        h=bvh.ray_cast(Vector((x,y,200)),Vector((0,0,-1)))[0];return h.z if h else 95.
    front=lambda a,b,c:(a,yf_(a,b)+c,b)
    top=lambda a,b,c:(a,b,zt(a,b)+c)
    def seat(x,z,w,h,tilt=1.):
        """frame lying on the face round (x,z)"""
        g=[(x+i*w*.45,z+j*h*.45) for i in (-1,0,1) for j in (-1,0,1)];P=np.array([(a,yf_(a,b),b) for a,b in g])
        A=np.c_[P[:,0]-x,P[:,2]-z,np.ones(9)];sx,sz,y0=np.linalg.lstsq(A,P[:,1],rcond=None)[0]
        sx,sz=np.clip(sx,-.5,.5)*tilt,np.clip(sz,-.6,.6)*tilt
        y=float(np.max(P[:,1]-sx*(P[:,0]-x)-sz*(P[:,2]-z)))
        return Fr((x,y,z),(-sx,1,-sz))
    body=obj(NAME,[(V,F,0)],['dash_pad','dash_low','dash_black','dash_bezel'],ang=40)
    cuts=[]
    def cut(s):V_,F_=s[0],s[1];cuts.append((V_,F_))

    # ----- vents -----
    def vent(name,fr,w,h,wheel,r=1.3,slats=5,vanes=True,thick=1.0,taper=0.,tab=True):
        def shape(dw,dh,rr_):
            g=R(w-dw,h-dh,rr_)
            if taper:g=Polygon([(a+taper*b*np.sign(a),b) for a,b in shapely.segmentize(g,1).exterior.coords])
            return g
        wz=1.5 if wheel else 0;iw=w-2*thick-wz;ic=-wheel*wz/2
        inner=R(iw,h-2*thick,.45,(ic,0))
        ring_=shape(0,0,r).difference(inner)
        P=[pl(fr,ring_,-2.6,.55,.28,0),pl(fr,shape(.6,.6,r),-3.6,-2.4,.1,1)]
        for i in range(slats):
            b=(h-2*thick)*((i+.5)/slats-.5)
            P.append(slab(R(iw+.2,.34,.12),lambda a,y,c,b=b:fr.p(a+ic,b+y*.35-c*.22,c+y*.9),-.45,.05,.08,0,2))
        if vanes:
            for i in (-2,-1,1,2):P.append(pl(fr,box(ic+i*iw/6-.09,-(h/2-thick),ic+i*iw/6+.09,h/2-thick),-2.7,-2.0,.04,2))
        if tab:
            bt=(h-2*thick)*(.5/slats if slats%2==0 else 0)
            P.append(pl(fr,R(min(2.6,iw*.34),.95,.45,(ic,bt)),-.6,.75,.25,3))
            P.append(pl(fr,box(ic-.3,bt-.3,ic+.3,bt+.3),-2.6,-.3,0,2))
        if wheel:
            a=wheel*(w/2-thick*.75-.45)
            P.append(pl(fr,R(1.0,h*.46,.4,(a,.2)),.4,.6,.05,1))
            P.append((*rev([(1.25,-.34),(1.5,-.2),(1.5,.2),(1.25,.34)],fr.p(a,.2,-.62),fr.u,20),2))
            for j in range(-3,4):P.append(pl(fr,box(a-.3,.2+j*.36-.07,a+.3,.2+j*.36+.07),.55,.74+.14*(1-(j/3.5)**2),.03,3))
            P.append(pl(fr,disc(.22,(a,-h*.34),4),.5,.65,.04,4))
        o=obj(name,P,['dash_bezel','dash_black','dash_button','dash_silver','dash_mark'])
        cut(pl(fr,shape(.3,.3,r),-3.9,9,0));return o
    # left end, centre pair, right end
    out.append(vent('dashboard_vent_1',seat(54.7,83.5,7.8,9.5,.7),7.8,9.8,1,1.4,6,taper=.04))   # wheel on the inner side
    # centre surround and the two centre vents
    cf=Fr((0,101.6,85.6),(0,1,.1))
    cen=Polygon([(-13.2,-5),(13.2,-5),(12.4,3.6),(10.8,4.8),(-10.8,4.8),(-12.4,3.6)]).buffer(-.8).buffer(.8)
    w2,w3=Fr(cf.p(6.45,-.9,.45),cf.n),Fr(cf.p(-6.45,-.9,.45),cf.n)
    out.append(vent('dashboard_vent_2',Fr(cf.p(-6.45,-.9,.45),cf.n),11.6,7.0,-1,1.0,5,thick=.75))
    out.append(vent('dashboard_vent_3',Fr(cf.p(6.45,-.9,.45),cf.n),11.6,7.0,1,1.0,5,thick=.75))
    out.append(vent('dashboard_vent_4',seat(-50.0,84.3,13,8.5,.8),13.0,8.6,-1,1.6,6,taper=-.05))
    # side window outlets on top of the pad
    for i,x in ((5,52.0),(6,-51.0)):
        y=89.5;n=np.array([0,-(zt(x,y+2)-zt(x,y-2))/4,1.]);fr=Fr((x,y,zt(x,y)+.15),n,(0,-1,0))
        out.append(vent(f'dashboard_vent_{i}',fr,11.0 if x<0 else 8.5,4.4,0,1.2,2,vanes=True,thick=.8,tab=False))
    # hole in the pad for the centre panel
    cut(pl(cf,cen,-4,9,0))

    # ----- cluster -----
    pocket=Polygon([(-14.2,-6.6),(14.2,-6.6),(14.6,-1),(13.4,3.2),(9,6.4),(3,7.6),(-3,7.6),(-9,6.4),(-13.4,3.2),(-14.6,-1)]).buffer(-1).buffer(1)
    K=Fr((36.5,95.4,87.2),(0,1,.06));K.u*=.95;K.v*=.95
    cut(pl(K,pocket,-.3,30,0))
    C=[pl(K,pocket.buffer(.35),-2.4,-.1,.1,1)]                                              # back of the pocket
    face=pocket.buffer(-1.3).intersection(box(-20,-5.7,20,20))
    C.append(pl(K,face,-.3,.35,.12,2))
    C.append(pl(K,pocket.buffer(.2).difference(pocket.buffer(-.75)),-.3,1.6,.35,0))         # surround
    C.append(pl(K,box(-14,-6.5,14,-4.9),-.3,3.6,.5,0))                                      # ledge under the dials
    def dial(a,b,r,n,a0,a1):
        C.append(turned(K,a,b,[(r+.35,.2),(r+.3,.8),(r+.08,.9),(r,.55),(r-.12,.42),(0,.42)],40 if r>3 else 28,3))
        C.append(pl(K,disc(r-.12,(a,b),12),.3,.46,.03,4))
        for i in range(n):
            t=np.radians(a0+(a1-a0)*i/(n-1));d=np.array([np.cos(t),np.sin(t)]);e=np.array([-d[1],d[0]])*.07
            p0=np.array([a,b])+d*(r*.73);p1=np.array([a,b])+d*(r*.9)
            C.append(pl(K,Polygon([p0+e,p1+e,p1-e,p0-e]),.4,.52,0,5))
        t=np.radians(a0);d=np.array([np.cos(t),np.sin(t)]);e=np.array([-d[1],d[0]]);c=np.array([a,b])
        C.append(pl(K,Polygon([c+e*.2-d*.4,c+d*r*.82+e*.05,c+d*r*.82-e*.05,c-e*.2-d*.4]),.55,.72,0,6))
        C.append(turned(K,a,b,[(r*.13,.4),(r*.13,.8),(r*.09,.95),(0,.95)],18,1))
    dial(-4.5,.1,4.2,17,212,-32)       # speedometer (driver's left)
    dial(4.5,.1,4.2,17,212,-32)        # tachometer
    dial(-10.9,-.4,2.0,5,160,20);dial(10.9,-.4,2.0,5,160,20)
    for a,w in ((-10.6,5.0),(10.6,5.0)):C.append(pl(K,R(w,1.6,.25,(a,-3.7)),.3,.45,.04,7))
    for a in (-4.5,4.5):C.append(pl(K,R(3.4,1.5,.3,(a,-2.1)),.4,.56,.04,7))
    C.append(pl(K,Polygon([(-.55,-3.1),(.55,-3.1),(0,-2.15)]),.3,.5,0,6))
    for s in (-1,1):C.append(pl(K,Polygon([(s*1.2,4.2),(s*.3,4.75),(s*.3,3.65)]),.3,.45,0,7))
    out.append(obj('instrument_cluster',C,['dash_low','dash_black','dash_bezel','dash_silver','dash_dial','dash_mark','dash_red','dash_lcd']))

    # ----- centre stack -----
    top_,bot=np.array([0,103.2,81.0]),np.array([0,111.0,55.5]);mid=(top_+bot)/2;d=top_-bot;L=np.linalg.norm(d);d/=L
    S=Fr(mid,np.cross((1,0,0),d) if np.cross((1,0,0),d)[1]>0 else -np.cross((1,0,0),d),d)
    h=L/2
    def side(z):return float(np.interp(z,[-h,-h+4,-5,1,6,h],[10.6,10.1,9.6,10.5,11.3,11.4]))     # half width of the panel
    bs=np.linspace(-h,h,30);outline=Polygon([(side(b),b) for b in bs]+[(-side(b),b) for b in bs[::-1]]).buffer(-.5).buffer(.5)
    ST=[pl(S,outline,-8.5,0,.25,0)]
    obj_st=obj('centre_stack',ST,['dash_bezel','dash_black','dash_button','dash_silver','dash_lcd','dash_mark','dash_red'])
    solid(obj_st,'DIFFERENCE',[pl(S,R(3.4,8.6,.5,(-7.7,7.3)),-2.6,2,0)[:2]],34)           # pocket on the driver's side
    E=[]
    def btn(a,b,w,hh,r=.25,m=2,c=.32):E.append(pl(S,R(w,hh,r,(a,b)),-.2,c,.12,m))
    def mark(a,b,w,hh,m=5,c=.36):E.append(pl(S,box(a-w/2,b-hh/2,a+w/2,b+hh/2),.1,c,0,m))
    # radio
    E.append(pl(S,R(20.6,.22,.1,(0,2.55)),-.1,.12,0,1))
    btn(2.5,10.9,13.6,1.15,.5,3,.12);E.append(pl(S,R(12.4,.42,.2,(2.5,10.9)),-.1,.18,0,1))
    btn(2.0,8.5,8.6,2.5,.3,1,.22);E.append(pl(S,R(7.6,1.7,.15,(2.0,8.5)),0,.3,.04,4))
    for b in (10.0,8.7,7.4):btn(-4.3,b,2.3,.95);btn(8.3,b,2.3,.95)
    for i in range(6):
        a=-3.0+i*1.75;E.append(turned(S,a,4.6,[(.62,-.2),(.6,.35),(.45,.45),(0,.45)],16,2))
    btn(-7.9,4.6,2.6,1.0);btn(8.6,6.0,2.2,.9)
    # climate
    E.append(pl(S,R(20.4,.22,.1,(0,1.4)),-.1,.12,0,1))
    for b in (.1,-1.55):
        btn(-7.6,b,4.0,1.2,.35);mark(-7.6,b,1.6,.14)
        for a in (6.4,8.9):btn(a,b,2.2,1.2,.35);mark(a,b,.8,.14)
    btn(0,-.3,3.6,1.5,.7);mark(0,-.3,1.4,.3)
    btn(0,-3.9,5.6,5.0,1.4,2,.3)
    for pts in ([(-1.7,-4.6),(-.6,-4.0),(.5,-4.8),(1.7,-4.3)],[(-.9,-2.4),(.1,-3.0),(1.2,-2.6)],[(-1.9,-5.4),(-.4,-5.0),(.6,-5.7),(1.6,-5.3)]):
        E.append(pl(S,LineString(pts).buffer(.13),.1,.44,0,5))
    E.append(pl(S,disc(.55,(1.4,-2.9),5),.1,.46,.05,5))
    for b in (-2.6,-3.8,-5.0):btn(-2.15,b,.7,.45,.15,6,.4)
    for s in (-1,1):
        for i in range(5):
            t=np.radians(150-i*30);mark(s*5.6+1.95*np.cos(t),-3.9+1.95*np.sin(t),.28,.28,5 if 0<i<4 else 6,.08)
    # rocker row and lighter socket
    E.append(pl(S,R(19.6,.2,.1,(0,-6.9)),-.1,.12,0,1))
    for i in range(7):
        a=-8.6+i*1.95;btn(a,-9.2,1.75,3.1,.4,2,.4)
        if i<4:mark(a,-8.5,.7,.5)                                    # four with a symbol, three blanks
    for b in (.35,0,-.35):E.append(pl(S,R(2.1,.18,.08,(5.4,b)),-.1,.14,0,1))      # cabin temperature sensor slits
    E.append(turned(S,7.4,-9.2,[(1.55,-.2),(1.55,.4),(1.3,.55),(1.05,.4),(1.0,.05),(0,.05)],28,3))
    E.append(turned(S,7.4,-9.2,[(.95,-.1),(.95,.2),(.7,.3),(0,.3)],24,1))
    out.append(obj('centre_stack_buttons',E,['dash_bezel','dash_black','dash_button','dash_silver','dash_lcd','dash_mark','dash_red']))
    out.append(obj_st)
    def knob(i,a,b,r,c):
        P=[turned(S,a,b,[(r*1.12,-.2),(r*1.12,.25),(r,.35),(r*.93,c-.2),(r*.8,c),(0,c)],28,0)]
        P.append(pl(S,box(a-.09,b+r*.2,a+.09,b+r*.75),c-.1,c+.07,0,1))
        for t in np.linspace(0,2*np.pi,19)[:-1]:
            P.append((*sweep([S.p(a+np.cos(t)*r*.99,b+np.sin(t)*r*.99,.45),S.p(a+np.cos(t)*r*.9,b+np.sin(t)*r*.9,c-.25)],.075,6),0))
        out.append(obj(f'centre_stack_knob_{i}',P,['dash_button','dash_mark']))
    knob(1,-5.3,4.55,1.05,1.5)                                                # volume
    knob(2,8.2,3.9,1.05,1.5)                                                   # tuning
    knob(3,5.5,6.55,.55,.9);knob(4,-3.0,6.45,.55,.9)                           # bass, treble
    knob(5,-7.6,-4.6,1.15,1.6)                                                 # fan
    knob(6,-4.9,-3.9,1.0,1.6)                                                  # temperature, driver
    knob(7,5.6,-3.9,1.1,1.6)                                                   # temperature, passenger

    # ----- wood -----
    ring_=outline.buffer(1.45).difference(outline.buffer(.05)).difference(box(-20,-h-5,20,-h+.6))
    out.append(obj('dashboard_trim_2',[pl(S,ring_,-4,.55,.4,0)],['dash_wood']))

    # ----- hazard switch -----
    Hz=Fr(cf.p(0,3.35,.45),cf.n)
    tr=lambda s:Polygon([(-1.75*s,-.95*s),(1.75*s,-.95*s),(0,1.45*s)]).buffer(.18*s)
    out.append(obj('hazard_switch',[pl(Hz,tr(1.05),-2.6,.55,.2,0),pl(Hz,tr(.82),.3,.95,.15,1),pl(Hz,tr(.55).difference(tr(.34)),.8,1.05,0,2)],['dash_black','dash_red','dash_mark']))

    # ----- light switch panel -----
    Ls=seat(51.2,70.5,12,9,.8)
    lp=Polygon([(-6.3,-4.6),(5.2,-4.6),(6.1,4.5),(-6.3,4.5)]).buffer(-1.2).buffer(1.2)
    cut(pl(Ls,lp.buffer(-.15),-1.6,8,0))
    P=[pl(Ls,lp,-2.2,.45,.3,0),pl(Ls,disc(2.3,(-2.3,1.1),12),.2,.62,.12,1)]
    for i in range(3):P.append(pl(Ls,R(2.9,1.35,.35,(-3.2+i*3.1,-2.9)),.2,.85,.18,2))
    P.append(pl(Ls,R(1.3,3.6,.5,(3.4,1.3)),.2,.55,.08,1))
    P.append((*rev([(1.35,-.36),(1.55,-.2),(1.55,.2),(1.35,.36)],Ls.p(3.4,1.3,-.55),Ls.u,20),2))
    for j in range(-3,4):P.append(pl(Ls,box(3.05,1.3+j*.4-.08,3.75,1.3+j*.4+.08),.5,1.0+.16*(1-(j/3.5)**2),.03,2))
    for a,b in ((-5.1,1.1),(-4.3,3.0),(-2.3,3.85),(-.3,3.0)):P.append(pl(Ls,disc(.2,(a,b),3),.3,.53,0,3))
    out.append(obj('light_switch_panel',P,['dash_bezel','dash_black','dash_button','dash_mark']))
    P=[turned(Ls,-2.3,1.1,[(1.75,.5),(1.7,1.1),(1.45,1.3),(1.35,1.9),(1.2,2.05),(0,2.05)],32,0),pl(Ls,R(.7,2.9,.3,(-2.3,1.1)),1.8,2.6,.18,0),pl(Ls,box(-2.4,1.9,-2.2,2.4),2.4,2.66,0,1)]
    out.append(obj('light_switch_panel_knob',P,['dash_button','dash_mark']))

    # ----- glovebox -----
    def bez(p):return np.array(kit.curve(p,8,0.01))
    up=bez([(-14.6,78.0),(-24,79.9),(-36,80.3),(-46,79.6),(-52.5,78.2),(-54.6,76.4)])
    lo=bez([(-54.6,76.4),(-54.2,71),(-51,62),(-44,58.8),(-28,58),(-17,58.8),(-14.6,61),(-14.6,78.0)])
    lid=Polygon(np.r_[up,lo[1:-1]]).buffer(0).buffer(-.7).buffer(.7)
    cut(slab(lid,front,-1.7,9,0,1.5))
    out.append(obj('glovebox_lid',[slab(lid.buffer(-.22),front,-1.7,.35,.3,2.0,0),
        slab(R(6.2,2.6,.5,(-23,74.6)),front,.1,.75,.2,1.5,1),(*turned(seat(-24.6,74.6,1,1),0,0,[(.95,.3),(.95,1.15),(.7,1.3),(.25,1.3),(.2,1.0),(0,1.0)],24)[:2],2)],
        ['dash_low','dash_bezel','dash_button'],ang=35))
    upl=LineString(bez([(-15.2,76.6),(-24,78.3),(-36,78.7),(-46,78.1),(-52.3,76.6)]))
    strip=upl.buffer(1.45,quad_segs=8).intersection(lid.buffer(-.35))
    out.append(obj('dashboard_trim_1',[slab(strip,front,0,.95,.4,1.2,0)],['dash_wood']))

    for c in cuts:carve(body,c)

    # ----- details on the shell (after the cuts) -----
    D=[]
    # centre surround panel, with the openings for the vents and the hazard switch
    hole=cen.buffer(.02)
    for fr_,ww,hh in ((Fr(cf.p(-6.45,-.9),cf.n),11.3,6.7),(Fr(cf.p(6.45,-.9),cf.n),11.3,6.7)):
        a=float((fr_.o-cf.o)@cf.u);hole=hole.difference(R(ww,hh,1.0,(a,-.9)))
    hole=hole.difference(tr(1.0).buffer(.05) and Polygon([(a,b+3.35) for a,b in tr(1.0).exterior.coords]))
    D.append(pl(cf,hole,-1.0,.25,.2,3))
    D.append(pl(cf,cen.buffer(-.3),-4.4,-3.5,0,2))
    # speaker grille: dark plate with fine ribs, sensor dome
    gr=Polygon([(17.5,70.5),(-17.5,70.5),(-19,74),(-13.5,88),(-11,89.5),(11,89.5),(13.5,88),(19,74)]).buffer(-1).buffer(1)
    D.append(slab(gr,top,-.3,.22,.1,2.0,3))
    for y in np.arange(72,88.6,1.1):
        g=gr.buffer(-.8).intersection(box(-30,y,30,y+.38))
        if g.geom_type=='Polygon' and g.area>1:D.append(slab(g,top,0,.34,0,2.5,1))
    D.append((*rev([(3.2,0),(3.0,.7),(1.9,1.25),(0,1.4)],(0,77,zt(0,77)),Z,28),3))
    # demister slots along the windscreen
    for s in (-1,1):
        ln=LineString([(s*x,yfront(x)+4.2) for x in np.linspace(19,50,14)])
        D.append(slab(ln.buffer(1.0,quad_segs=4),top,-.4,.12,.08,2.0,3))
        D.append(slab(ln.buffer(.42,quad_segs=3),top,-.1,.18,0,2.0,2))
    D.append((*rev([(1.0,0),(.9,.6),(0,.8)],(0,64.8,zt(0,64.8)-.1),Z,18),2))
    # fuse box cover seam on the driver's end face
    def side(a,b,c):
        h=bvh.ray_cast(Vector((200,a,b)),Vector((-1,0,0)))[0];return ((h.x if h else 60.)+c,a,b)
    cov=R(8.5,19,4,(92.5,75))
    D.append(slab(cov.difference(cov.buffer(-.3)),side,-.2,.05,0,1.2,2))
    # passenger airbag seam
    bag=R(34,15,3,(-35,86.5))
    D.append(slab(bag.difference(bag.buffer(-.18)),top,-.1,.045,0,1.5,1))
    # panel seams of the lower dash (driver knee panel, outer corner)
    for pts in ([(14.5,77.5),(24,76.8),(44,76.8),(45,66),(46,57.5)],[(14.5,77.5),(15,66),(17,58)],[(-12.8,79),(-13.2,66),(-13.5,57)]):
        D.append(slab(LineString(pts).buffer(.16,quad_segs=2),front,-.3,.06,0,1.2,2))
    n0=len(body.data.polygons)
    add=put('dash_tmp',D,'dash_pad',ang=35)
    Vb=[np.array(v.co)*10 for v in body.data.vertices];Fb=[tuple(p.vertices) for p in body.data.polygons]
    mi=[]
    for p in body.data.polygons:
        c=np.array(p.center)*10;mi.append(1 if c[2]<76 and abs(c[0])<59.9 else 0)
    k=len(Vb);Vd=[np.array(v.co)*10 for v in add.data.vertices];Fd=[tuple(k+i for i in p.vertices) for p in add.data.polygons]
    for p in D:mi+=[p[2]]*len(p[1])
    mats=list(body.data.materials);bpy.data.objects.remove(add);bpy.data.objects.remove(body)
    body=put(NAME,[(Vb+Vd,Fb+Fd)],'dash_pad',ang=38)
    for m in ('dash_low','dash_black','dash_bezel'):body.data.materials.append(kit.mat(m))
    assert len(mi)==len(body.data.polygons)
    body.data.polygons.foreach_set('material_index',mi)
    out.insert(0,body)
    return out
