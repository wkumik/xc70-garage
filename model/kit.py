"""Turns outlines drawn on the body's smooth surface into separate panels with rounded edges. Input cm, Blender 1 unit = 10 cm."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import shapely
from shapely.geometry import Polygon,LineString,Point
MAT={'paint':((.40,.355,.285),.55,.32,1),'plastic':((.035,.035,.042),0,.55,1),'glass':((.012,.016,.018),0,.05,1),'windscreen':((.05,.065,.065),0,.05,.45),
'black':((.008,.008,.009),0,.45,1),'chrome':((.75,.75,.77),1,.15,1),'red':((.45,.008,.012),0,.12,1),'clear':((.42,.43,.45),.3,.1,1),'amber':((.8,.25,.03),0,.2,1),
'tyre':((.018,.018,.019),0,.85,1),'rim':((.36,.36,.38),.8,.33,1),'white':((.8,.8,.8),0,.4,1),'steel':((.3,.3,.31),.9,.4,1),'lens':((.10,.11,.12),0,.06,1),'cover':((.55,.58,.6),0,.03,.10),'housing':((.045,.047,.052),.2,.38,1),'ribbed':((.62,.65,.68),0,.08,.26),'ribdark':((.03,.032,.036),0,.2,.55),'blue':((.01,.02,.2),0,.3,1)}
def mat(n):
    m=bpy.data.materials.get('xc70_'+n)
    if m is None:
        m=bpy.data.materials.new('xc70_'+n);c,me,r,a=MAT[n]
        try:m.use_nodes=True
        except Exception:pass
        b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=me;b.inputs['Roughness'].default_value=r;b.inputs['Alpha'].default_value=a
        if n=='paint':b.inputs['Coat Weight'].default_value=.6;b.inputs['Coat Roughness'].default_value=.05
        if a<1:m.surface_render_method='BLENDED';m.use_backface_culling=True
        m.diffuse_color=(*c,a)
    return m
def coll():
    c=bpy.data.collections.get('XC70 car')
    if c is None:c=bpy.data.collections.new('XC70 car');bpy.data.scenes['XC70'].collection.children.link(c)
    return c
def obj(name,V,F,m,N=None,mi=None):
    o=bpy.data.objects.get(name)
    if o:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new(name);me.from_pydata((np.asarray(V,float)/10).tolist(),[],[list(map(int,f)) for f in F])
    for k in ([m] if isinstance(m,str) else m):me.materials.append(mat(k))
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
    if N is not None:me.normals_split_custom_set_from_vertices(np.asarray(N,float).tolist())
    o=bpy.data.objects.new(name,me);coll().objects.link(o);return o
def both(name,V,F,m,N=None,mi=None,mirror=True):
    r=[obj(name,V,F,m,N,mi)]
    if mirror:
        s=np.array([-1,1,1]);r.append(obj(name+'_r',np.asarray(V)*s,[f[::-1] for f in F],m,None if N is None else np.asarray(N)*s,mi))
    return r
def curve(p,n=8,sm=4.):
    """Smooth line through points (Catmull-Rom)."""
    p=np.array(p,float);q=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.array(o+[p[-1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];L=d[-1];m=max(12,int(L/.5));s=np.linspace(0,L,m+1);q=np.stack([np.interp(s,d,o[:,i]) for i in(0,1)],1)
    w=min(sm,L/14)/(L/m);r=int(4*w)+1;b=np.r_[2*q[0]-q[r:0:-1],q,2*q[-1]-q[-2:-r-2:-1]] if m>r else q   # take the wobble of hand-read points out
    if m>r:g=np.exp(-.5*(np.arange(-r,r+1)/w)**2);g/=g.sum();q=np.stack([np.convolve(b[:,i],g,'valid') for i in(0,1)],1)
    return [tuple(x) for x in q]
def rnd(P,r):return P if r<=0 else P.buffer(-r).buffer(2*r).buffer(-r)
def _ring(r,step):
    L=LineString(r.coords);n=max(8,int(np.ceil(L.length/step)));P=[L.interpolate(i/n,normalized=True).coords[0] for i in range(n)]
    c=np.array(L.coords)[:-1];a=c-np.roll(c,1,0);b=np.roll(c,-1,0)-c;an=np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1)));c=c[an>.3]  # keep real corners
    for q in c:
        d=np.hypot(*(np.array(P)-q).T);i=d.argmin();P[i]=tuple(q)
    return P
def normal(mp,uv,e=.25):
    a=mp(uv[:,0]+e,uv[:,1])-mp(uv[:,0]-e,uv[:,1]);b=mp(uv[:,0],uv[:,1]+e)-mp(uv[:,0],uv[:,1]-e);n=np.cross(a,b);return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def panel(name,mp,outer,m='paint',holes=(),step=3.,r=.6,rim=1.4,bev=.25,off=0.,mirror=True,out=None,seg=None):
    """mp(u,v)->(n,3) cm. out: point inside the car, so that normals face away from it."""
    P=outer if isinstance(outer,shapely.Geometry) else Polygon(outer);P=rnd(P.buffer(0),r)
    for h in holes:P=P.difference(h if isinstance(h,shapely.Geometry) else Polygon(h))
    P=P.buffer(-bev)
    if P.geom_type!='Polygon':P=max(P.geoms,key=lambda g:g.area)
    seg=seg or step*.5;loops=[_ring(P.exterior,seg)]+[_ring(h,seg) for h in P.interiors]
    uv=[];E=[];ids=[]
    for L in loops:
        k=len(uv);uv+=L;ids.append(list(range(k,k+len(L))));E+=[(k+i,k+(i+1)%len(L)) for i in range(len(L))]
    x0,y0,x1,y1=P.bounds;gx,gy=np.meshgrid(np.arange(x0+step/2,x1,step),np.arange(y0+step/2,y1,step));I=P.buffer(-step*.42)
    if not I.is_empty:
        k=shapely.contains_xy(I,gx.ravel(),gy.ravel());uv+=list(zip(gx.ravel()[k],gy.ravel()[k]))
    nb=sum(map(len,loops));vv,_,ff,ov,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,[],0,1e-5)
    A=np.array([tuple(v) for v in vv]);F=np.array([list(f) for f in ff if len(f)==3]);c=A[F].mean(1);F=F[shapely.contains_xy(P,c[:,0],c[:,1])]
    back={}
    for i,o in enumerate(ov):
        for j in o:back[j]=i
    V=np.asarray(mp(A[:,0],A[:,1]),float);N=normal(mp,A);ctr=np.array([0,V[:,1].mean() if out is None else 0,60.]) if out is None else np.array(out,float)
    s=np.sign(((V-ctr)*N).sum(1).sum());N=N*s;V=V+N*off
    t=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(t*N[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,::-1]
    V=list(V);N=list(N);F=[tuple(f) for f in F]
    if rim>0:
        for li,L in enumerate(ids):
            L=[back[i] for i in L];p=np.array([V[i] for i in L]);n=np.array([N[i] for i in L]);tg=np.roll(p,-1,0)-np.roll(p,1,0);o=np.cross(tg,n);o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-9
            a=A[L];ar=.5*np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1]);du=np.cross(np.asarray(mp(a[:,0]+.2,a[:,1]))-np.asarray(mp(a[:,0]-.2,a[:,1])),np.asarray(mp(a[:,0],a[:,1]+.2))-np.asarray(mp(a[:,0],a[:,1]-.2)))
            ori=np.sign((du*n).sum(1).sum())*np.sign(ar);hole=li>0
            o*=ori*(-1 if hole else 1);k=len(V);q=len(L)
            for d,w,nn in((.3*bev,.7*bev,n*.7+o*.7),(bev,bev,o),(rim,bev,o)):
                V+=list(p-n*d+o*w);N+=list(nn/np.linalg.norm(nn,axis=1,keepdims=True))
            R=[L]+[list(range(k+j*q,k+(j+1)*q)) for j in range(3)]
            for a_,b_ in zip(R,R[1:]):
                for i in range(q):
                    j=(i+1)%q;f=(a_[i],a_[j],b_[j],b_[i]);X=[V[x] for x in f];nn=np.cross(X[2]-X[0],X[3]-X[1]);F.append(f if nn@(N[f[0]]+N[f[2]])>=0 else f[::-1])
    return both(name,np.array(V),F,m,np.array(N),mirror=mirror)
def grid(name,G,m,mirror=False,closeu=False,flip=False,N=None,mi=None):
    """Quad sheet through a grid of points (rows, columns, 3)."""
    h,w,_=G.shape;F=[]
    for i in range(h-1):
        for j in range(w if closeu else w-1):
            k=(j+1)%w;f=(i*w+j,i*w+k,(i+1)*w+k,(i+1)*w+j);F.append(f[::-1] if flip else f)
    return both(name,G.reshape(-1,3),F,m,N,mi,mirror)
def lathe(prof,c,axis=(1,0,0),n=64):
    """prof: (radius, distance along x). Returns V,F for a turned part round the x axis."""
    t=np.arange(n)/n*2*np.pi;V=[];F=[];q=len(prof)
    for r,x in prof:V+=[(c[0]+x,c[1]+r*np.cos(a),c[2]+r*np.sin(a)) for a in t]
    for i in range(q-1):
        for j in range(n):k=(j+1)%n;F.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    return V,F
def join(L):
    V=[];F=[]
    for v,f in L:k=len(V);V+=[tuple(x) for x in v];F+=[tuple(i+k for i in g) for g in f]
    return V,F
def view(d=(1.2,-1,.45),dist=62,at=(0,14.4,7)):
    """Turn the 3D view so that the work can be followed."""
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=='VIEW_3D':
                s=a.spaces.active;s.shading.type='MATERIAL';s.overlay.show_floor=True;r=s.region_3d;r.view_perspective='PERSP';r.view_rotation=Vector(d).to_track_quat('Z','Y');r.view_location=at;r.view_distance=dist;s.clip_end=10000;a.tag_redraw()
