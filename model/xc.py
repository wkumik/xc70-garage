"""XC70 made from the V70 base mesh ("volvo v70", Dennis Andersson, Sketchfab, CC-BY 4.0). cm; 1 Blender unit = 10 cm."""
import os
import bpy,numpy as np,shapely
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from shapely.geometry import Polygon,Point,box
from scipy.ndimage import gaussian_filter,median_filter,distance_transform_edt
from scipy.interpolate import RegularGridInterpolator
import shape as S,kit
SRC=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'base-models','dennis_andersson','source','Sketchfab_2017_01_15_08_16_17.blend')
BASE='V70 base (Dennis Andersson, CC-BY)'
COL={'green':'paint','plastik':'plastic','glass':'windscreen','schwarz':'black','reifen':'black','chrome':'chrome','white':'clear','red':'red','orange':'amber','black':'black','grey':'rim','sitze':'plastic','__-_Default':'clear'}
OWN={'xfront':'plastic','xbmpr':'plastic','xmirr':'black','xfdmld':'paint','xbdrmld':'paint','xmgls':'chrome'}
DROP=('xsmlt','xsmltbse')           # V70 side repeaters sit lower than on the XC70
def wheel(n):return n[0]=='w' and n[1] in 'bf'
def base():
    c=bpy.data.collections.get(BASE)
    if c:
        for o in list(c.objects):bpy.data.objects.remove(o)
    else:c=bpy.data.collections.new(BASE);bpy.data.scenes['XC70'].collection.children.link(c)
    with bpy.data.libraries.load(SRC,link=False) as(a,b):b.objects=a.objects
    O={o.name.split('.')[0]:o for o in b.objects if o and o.type=='MESH'}
    W={}
    for n,o in O.items():
        m=o.matrix_basis;v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);W[n]=v.reshape(-1,3)@np.array(m.to_3x3()).T+np.array(m.translation)
    mid=lambda p:(p.min(0)+p.max(0))/2
    f,r=mid(W['wfltire']),mid(W['wbtire']);A=np.concatenate(list(W.values()));s=276.3/(r[0]-f[0]);y0=mid(A)[1];z0=W['wfltire'][:,2].min();g=np.sign(s);s=abs(s)
    for n,o in O.items():
        p=W[n];q=np.stack([-g*(p[:,1]-y0)*s,g*(p[:,0]-f[0])*s,(p[:,2]-z0)*s],1)
        if not wheel(n):q[:,2]+=2+np.clip(q[:,1],-90,370)/276.3
        o.parent=None;o.matrix_basis=Matrix();o.data.vertices.foreach_set('co',(q/10).astype(np.float32).ravel());o.data.update()
        k=OWN.get(n) or COL.get(o.data.materials[0].name.split('.')[0] if o.data.materials else '','plastic')
        o.data.materials.clear();o.data.materials.append(kit.mat(k));o.name='b_'+n
        if n in DROP or wheel(n):bpy.data.objects.remove(o)
        else:c.objects.link(o)
def skin():
    """Read the base car's side surface, so that new parts lie on it exactly."""
    V=[];F=[]
    for n in('xbody','xfdr','green_xbdr','xfront','xbmpr'):
        o=bpy.data.objects['b_'+n];k=len(V);V+=[v.co*10 for v in o.data.vertices];F+=[[i+k for i in p.vertices] for p in o.data.polygons]
    T=BVHTree.FromPolygons(V,F);Y=np.arange(-80,372,1.);Z=np.arange(24,146,1.);X=np.full((len(Y),len(Z)),np.nan)
    for i,y in enumerate(Y):
        for j,z in enumerate(Z):
            h=T.ray_cast(Vector((120,y+.013,z+.017)),Vector((-1,0,0)))[0]
            if h and h.x>30:X[i,j]=h.x
    bad=np.isnan(X)|(X<median_filter(np.nan_to_num(X,nan=0),9)-1.5)
    ix=distance_transform_edt(bad,return_distances=False,return_indices=True);X=X[tuple(ix)];X=gaussian_filter(X,1.6,mode='nearest')
    S._R=RegularGridInterpolator((Y,Z),X,bounds_error=False,fill_value=None)
