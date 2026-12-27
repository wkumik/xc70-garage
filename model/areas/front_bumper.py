"""Front bumper of the XC70: one-piece plastic bumper, raised frame round the plate and intake, fog lamps, covers, wiper pockets.
Sources: DSC03635, 3638, 3641, 3649, 3656 (straightened with the scan's camera positions, so the outlines below are read in cm),
depths from the scan point cloud, overall surface from the base mesh parts b_xfront and b_xbmptrm (V70 moulding taken out).
Estimates: depth of the fog lamp recesses and wiper pockets, everything behind the plate, slat count and thickness, sheet thickness,
undersides (dark return to the undertray), dark strip behind the headlamp gap, fog reflector, colours, depth of the seams, purpose of the two small square covers, width of the tow eye cover (outer end is faint in the photos)."""
import bpy,numpy as np,shapely,shapely.affinity,kit
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon,LineString,Point,box
from scipy.interpolate import PchipInterpolator,RectBivariateSpline
from scipy.ndimage import gaussian_filter,gaussian_filter1d
BASE=('b_xfront','b_xbmptrm','b_xfrntb','b_xopen','b_xfglt')      # read first, removed at the end of build()
REPLACES=('fog_lamp','fog_lamp_r','fog_lamp_bezel','fog_lamp_bezel_r','fog_lamp_reflector','fog_lamp_reflector_r')
kit.MAT.setdefault('bumper',((.043,.035,.038),0,.5,1))             # browner than the arches, as in the photos
kit.MAT.setdefault('fog_glass',((.15,.15,.155),0,.12,.65));kit.MAT.setdefault('fog_mirror',((.3,.31,.33),.5,.4,1))      # milky grey in the photos
BOT=25.2
# outlines in x,z (cm), left half
SEAM=[(0,51.9),(12,51.9),(22,51.8),(30,51.4),(35,50.9),(38,49.8),(40,48.1),(41.6,45.8),(43.1,43),(44.4,40.2),(45,37),(45.6,34),(46.6,31),(47.8,28),(49.2,BOT)]
INNER=[(0,49.4),(24,49.4),(28.2,49.1),(29.6,48.2),(30.4,45),(31.3,40),(32.1,35),(32.5,31.6),(32,30),(30,29.1),(24,28.7),(12,28.5),(0,28.4)]
def geo(names):
    V=[];F=[]
    for n in names:
        me=bpy.data.meshes.get('src_'+n)
        if me is None:me=bpy.data.objects[n].data.copy();me.name='src_'+n;me.use_fake_user=True   # so that build() can run again
        k=len(V);V+=[v.co*10 for v in me.vertices];F+=[[i+k for i in p.vertices] for p in me.polygons]
    return V,F
class Skin:
    """wrap-round surface: u = way along the bumper from its middle, v = height, d = distance out from the level line at z 47"""
    def __init__(s):
        V,F=geo(('b_xfront',));T=BVHTree.FromPolygons(V,F);P=[]
        for a in np.radians(np.arange(-90,-19,.5)):       # level line seen from a point inside
            c=Vector((0,-20,47.013));d=Vector((np.cos(a),np.sin(a),0));h=T.ray_cast(c+d*200,-d)[0]
            if h:P.append((h.x,h.y))
        P=np.array(P);P[0,0]=0;w=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];s.L=w[-1];q=np.arange(0,s.L,.5);C=np.stack([np.interp(q,w,P[:,i]) for i in(0,1)],1)
        m=np.r_[C[:0:-1]*[-1,1],C];e=C[-1]-C[-9];e/=np.hypot(*e);end=C[-1]+np.outer(np.arange(1,81)*.5,e);m=np.r_[end[::-1]*[-1,1],m,end]
        m=gaussian_filter1d(m,14,axis=0,mode='nearest');n0=len(end)+len(C)-1;s.q=(np.arange(len(m))-n0)*.5;s.C=m
        t=np.gradient(m,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);s.N=np.stack([t[:,1],-t[:,0]],1)
        U=np.arange(0,s.L+12,.5);W=np.arange(24,79,.25);D=np.full((len(U),len(W)),np.nan)
        for i,u in enumerate(U):
            c,n=s.at(np.array([u]));c=c[0];n=n[0]
            for j,z in enumerate(W):
                h=T.ray_cast(Vector((c[0]+n[0]*12,c[1]+n[1]*12,z+.007)),Vector((-n[0],-n[1],0)),32)[0]
                if h:D[i,j]=(h.x-c[0])*n[0]+(h.y-c[1])*n[1]
        raw=np.isfinite(D)
        x=s.at(U)[0][:,0];a,b=[np.interp(k,x,U) for k in(46,67)]       # old wiper pocket out: bridge it sideways
        for j,z in enumerate(W):
            if 56<z<61.5:
                r=D[:,j];g=np.isfinite(r);k=g&((U<a)|(U>b))
                if k.sum()>8:
                    f=PchipInterpolator(U[k],r[k]);i=(U>=a)&(U<=b);D[i,j]=f(U[i]) if (U[k]<a).any() and (U[k]>b).any() else np.nan
        for i,u in enumerate(U):
            top=np.interp(u,[0,60,100],[56.6,56.8,58.6]);r=D[i];g=np.isfinite(r);hi=g&(W>top);lo=g&(W>43.5)&(W<50)
            pv,pd=s.low(u);zz=list(pv)+list(W[lo]);dd=list(pd)+list(D[i,lo]) if lo.any() else list(pd)
            if hi.any():
                zh=W[hi];dh=r[hi];k=(zh<57.3)|(zh>73.7) if u<27 else zh>0;zh,dh=zh[k],dh[k]
                zz+=list(zh);dd+=list(dh);m=min(len(zh),9)
                if m>2:g_=np.clip(np.polyfit(zh[-m:],dh[-m:],1)[0],-3.5,.2);zz+=[zh[-1]+4];dd+=[dh[-1]+4*g_]
            f=PchipInterpolator(zz,dd,extrapolate=False);y=f(W);k=np.isfinite(y);D[i]=np.interp(W,W[k],y[k])
        for j in np.where(W>42)[0]:       # past the base mesh's rear edge: carry the last value on
            k=np.where(raw[:,j]&(U<131))[0]
            if len(k)and U[k[-1]]>100:D[k[-1]-1:,j]=D[k[-1]-2,j]
        full=np.r_[D[:0:-1],D];a=gaussian_filter(full,(2.2,2.),mode='nearest');b=gaussian_filter(full,(2.2,.8),mode='nearest');t=np.clip((W-40.5)/2,0,1);full=b*(1-t)+a*t
        # the base mesh is made of flat faces about 5 cm wide: take their waves out, more on the plain lower part than round grille and lamps
        A=gaussian_filter(full,(24,0),mode='nearest');A=np.where(W>41,gaussian_filter(A,(0,8),mode='nearest')*np.clip((W-41)/5,0,1)+A*(1-np.clip((W-41)/5,0,1)),A)
        C=gaussian_filter(full,(6,5),mode='nearest');t=np.clip((W-52)/7,0,1);t=t*t*(3-2*t);full=A*(1-t)+C*t;s.S=RectBivariateSpline(np.r_[-U[:0:-1],U],W,full)
    @staticmethod
    def low(u):
        """lower part, from the scan: ledge at z 39.4..37.4, then tucking under; deeper next to the frame"""
        v=np.array([24,25.2,26,28,30,32,34,35.8,37.3,39.5,41]);o=np.array([-10.3,-9.2,-8.2,-6.,-4.2,-2.7,-1.4,-.35,.25,-1.1,-.75]);i=np.array([-13,-12,-11.2,-9.3,-7.,-5.,-3.3,-1.6,.1,-1.1,-.75])
        t=np.clip((u-47)/7,0,1);t=t*t*(3-2*t);c=np.clip((u-88)/26,0,1);return v,i*(1-t)+o*t-.7*c*np.clip((41-v)/3,0,1)
    def at(s,u):return np.stack([np.interp(u,s.q,s.C[:,i]) for i in(0,1)],-1),np.stack([np.interp(u,s.q,s.N[:,i]) for i in(0,1)],-1)
    def d(s,u,v):return s.S.ev(u,v)
    def put(s,u,v,d):
        c,n=s.at(u);return np.stack([c[...,0]+n[...,0]*d,c[...,1]+n[...,1]*d,v],-1)
    def __call__(s,u,v,o=0.):
        u=np.asarray(u,float);v=np.asarray(v,float);return s.put(u,v,s.d(u,v)+o)
    def U(s,x):k=len(s.q)//2;return np.sign(x)*np.interp(np.abs(x),s.C[k:,0],s.q[k:])
    def uv(s,p):
        """nearest place on the level line for points (x>0,y)"""
        k=len(s.q)//2;C=s.C[k:];i=((p[:,None,:2]-C[None])**2).sum(2).argmin(1);t=((p[:,:2]-C[i])*np.stack([-s.N[k:][i,1],s.N[k:][i,0]],1)).sum(1);return np.stack([s.q[k:][i]+t,p[:,2]],1)