def show():
    for n in('XC70 car','XC70 body'):
        for o in getattr(bpy.data.collections.get(n),'objects',()):o.hide_set(True)
def side(o=0.):
    def m(y,z):
        x=S.side(y,z)+o;return np.stack([x,np.asarray(y,float),np.asarray(z,float)],-1)
    return m
from parts import ARCH_F,ARCH_R
def cladding():
    up=lambda C:Polygon(C+[(C[-1][0],20),(C[0][0],20)]).buffer(0)
    f=up(ARCH_F).difference(Point(0,33).buffer(38.6,64)).difference(box(-60,0,0,56.5)).difference(box(0,0,80,27))
    r=up(ARCH_R).difference(Point(276.5,33.5).buffer(38.8,64)).difference(box(200,0,277,27)).difference(box(277,0,400,42))
    big=lambda g:g if g.geom_type=='Polygon' else max(g.geoms,key=lambda a:a.area)
    kit.panel('arch_front',side(),big(f),'plastic',step=1.8,r=.5,rim=3.5,bev=.8,off=1.7)
    kit.panel('arch_rear',side(),big(r),'plastic',step=1.8,r=.5,rim=3.5,bev=.8,off=1.7)
    kit.panel('door_front_cladding',side(),Polygon([(54.4,36),(57.5,41.8),(60,42.2),(158.6,45),(159,29.5),(56,29.5)]),'plastic',step=2.5,r=1.,rim=2,bev=.7,off=1.4)
    kit.panel('door_rear_cladding',side(),Polygon([(161.4,29.5),(161,41),(163.5,45),(232.6,47.2),(235.5,41),(236.8,30.5),(236,29.5)]),'plastic',step=2.5,r=1.,rim=2,bev=.7,off=1.4)
def repeater():
    kit.panel('side_repeater',side(),box(38.6,75,47.6,78),'clear',step=1,r=1.2,rim=.8,bev=.25,off=.5)
    kit.panel('side_repeater_base',side(),box(38,74.5,48.2,78.5),'black',step=1,r=1.5,rim=.5,bev=.15,off=.15)