def soft(P,closed=False):
    """hand-read points -> even, smooth line"""
    return kit.curve(P,8,1.2)
def ring(r,seg):
    L=LineString(r.coords);C=np.array(r.coords)[:-1];a=C-np.roll(C,1,0);b=np.roll(C,-1,0)-C;an=np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1)))
    cut=sorted({0.}|{L.project(Point(c)) for c in C[an>.45]});cut.append(L.length);o=[]
    for s,e in zip(cut,cut[1:]):
        if e-s>1e-4:n=max(1,int(round((e-s)/seg)));o+=[L.interpolate(s+(e-s)*i/n).coords[0] for i in range(n)]
    return np.array(o)
def nrm(mp,A,e=.12):
    a=mp(A[:,0]+e,A[:,1])-mp(A[:,0]-e,A[:,1]);b=mp(A[:,0],A[:,1]+e)-mp(A[:,0],A[:,1]-e);n=np.cross(a,b);return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def sheet(name,mp,P,m,step=1.,seg=None,rim=1.4,bev=.3,lines=(),mirror=False,sub=None):
    """skin over outline P with rounded, returned edges. lines: shape edges the triangles must follow."""
    P=P.buffer(-bev);P=max(P.geoms,key=lambda g:g.area) if P.geom_type!='Polygon' else P;seg=seg or step*.7
    R=[ring(P.exterior,seg)]+[ring(h,seg) for h in P.interiors];uv=[];E=[];ids=[];I=P.buffer(-step*.45)
    for r in R:k=len(uv);n=len(r);uv+=list(map(tuple,r));ids.append(np.arange(k,k+n));E+=[(k+i,k+(i+1)%n) for i in range(n)]
    LL=[]
    for l in lines:
        g=l.intersection(I)
        for h in getattr(g,'geoms',[g]):
            if h.geom_type=='LineString' and h.length>step:
                n=max(1,int(h.length/seg));k=len(uv);uv+=[h.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)];E+=[(k+i,k+i+1) for i in range(n)];LL.append(h)
    if LL:I=I.difference(shapely.union_all(LL).buffer(step*.45))
    x0,y0,x1,y1=P.bounds;gx,gy=np.meshgrid(np.arange(x0+step/2,x1,step),np.arange(y0+step/2,y1,step));gx[::2]+=step/2;k=shapely.contains_xy(I,gx.ravel(),gy.ravel());uv+=list(zip(gx.ravel()[k],gy.ravel()[k]))
    vv,_,ff,ov,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,[],0,1e-5);A=np.array([tuple(v) for v in vv]);F=np.array([list(f) for f in ff]);c=A[F].mean(1);F=F[shapely.contains_xy(P,c[:,0],c[:,1])]
    back={j:i for i,o in enumerate(ov) for j in o};V=np.asarray(mp(A[:,0],A[:,1]),float);N=nrm(mp,A)
    q=A[F];ar=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]);F[ar<0]=F[ar<0][:,::-1]
    V=list(V);N=list(N);F=[tuple(f) for f in F]
    if rim>0:
        for li,L in enumerate(ids):
            L=np.array([back[i] for i in L]);a=A[L];t=np.roll(a,-1,0)-np.roll(a,1,0);n2=np.stack([t[:,1],-t[:,0]],1);n2/=np.linalg.norm(n2,axis=1,keepdims=True)+1e-9
            if not shapely.contains_xy(P,*(a[0]-n2[0]*.02)):n2=-n2
            p=np.array([V[i] for i in L]);n=np.array([N[i] for i in L]);o=np.asarray(mp(a[:,0]+n2[:,0]*.1,a[:,1]+n2[:,1]*.1))-p;o-=n*(o*n).sum(1,keepdims=True);o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-9
            k=len(V);w=len(L);rows=[(bev*(1-np.cos(b)),bev*np.sin(b),n*np.cos(b)+o*np.sin(b)) for b in np.radians([30,60,90])]+[(rim,bev,o)]
            for d,s,nn in rows:V+=list(p-n*d+o*s);N+=list(nn)
            K=[L]+[np.arange(k+j*w,k+(j+1)*w) for j in range(len(rows))]
            for a_,b_ in zip(K,K[1:]):
                for i in range(w):
                    j=(i+1)%w;f=(a_[i],a_[j],b_[j],b_[i]);X=[V[x] for x in f];g=np.cross(X[2]-X[0],X[3]-X[1]);F.append(f if g@(N[f[0]]+N[f[2]])>=0 else f[::-1])
    return kit.both(name,np.array(V),F,m,np.array(N),mirror=mirror)
def loft(name,R,m,mirror=False,inside=True):
    """walls through closed rings (rows, points, 3); inside: the visible side looks at the middle"""
    R=np.asarray(R,float);a=R[0];c=a.mean(0);i=0;n=np.cross(R[0][1]-R[0][0],R[1][0]-R[0][0]);f=(n@(c-R[0][0])>0)==inside
    return kit.grid(name,R,m,mirror=mirror,closeu=True,flip=not f)
def oval(c,a,b,n=72,p=2.):
    t=np.arange(n)/n*2*np.pi;f=lambda w:np.sign(w)*np.abs(w)**(2/p);return Polygon(np.stack([c[0]+a*f(np.cos(t)),c[1]+b*f(np.sin(t))],1))
def sym(L):return [(-x,z) for x,z in L[:0:-1]]+list(L)
def build():
    S=Skin();u=lambda L:[(float(S.U(x)),z) for x,z in L]
    # outline of the whole bumper: upper and rear edges from the base mesh
    V,F=geo(('b_xfront','b_xbmptrm'));V=np.array([tuple(v) for v in V]);A=S.uv(V*[1,1,1]);T=[Polygon(A[f]) for f in F if V[f,0].min()>-.01]
    B=shapely.union_all([t.buffer(.03) for t in T if t.area>1e-4]).buffer(-.03);e=[A[(np.abs(A[:,1]-z)<1.6)&(V[:,0]>60),0].max() for z in(34,41.5)]
    B=shapely.union_all([B,Polygon([(0,56.5),(0,BOT)]+[(e[0]-.4-5*(1-np.sin(t)),BOT+5*(1-np.cos(t))) for t in np.linspace(0,np.pi/2,9)]+[(e[0],36),(e[1],41.5),(e[1]-2,56.5)])]).buffer(.4).buffer(-.4);B=max(getattr(B,"geoms",[B]),key=lambda k:k.area);B=Polygon(B.exterior).union(box(-1,30,3,57.4)).union(box(-1,56,28,74.5))
    g=[k for k in __import__('xc').shadow('xgrltrm')];g=max(g,key=lambda k:k.area);G=Polygon(g.exterior).buffer(-4).buffer(3.3);G=Polygon([(float(S.U(x)),z) for x,z in G.exterior.coords])
    B=B.union(shapely.affinity.translate(B.intersection(box(-1,73,60,90)),0,.3)).difference(G);B=max(getattr(B,'geoms',[B]),key=lambda k:k.area);B=B.buffer(.4).buffer(-.8).buffer(.4)
    rz=np.linspace(34,60,40);re=PchipInterpolator([34,41.5,46.5,53,57,60],[e[0],e[1],119.3,122,124.3,126.6])(rz)      # even rear edge
    B=B.union(Polygon([(105,34),(105,56)]+[(a,z) for a,z in zip(re,rz) if z<=56][::-1]).buffer(0)).difference(Polygon(list(zip(re,rz))+[(150,60),(150,34)]))
    B=B.union(shapely.affinity.scale(B,-1,1,origin=(0,0)));B=B.union(B.buffer(1,join_style=2).buffer(-1,join_style=2).intersection(box(-2,70,2,90)));B=Polygon(B.exterior,[h for h in B.interiors if Polygon(h).area>20])
    top=soft(SEAM);seam=u(sym(top));mod=Polygon(seam+[(seam[-1][0],BOT-3),(seam[0][0],BOT-3)]).buffer(0);seamL=LineString(seam)
    inn=Polygon(u(sym(soft(INNER[:7])[:-1]+soft(INNER[6:]))[:-1])).buffer(0)
    fc=(56.4,33.4);fog=oval(fc,7.1,5.25,p=2.25);fog=Polygon(u(fog.exterior.coords));lamp=oval((55.8,34.),4.9,4.05,p=2.2)
    mir=lambda p:shapely.affinity.scale(p,-1,1,origin=(0,0))
    pk=Polygon(u(soft([(50.7,63),(51,61),(52.2,59.5),(54.6,58.5),(57.8,58.2),(61.3,58.5),(65,59.6),(68.3,61),(71.5,63)]))).buffer(0)
    # ledge edges for clean highlights
    ends=B.bounds;led=[LineString([(s*S.U(45),z),(s*ends[2],z)]) for s in(1,-1) for z in(39.4,38.4,37.4,36.4)]
    body=B.difference(mod.buffer(.08)).difference(fog).difference(mir(fog)).difference(pk).difference(mir(pk));body=max(getattr(body,'geoms',[body]),key=lambda k:k.area)
    sheet('front_bumper',S,body,'bumper',step=1.05,seg=.75,rim=.8,bev=.2,lines=led)
    # frame round plate and intake
    fv=np.array([24,25.2,27,28.5,30,32,36,40,44,49,53]);fd=np.array([-11.3,-10.2,-8.9,-7.6,-5.6,-3.2,-.5,1.15,1.8,1.95,1.95]);FD=PchipInterpolator(fv,fd)
    innL=inn.exterior
    def fr0(a,v,o=0.):
        a=np.asarray(a,float);v=np.asarray(v,float);t=shapely.distance(shapely.points(a,v),seamL);k=2.1;h=.2;w=t/k;w=np.where(w<1-h,w,np.where(w>1+h,1.,1-(1+h-w)**2/(4*h)))
        lo=np.minimum(S.d(a,v)-.1,FD(v)+.2);return S.put(a,v,lo*(1-w)+FD(v)*w-.55*np.clip(1-shapely.distance(shapely.points(a,v),innL)/.9,0,1)**2+o)
    def fr(a,v,o=0.):
        p=fr0(a,v,o);k=np.clip((np.abs(p[...,0])-26.5)/4.5,0,1);k=k*k*(3-2*k);f=np.maximum(p[...,1],-90.95+o*-1);top=np.clip((np.asarray(v,float)-43)/3,0,1)    # stay behind the plate
        p[...,1]+=(f-p[...,1])*(1-k)*top;return p
    M=mod.intersection(box(-99,BOT-.1,99,99));ch=[LineString(list(k.exterior.coords)) for k in(mod.buffer(-1.6),mod.buffer(-2.1),mod.buffer(-2.6),inn.buffer(.65),inn.buffer(1.1))]
    sheet('front_bumper_frame',fr,M.buffer(-.08).difference(inn),'bumper',step=1.,seg=.6,rim=2.6,bev=.22,lines=ch)
    sheet('front_bumper_frame_seam',lambda a,v:fr(a,v,-2.4),mod.buffer(1.2).difference(mod.buffer(-1.2)).intersection(box(-99,BOT+.05,99,99)),'black',step=1.2,rim=0,bev=.01)
    # recess: tunnel, slats, plate carrier, two uprights
    r=ring(inn.buffer(.3).exterior,1.);yb=-70.5;p0=fr(r[:,0],r[:,1],-2.2);r1=ring(inn.buffer(.25).exterior,1.);n=len(r);L1=LineString(np.r_[r1,r1[:1]]);r1=np.array([L1.interpolate(L1.project(Point(k))).coords[0] for k in r])
    R=[fr(r1[:,0],r1[:,1],-.2),p0]      # starts just behind the frame's rounded edge
    for t in(.5,1.):q=p0.copy();q[:,1]=p0[:,1]*(1-t)+(yb+.8)*t;R.append(q)
    loft('front_bumper_intake_duct',R,'black')
    hole=Polygon(p0[:,[0,2]]).buffer(.2);fl=lambda y:(lambda a,v:np.stack([np.asarray(a,float),np.full(np.shape(a),y),np.asarray(v,float)],-1))
    sheet('front_bumper_intake_back',fl(yb+.7),hole,'black',step=4,seg=2,rim=0,bev=.01)
    W=[];K=[]
    for z in np.arange(29.6,45,1.15):
        g=hole.intersection(LineString([(-60,z),(60,z)])).bounds;X=np.linspace(g[0],g[2],13);k=len(W)
        for y,dz in((yb+.6,.2),(yb-1.5,.2),(yb-1.75,.05),(yb-1.75,-.05),(yb-1.5,-.2),(yb+.6,-.2)):W+=[(a,y,z+dz) for a in X]
        K+=[(k+i*13+j,k+(i+1)*13+j,k+(i+1)*13+j+1,k+i*13+j+1) for i in range(5) for j in range(12)]
    o=kit.obj('front_bumper_intake_slats',W,K,'plastic');o.data.set_sharp_from_angle(angle=.7)
    def carrier(a,v):
        a=np.asarray(a,float);v=np.asarray(v,float);t=np.clip((np.abs(a)-25.2)/6.5,0,1);t=t*t*(3-2*t);return np.stack([a,-91.02+7.5*t+np.clip(41.5-v,0,2)**2*.5,v],-1)
    ca=Polygon([(-31.2,50.2),(31.2,50.2),(32.2,40.2),(-32.2,40.2)]).intersection(Polygon([(float(np.sign(a)*np.interp(abs(a),S.q[len(S.q)//2:],S.C[len(S.q)//2:,0])),z) for a,z in inn.buffer(.8).exterior.coords]))
    sheet('front_bumper_plate_carrier',carrier,ca,'plastic',step=1.4,rim=3.5,bev=.4)
    def post(a,v):
        a=np.asarray(a,float);v=np.asarray(v,float);y=np.interp(v,[27.5,30,34,40,42],[-80.5,-82.3,-85.3,-88.6,-89.5]);return np.stack([a,y+((a-17.4)/2.6)**2*.5,v],-1)
    sheet('front_bumper_intake_post',post,Polygon([(14.7,41.5),(20.3,41.5),(19.4,28.2),(15.6,28.2)]),'plastic',step=.8,rim=9,bev=.6,mirror=True)
    # dark return along the lower edge, closes the view between bumper and undertray
    a=np.linspace(-108,108,145);mid=np.abs(a)<S.U(48.6);z=np.full(len(a),25.75);q0=np.where(mid[:,None],fr(a,z,-.6),S(a,z,-.6));n=S.at(a)[1];q1=q0.copy();q1[:,:2]-=n*7;q1[:,2]=25.85
    kit.grid('front_bumper_lower_return',np.stack([q0,q1]),'black',flip=np.cross(q0[1]-q0[0],q1[0]-q0[0])[2]>0)
    # fog lamps
    yl=-75.6;lr=ring(lamp.buffer(.25).exterior,.45);a=ring(fog.exterior,.45)
    ang=lambda q,c:np.unwrap(np.arctan2(q[:,1]-c[1],q[:,0]-c[0]))
    P0=S(a[:,0],a[:,1],-.5);th=np.arctan2(P0[:,2]-fc[1],P0[:,0]-fc[0]);ls=np.arctan2(lr[:,1]-34.,lr[:,0]-55.8);i=np.argsort(ls);L=np.stack([np.interp(th,ls[i],lr[i,j],period=2*np.pi) for j in(0,1)],1)
    P1=np.stack([L[:,0],np.full(len(L),yl),L[:,1]],1);RR=[]
    for t in np.linspace(0,1,9):
        w=1-(1-t)**1.7;q=P0*(1-w)+P1*w;q[:,1]=P0[:,1]*(1-t)+yl*t;RR.append(q)
    q=P1.copy();q[:,1]+=1.6;RR.append(q);loft('fog_lamp_bezel',RR,'bumper',mirror=True)
    dome=lambda y,b:(lambda a_,v:np.stack([np.asarray(a_,float),y+b*(((np.asarray(a_)-55.8)/4.9)**2+((np.asarray(v)-34)/4.05)**2),np.asarray(v,float)],-1))
    sheet('fog_lamp',dome(yl-.7,.9),lamp,'fog_glass',step=.8,seg=.45,rim=.8,bev=.2,mirror=True)
    sheet('fog_lamp_reflector',dome(yl+4.7,-3.6),lamp.buffer(.3),'fog_mirror',step=.8,seg=.5,rim=0,bev=.01,mirror=True)
    # wiper pockets under the headlamps: raised lip, dish behind it
    pr=pk.buffer(.75,join_style=1).intersection(B.buffer(.1)).union(pk.buffer(-.9).intersection(B.buffer(.7)));pr=pr.buffer(-.15).buffer(.15);edge=LineString([c for c in pk.exterior.coords[:-1]])
    def dish(a_,v):
        a_=np.asarray(a_,float);v=np.asarray(v,float);pt=shapely.points(a_,v);ins=shapely.contains_xy(pk,a_,v);t=shapely.distance(pt,edge)*np.where(ins,1,-1);p=S(a_,v)
        w=np.clip(t/1.0,0,1);w=w*w*(3-2*w);lip=.28*np.exp(-((t+.3)/.42)**2);p[...,1]+=2.4*w-lip*.7;p[...,2]+=-.9*w+lip*.7;return p
    sheet('front_bumper_wiper_pocket',dish,pr,'bumper',step=.45,seg=.4,rim=.5,bev=.12,lines=[LineString(pk.buffer(-k).exterior.coords) for k in(.02,.35,.7,1.05)],mirror=True)
    # dark strip behind the gap under the headlamps
    gap=B.buffer(.9).difference(B.buffer(-.8)).intersection(box(float(S.U(42)),57,B.bounds[2]-1,66))
    sheet('front_bumper_headlamp_gap',lambda a_,v:S(a_,v,-1.1-2.4*np.clip(1.4-shapely.distance(shapely.points(a_,v),pk),0,1)),max(getattr(gap,'geoms',[gap]),key=lambda k:k.area),'black',step=.9,seg=.8,rim=0,bev=.01,mirror=True)
    # covers, flush, seen as thin seams: two small square ones, one larger over the tow eye on the car's right
    def cover(name,b,r,mirror):
        P=Polygon([(float(S.U(x)),z) for x,z in box(*b).buffer(-r).buffer(r).exterior.coords]);sheet(name,lambda a_,v:S(a_,v,.11),P.buffer(-.09),'bumper',step=.9,seg=.45,rim=.1,bev=.09,mirror=mirror)
        sheet(name+'_seam',lambda a_,v:S(a_,v,.035),P.buffer(.02),'black',step=.9,seg=.45,rim=0,bev=.01,mirror=mirror)
    cover('front_bumper_small_cover',(42.4,50.2,45.9,53.2),.7,True)
    cover('front_bumper_tow_eye_cover',(-53,41.5,-46.8,46.6),.8,False)
    for n in BASE:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