# --- wheels: 5 Y-shaped spokes, traced from the owner's photo
def _d(r,n=96,c=(0,0)):return Polygon([(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.arange(n)/n*2*np.pi])
def _face():
    A=[_d(8.4)]
    for k in range(5):
        a=np.pi/2+k*2*np.pi/5;e=lambda t:np.array([np.cos(t),np.sin(t)])
        for s in(1,-1):
            p,q=e(a+s*.10)*6.5,e(a+s*.255)*20;d=(q-p)/np.linalg.norm(q-p);n=np.array([-d[1],d[0]])
            A.append(Polygon([p+n*2.5,(p+q)/2+n*1.4,q+n*1.35,q-n*1.35,(p+q)/2-n*1.4,p-n*2.5]))
    u=shapely.union_all(A+[_d(20.2).difference(_d(18.9))]).intersection(_d(20.2))
    return u.buffer(.75).buffer(-1.45).buffer(.7)
def wheels():
    U=_face();out=Polygon(U.exterior);holes=[Polygon(h) for h in U.interiors]
    for nm,y0,x0 in(('front',0,80.5),('rear',276.3,77.4)):
        z0=33.;c=(x0,y0,z0)
        def mp(d=0.,z0=z0,y0=y0,x0=x0):
            def m(u,v):
                r=np.hypot(u,v);t=np.clip((r-4)/15,0,1);return np.stack([x0+5.6+2.6*t*t*(3-2*t)+d,y0+np.asarray(u,float),z0+np.asarray(v,float)],-1)
            return m
        kit.panel(f'wheel_{nm}_spokes',mp(),out,'rim',holes=holes,step=1.1,seg=.5,r=0,rim=4.2,bev=.45)
        V,F=kit.lathe([(20.5,-9.6),(18.6,-8.5),(18.3,-2),(18.7,6),(19.6,8.2),(20.1,9.1),(20.7,9.5),(21.2,9.4),(21.4,8.9)],c,n=120);kit.both(f'wheel_{nm}_rim',V,F,'rim')
        p=[(20.6,8.9),(21.5,9.6),(23,10.3),(25.5,10.75),(28,10.7),(30.3,10.1),(31.8,9.2),(32.6,8.2),(32.9,7.)]
        g=[(32.9,5.4),(32.1,5.2),(32.1,4.5),(33,4.3),(33.,2.),(32.2,1.8),(32.2,1.1),(33,.9)];h=p+g;h=h+[(r,-x) for r,x in h[::-1]]
        tyre(nm,c)
        V,F=kit.lathe([(0,2),(14.9,2),(15.2,1.7),(15.2,-.6),(14.9,-.9),(0,-.9)],c,n=96);kit.both(f'brake_disc_{nm}',V,F,'steel')
        kit.panel(f'wheel_{nm}_cap',mp(.7),_d(3.3,48),'rim',step=1,seg=.4,r=0,rim=1,bev=.3)
        kit.panel(f'wheel_{nm}_cap_badge',mp(.85),_d(2.4,48),'black',step=1,seg=.4,r=0,rim=.2,bev=.08)
        for k in range(5):
            a=np.pi/2+k*2*np.pi/5;q=(5.4*np.cos(a),5.4*np.sin(a))
            kit.panel(f'wheel_{nm}_recess_{k+1}',mp(.06),_d(1.45,32,q),'black',step=.8,seg=.3,r=0,rim=0,bev=.02)
            kit.panel(f'wheel_{nm}_bolt_{k+1}',mp(.7),_d(1.,6,q),'steel',step=.8,seg=.3,r=0,rim=1.2,bev=.12)
# --- front
def ray(names,sgn,L=None):
    """depth y(x,z) of the named base parts, seen square from the front (-1) or the rear (+1)"""
    V=[];F=[]
    for n in names:
        o=bpy.data.objects['b_'+n];k=len(V);V+=[v.co*10 for v in o.data.vertices];F+=[[i+k for i in p.vertices] for p in o.data.polygons]
    T=BVHTree.FromPolygons(V,F);X=np.arange(0,92,1.);Z=np.arange(26,150,1.);G=np.full((len(X),len(Z)),np.nan)
    for i,x in enumerate(X):
        for j,z in enumerate(Z):
            h=T.ray_cast(Vector((x+.013,sgn*600,z+.017)),Vector((0,-sgn,0)))[0]
            if h:G[i,j]=h.y
    ix=distance_transform_edt(np.isnan(G),return_distances=False,return_indices=True);G=gaussian_filter(G[tuple(ix)],1.,mode='nearest')
    R=RegularGridInterpolator((X,Z),G,bounds_error=False,fill_value=None)
    def m(o=0.):
        def g(x,z):
            x=np.asarray(x,float);z=np.asarray(z,float);return np.stack([x,R(np.stack([np.abs(x),np.broadcast_to(z,x.shape)],-1))+o,np.broadcast_to(z,x.shape)],-1)
        return g
    return m
def shadow(n):
    o=bpy.data.objects['b_'+n];P=np.array([v.co*10 for v in o.data.vertices]);T=[Polygon(P[list(p.vertices)][:,[0,2]]) for p in o.data.polygons]
    U=shapely.union_all([t.buffer(.02) for t in T if t.area>1e-4]).buffer(.1).buffer(-.12);G=list(U.geoms) if U.geom_type!='Polygon' else [U];return G
FO=(0,60,60)
from shapely.geometry import LineString
def flat(n):
    """smooth surface y(x,z) through the front edge of a base part, without its bumps"""
    o=bpy.data.objects['b_'+n];P=np.array([v.co*10 for v in o.data.vertices]);f=lambda x,z:np.stack([np.ones_like(x),x*x,z,z*z],-1)
    k=np.ones(len(P),bool)
    for _ in range(6):
        c=np.linalg.lstsq(f(P[k,0],P[k,2]),P[k,1],rcond=None)[0];r=P[:,1]-f(P[:,0],P[:,2])@c;k=r<np.percentile(r[k],70)
    def m(o=0.):
        def g(x,z):
            x=np.asarray(x,float);z=np.broadcast_to(np.asarray(z,float),x.shape);return np.stack([x,f(x,z)@c+o,z],-1)
        return g
    return m
def grille():
    m=flat('xgrltrm');fr=max(shadow('xgrltrm'),key=lambda g:g.area);i=Polygon(max(fr.interiors,key=lambda r:Polygon(r).area)).buffer(.3)
    for n in('xgrlbrs','xgrln','xgrlsym'):bpy.data.objects['b_'+n].hide_set(True)
    import bmesh;o=bpy.data.objects['b_xopen'];b=bmesh.new();b.from_mesh(o.data)  # old V70 mesh behind the grille
    bmesh.ops.delete(b,geom=[v for v in b.verts if abs(v.co.x)<3.2 and 5.7<v.co.z<7.4 and v.co.y<-6],context='VERTS');b.to_mesh(o.data);b.free()
    x0,z0,x1,z1=i.bounds;print('grille',i.bounds)
    kit.panel('grille_back',m(3),i.buffer(.6),'black',mirror=False,out=FO,r=0,rim=0)
    b=[box(-40,z-.4,40,z+.4) for z in np.linspace(z0,z1,5)[1:-1]]+[box(s-.35,40,s+.35,90) for x in(3.1,9.3,15.5,21.7,27.9) for s in(x,-x)]
    kit.panel('grille_bars',m(.6),shapely.union_all(b).intersection(i),'chrome',mirror=False,out=FO,r=0,bev=.12,rim=2.4,step=2,seg=.8)
    c=(0,(z0+z1)/2);kit.panel('grille_diagonal',m(-.3),LineString([(-17.5,z0-1),(17.5,z1+1)]).buffer(1.05,cap_style=2).intersection(i),'chrome',mirror=False,out=FO,r=0,bev=.25,step=2,rim=1.5)
    kit.panel('emblem_ring',m(-.9),box(-3.3,c[1]-3.3,3.3,c[1]+3.3).buffer(.35),'chrome',holes=[_d(2.7,48,c)],mirror=False,out=FO,r=0,step=1,rim=1);kit.panel('emblem',m(-.6),_d(2.8,48,c),'blue',mirror=False,out=FO,r=0,step=1)
def bowl(mp,P,depth,L,at,flute=0.,per=1.4):
    """reflector: its edge lies on mp, its middle is a dish of the given depth (cm) facing forward"""
    y0=mp(np.array([at[0]]),np.array([at[1]]))[0,1]+depth;B=P.exterior
    def f(u,v):
        p=np.array(mp(u,v));s=np.clip(shapely.distance(shapely.points(p[:,0],p[:,2]),B)/L,0,1);w=1-(1-s)**2
        p[:,1]=p[:,1]*(1-w)+y0*w+flute*np.minimum(s*4,1)*np.abs(np.sin(np.pi*p[:,0]/per));return p
    return f
def ribs(name,mp,P,m,per=.6,amp=.13,sub=6,rows=10):
    """fluted lens: fine upright ribs across the outline P"""
    a,b=P.bounds[0]+.02,P.bounds[2]-.02;U=np.linspace(a,b,int((b-a)/per)*sub+1);R=[]
    for u in U:
        g=P.intersection(LineString([(u,0),(u,200)])).bounds;v=np.linspace(g[1],g[3],rows);q=mp(np.full(rows,u),v);q[:,1]-=amp*abs(np.sin(np.pi*(u-a)/per));R.append(q)
    mi=[int(i%sub==0) for i in range(len(R)-1) for _ in range(rows-1)];return kit.grid(name,np.array(R),[m,'ribdark'],mirror=True,flip=True,mi=mi)
def tube(name,c,r,y0,y1,m,cap=.25):
    """short round part facing forward: open edge at y1, front face at y0"""
    V,F=kit.lathe([(0.01,y0),(r-cap,y0),(r,y0+cap),(r,y1)],(0,0,0),n=32);V=[(c[0]+a[1],a[0],c[1]+a[2]) for a in V];return kit.both(name,V,F,m)
def headlamps():
    """positions read off the front scan view, shapes off DSC03635 / 3638"""
    for o in [o for o in kit.coll().objects if o.name.startswith(('headlamp','turn_signal_'))]:
        if o.name.startswith(('headlamp','turn_signal_front','turn_signal_bulb')) and 'cover' not in o.name:bpy.data.objects.remove(o)
    m=ray(['xlight'],-1);h=max([g for g in shadow('xlight') if g.centroid.x>0],key=lambda g:g.area).buffer(-.3);h=Polygon(h.exterior)
    for n in('b_xlight','headlamp_cover','headlamp_cover_r'):
        o=bpy.data.objects.get(n)
        if o:o.data.materials.clear();o.data.materials.append(kit.mat('cover'))
    inn=h.buffer(-.8);hi=_d(3.4,64,(50,67.2));sq=box(53.9,63.1,65.3,71.1);sq=sq.buffer(-1.3).buffer(1.3);lo=sq.union(_d(4.75,64,(60,67))).buffer(.5).buffer(-1.).buffer(.5).intersection(inn)
    tl=box(66.9,40,99,99).intersection(inn).buffer(-2.6).buffer(2.6);tb=_d(5.1,64,(73.2,66.6)).intersection(tl.buffer(-.4))
    H=m(2.6)
    kit.panel('headlamp',H,h.buffer(.35),'housing',holes=[hi,lo,tb],out=FO,r=0,rim=1.2,bev=.15,step=1.6,seg=.5)
    W=h.buffer(.25);W=Polygon(W.exterior);q=np.array([W.exterior.interpolate(t).coords[0] for t in np.arange(0,W.length,.7)])
    kit.grid('headlamp_frame',np.array([m(d)(q[:,0],q[:,1]) for d in(-.02,1.6,3.4)]),'black',mirror=True,closeu=True,flip=W.exterior.is_ccw)
    kit.panel('headlamp_high_reflector',bowl(m(3.),hi,3.4,3.4,(50,67.2)),hi.buffer(.15),'chrome',out=FO,r=0,rim=0,step=.45)
    kit.panel('headlamp_low_reflector',bowl(m(3.),lo,4.2,4.2,(60,67),.22),lo.buffer(.15),'chrome',out=FO,r=0,rim=0,step=.32)
    yh=m(0)(np.array([50.]),np.array([67.2]))[0,1];yl=m(0)(np.array([60.]),np.array([67.]))[0,1];yt=m(0)(np.array([73.2]),np.array([66.6]))[0,1]
    tube('headlamp_high_bulb',(50,67.2),.95,yh+3.6,yh+6.6,'steel');tube('headlamp_low_bulb',(60,67),1.1,yl+3.2,yl+7.4,'steel')
    kit.panel('headlamp_low_ring',lambda u,v:np.stack([u,np.full(np.shape(u),yl+6.),v],-1),_d(2.1,48,(60,67)),'black',holes=[_d(1.5,48,(60,67))],out=FO,r=0,rim=.5,bev=.08,step=.6)
    kit.panel('turn_signal_reflector',bowl(m(3.),tb,3.4,4.,(73.2,66.6),.12,1.1),tb.buffer(.15),'chrome',out=FO,r=0,rim=0,step=.45)
    tube('turn_signal_bulb',(73.2,66.6),2.1,yt+3.2,yt+6.6,'amber',.7)
    hl=hi.intersection(box(0,0,50.2,99)).buffer(-.05);ribs('headlamp_high_lens',m(2.5),hl,'ribbed')
    ribs('headlamp_low_lens',m(2.5),lo.intersection(box(0,0,57,99)).buffer(-.05),'ribbed')
    ribs('turn_signal_front',m(1.5),tl.buffer(-.1),'ribbed',per=.55,amp=.13)
def plates():
    for n,s,z,x,L in(('plate_front',-1,45.2,0,['xfront','xbmptrm','xopen']),('plate_rear',1,84.3,0,['xhatch'])):
        y=min if s<0 else max;g=ray(L,s)(0);X,Z=np.meshgrid(np.linspace(0,26,14),np.linspace(z-5.7,z+5.7,9));Y=y(g(X.ravel(),Z.ravel())[:,1])+s*.9
        kit.panel(n,lambda u,v,Y=Y:np.stack([np.asarray(u,float),np.full(np.shape(u),Y),np.asarray(v,float)],-1),box(-26,z-5.7,26,z+5.7),'white',mirror=False,out=(0,140,z),r=.8,rim=.8,bev=.12,step=4)

def fogs():
    o=bpy.data.objects['b_xfglt'];o.data.materials.clear();o.data.materials.append(kit.mat('plastic'))
    L=['xfront','xbmptrm','xopen'];have=[n for n in L if 'b_'+n in bpy.data.objects];m=ray(have,-1);c=(56,36.5)
    y=float(m(0)(np.array([56.]),np.array([36.5]))[0,1])
    def cup(d,b=0.):
        def g(u,v):
            u=np.asarray(u,float);v=np.asarray(v,float);q=np.hypot(u-c[0],v-c[1])/5.2;return np.stack([u,y+d+(u-c[0])*.35+b*(1-np.clip(q,0,1)**2),v],-1)
        return g
    kit.panel('fog_lamp_bezel',cup(-.9),_d(6.4,64,c),'black',holes=[_d(5.1,64,c)],out=FO,r=0,rim=2.5,bev=.3,step=1.5)
    kit.panel('fog_lamp_reflector',cup(-.2,2.2),_d(5.2,64,c),'chrome',out=FO,r=0,rim=0,step=1)
    kit.panel('fog_lamp',cup(-.7,-.5),_d(5.15,64,c),'clear',out=FO,r=0,rim=.3,step=1)

def tuck():
    """push base trim that would poke through the door cladding 1 cm inward"""
    dg=bpy.context.evaluated_depsgraph_get();B=bpy.data.collections['V70 base (Dennis Andersson, CC-BY)'].objects
    for cn in('door_front_cladding','door_rear_cladding'):
        T=BVHTree.FromObject(bpy.data.objects[cn],dg)
        for k in B:
            if k.hide_get():continue
            for v in k.data.vertices:
                p=v.co
                if abs(p.x)<6 or p.z>5:continue
                h=T.ray_cast(Vector((20,p.y,p.z)),Vector((-1,0,0)))[0]
                if h and abs(p.x)>h.x-.06:v.co.x=(1 if p.x>0 else -1)*(h.x-.1)
            k.data.update()

# --- Yokohama Geolandar A/T G015: tread and lettering read from the owner's photos. s = way across the tread from its middle, u = way round.
_P=np.array([(33.,0),(33.,3),(32.95,5.5),(32.75,7.5),(32.3,9.),(31.6,9.85),(30.6,10.35),(29.3,10.62),(27.5,10.78),(25.5,10.78),(23.6,10.4),(22.2,9.85),(21.4,9.4),(20.7,8.9)])
from scipy.interpolate import CubicSpline
_S=np.r_[0,np.cumsum(np.hypot(*np.diff(_P,axis=0).T))];_C=CubicSpline(_S,_P);DEEP=.8;NP=66
def _prof(s,d=0.):
    """(radius, x) at way s, d below the surface"""
    s=np.asarray(s,float);a=np.abs(s);p=_C(a);t=_C(a,1);t/=np.linalg.norm(t,axis=-1,keepdims=True);n=np.stack([t[...,1],-t[...,0]],-1);q=p-n*np.asarray(d)[...,None];q[...,1]*=np.where(s<0,-1,1);return q
def _blocks():
    p=2*np.pi*33/NP;L=[]
    def row(path,w,odd,cuts=(),off=0):
        P=np.array(path,float);P[:,1]+=off+odd*p;Q=P+[0,p];g=Polygon(np.r_[P,Q[::-1]]);h=shapely.union_all([LineString(P).buffer(w/2,cap_style=2,join_style=2),LineString(Q).buffer(w/2,cap_style=2,join_style=2)]);g=g.difference(h)
        for c in cuts:g=g.difference(affinity.translate(c,0,off+odd*p))
        L.extend(k for k in getattr(g,'geoms',[g]) if k.area>.05)
    sl=lambda a,b,w=.1:LineString([a,b]).buffer(w/2,cap_style=2)
    for odd in(0,1):
        row([(-1.6,.5),(-.3,.2),(.3,-.2),(1.6,-.5)],.2,odd,[sl((-1.7,2.),(-.5,1.75)),sl((.5,1.4),(1.7,1.15))])
        for sg in(1,-1):
            n=len(L)
            row([(2.35,0),(3.5,.25),(3.9,.75),(5.35,1.05)],.34,odd,[sl((2.2,1.6),(3.4,1.85)),sl((4.2,2.4),(5.5,2.65))])
            row([(6.05,.2),(7.35,.55),(7.55,.85),(9.45,1.3)],.55,odd,[sl((5.9,1.75),(6.9,2.0)),sl((7.5,2.3),(8.6,2.55)),sl((8.8,2.75),(9.6,2.92))])
            sq=box(10.05,2.5,11.05,3.5);fr=sq.difference(sq.buffer(-.1,join_style=2))
            row([(9.57,1.32),(10.6,1.45),(10.8,1.25),(12.3,1.45)],.5,odd,[fr] if not odd else [box(11.5,2.,12.5,2.7),sl((9.4,2.9),(10.7,3.05))])
            if sg<0:
                L[n:]=[affinity.scale(g,-1,-1,origin=(0,p)) for g in L[n:]]
    return L,p
from shapely import affinity
def _tread():
    """one double pitch as V,F, then turned round 33 times"""
    from collections import Counter
    L,p=_blocks();V=[];F=[];lines=[0,3,5.5,7.4,8.4,9.2,9.8,10.4,11,11.7,12.6]
    X=[-a for a in lines[:0:-1]]+lines
    for g in L:
        ix={};T=[]
        for a,b in zip(X,X[1:]):
            q=g.intersection(box(a,-20,b,20))
            for k in getattr(q,'geoms',[q]):
                if k.geom_type=='Polygon' and k.area>1e-5:
                    for t in shapely.constrained_delaunay_triangles(k).geoms:
                        c=[tuple(np.round(w,4)) for w in t.exterior.coords[:3]]
                        if len(set(c))<3:continue
                        if not t.exterior.is_ccw:c=c[::-1]
                        T.append([ix.setdefault(w,len(ix)) for w in c])
        k=len(V);A=np.array(list(ix));n=len(A)
        for d in(0,DEEP+.12):V+=[(r,x,u/33) for (r,x),u in zip(_prof(A[:,0],d*np.clip((12.6-np.abs(A[:,0]))/1.2,.25,1)),A[:,1])]
        E=Counter((t[i],t[(i+1)%3]) for t in T for i in range(3))
        F+=[[k+i for i in t] for t in T]+[(k+b,k+a,k+a+n,k+b+n) for a,b in E if (b,a) not in E]
    V=np.array(V);m=len(V);VV=[];FF=[]
    for j in range(NP//2):
        a=V[:,2]+j*2*p/33;VV.append(np.stack([V[:,1],V[:,0]*np.cos(a),V[:,0]*np.sin(a)],-1));FF+=[tuple(i+j*m for i in f) for f in F]
    return np.concatenate(VV),FF
def tyre(nm,c):
    if 'T' not in _K:_K['T']=_tread()
    V,F=_K['T'];s=np.r_[np.linspace(0,12.4,16),np.linspace(12.9,_S[-1],12)]
    q=_prof(s,DEEP*np.clip((12.6-s)/1.2,0,1));h=[tuple(a) for a in q[::-1]];h=h+[(r,-x) for r,x in h[::-1][1:]]
    A=kit.lathe(h,c,n=132);kit.both(f'wheel_{nm}_tyre',*kit.join([(A[0],[f[::-1] for f in A[1]] if _K.get('flip') else A[1]),(V+np.array(c),F)]),'tyre')
    for k in('','_r'):bpy.data.objects[f'wheel_{nm}_tyre'+k].data.set_sharp_from_angle(angle=.6)
    letters(nm,c)
    for k in('','_r'):bpy.data.objects[f'wheel_{nm}_tyre_lettering'+k].data.set_sharp_from_angle(angle=.6)
_K={}
def letters(nm,c):
    """raised lettering, not mirrored on the other side"""
    C=bpy.data.collections['XC70 car']
    for side,sf in((1,''),(-1,'_r')):
        VV=[];FF=[]
        for t,deg,hh,span in(('GEOLANDAR',58,1.9,44),('A/T',98,1.9,13),('G015',168,1.9,20),('YOKOHAMA',241,1.9,42)):
            u=bpy.data.curves.new('t','FONT');u.body=t;u.align_x='CENTER';u.extrude=0;u.resolution_u=2;o=bpy.data.objects.new('t',u);C.objects.link(o);bpy.context.view_layer.update()
            me=o.to_mesh();P=np.array([v.co for v in me.vertices]);Fs=[tuple(f.vertices) for f in me.polygons];o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
            y0,y1=P[:,1].min(),P[:,1].max();x0,x1=P[:,0].min(),P[:,0].max();r=25.0+(P[:,1]-y0)/(y1-y0)*hh;a=np.radians(deg+((P[:,0]-x0)/(x1-x0)-.5)*span)
            f=np.interp(r,_P[::-1,0],_P[::-1,1]);n=len(P)
            for d in(.14,-.05):VV+=[(c[0]*side+side*(xx+d),c[1]+side*rr*np.sin(aa),c[2]+rr*np.cos(aa)) for xx,rr,aa in zip(f,r,a)]
            k=len(VV)-2*n;E={(g[i],g[(i+1)%len(g)]) for g in Fs for i in range(len(g))}
            FF+=[tuple(k+i for i in g) for g in Fs]+[(k+b,k+a_,k+a_+n,k+b+n) for a_,b in E if (b,a_) not in E]
        kit.obj(f'wheel_{nm}_tyre_lettering'+sf,VV,FF,'tyre')
STEPS=('base','skin','cladding','repeater','wheels','grille','headlamps','plates','fogs','tuck')
def build(live=True,base_file=None):
    """the whole car from nothing, step by step in the open window"""
    if 'XC70' not in bpy.data.scenes:bpy.context.scene.name='XC70'
    kit.coll()
    show()
    for n in STEPS:
        globals()[n]()
        if live and not bpy.app.background:bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP',iterations=1)
    if base_file:bpy.ops.wm.save_as_mainfile(filepath=base_file,copy=True)   # the car before the areas; areas.restore() reads it
    import areas
    areas.file([o.name for o in bpy.data.collections['XC70 car'].objects],'base')
    for n in areas.AREAS:
        areas.run(n)
        if live and not bpy.app.background:bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP',iterations=1)
