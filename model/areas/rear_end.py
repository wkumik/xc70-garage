"""Rear end: bumper with cover, parking sensors, tow bar with socket, tail lamps, rear wiper, badges.

Sources
  Own photos (exterior/): DSC03439, 3443, 3446 square on; 3436, 3449, 3453, 3454, 3458, 3464 from the sides;
  3572, 3574, 3584, 3591 close-ups of bumper, sensors, tow bar and lower edge. preview/ortho_rear.png and points of the photo scan.
  Bumper plan and profile, lamp surface (table LAMP) and the borders beside it (EDGE): cut from the base mesh by Dennis Andersson,
  as numbers, because the old parts are gone when build() runs.
Measured from two or more photos
  4 sensors: x +-69.8 and +-22.1, z 49.1. Notches in the cover x +-33.5, +-11.2, z 50.7. Towing eye cover on the car's right,
  x -54.3 to -62.1, top z 46.5. Ball centre x 1.7, y 402.1, z 39.3. Wiper tip x -44, z 102.5.
Estimates
  Tow bar: cross beam, second cheek plate, everything behind the bumper, bracket, bolt sizes, socket details, cable route.
  Lamps: how the inside is divided, rib spacing and depth, case depth 3.5, lens edges. The photos show the colours, not the reflectors.
  Bumper: how the lower edge rolls under, sheet thickness, depth of the moulded lines, shelf and dark lining behind the slot.
  Wiper: pivot, nut, thicknesses. Handle and plate lamps: plain shapes, sizes guessed.
  Badges: a plain font, not Volvo's letters; height above the panel.
Left out: scrapes on the right rear corner. No reflectors on the bumper and no amber in the lamps: none in the photos.
"""
import re,sys,numpy as np,bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import shapely
from shapely.geometry import Polygon,LineString,box
from scipy.interpolate import PchipInterpolator,RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d
import kit
from parts import ARCH_R
REPLACES=('b_xbmpr','b_xbmprb','b_xbmprtrm','b_xbrklt','b_xbklt','b_xwprbse','b_xwblade','b_xsmarm','b_xpivot','b_xwpra')   # the gap sheets b_whitexgaps and b_greenxgaps are read, then removed, by areas/body.py
for n,m in dict(lamp_red=((.22,.002,.006),0,.06,.55),lamp_clear=((.55,.57,.6),0,.05,.16),lamp_silver=((.27,.27,.29),.75,.25,1),lamp_red_ribs=((.42,.012,.012),.3,.28,1),
    lamp_red_solid=((.40,.006,.010),0,.25,1),lamp_red_deep=((.10,.001,.002),0,.05,.64),lamp_red_ribs_deep=((.16,.003,.004),.22,.28,1),
    lamp_red_solid_deep=((.14,.002,.003),0,.24,1),lamp_dark=((.02,.018,.02),0,.6,1),sensor=((.62,.63,.65),0,.35,1),label=((.72,.73,.75),0,.45,1),cast_iron=((.05,.045,.043),.3,.6,1)).items():kit.MAT.setdefault(n,m)
OUT=(0,330,60);U0=80.
I=lambda x,X,Y:np.interp(x,X,Y)
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

# ---------------------------------------------------------------- general sheet: like kit.panel, but with chosen grid lines and an edge that may change along its length
def sheet(name,mp,P,m,us,vs,bev=.3,rim=2.,r=0.,mirror=False,seg=.6,out=OUT,near=.3,nr=3,keep=None):
    """us, vs: grid lines. bev(uv), rim(uv): radius of the rolled edge and depth of the flange behind it (numbers or functions)."""
    fb=bev if callable(bev) else (lambda a:np.full(len(a),float(bev)));fr=rim if callable(rim) else (lambda a:np.full(len(a),float(rim)))
    P=kit.rnd(P,r)
    if P.geom_type!='Polygon':P=max(P.geoms,key=lambda g:g.area)
    loops=[kit._ring(P.exterior,seg)]+[kit._ring(h,min(seg,h.length/24)) for h in P.interiors];uv=[];E=[];ids=[]
    for L in loops:
        L=np.array(L);t=np.roll(L,-1,0)-np.roll(L,1,0);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;q=np.stack([-t[:,1],t[:,0]],1);b=fb(L)
        s=1 if shapely.contains_xy(P,*(L[0]+q[0]*.02)) or shapely.contains_xy(P,*(L[3]+q[3]*.02)) else -1
        L=L+q*s*b[:,None];k=len(uv);uv+=[tuple(p) for p in L];ids.append(list(range(k,k+len(L))));E+=[(k+i,k+(i+1)%len(L)) for i in range(len(L))]
    R=Polygon([uv[i] for i in ids[0]],[[uv[i] for i in L] for L in ids[1:]]).buffer(0)
    gx,gy=np.meshgrid(us,vs);J=R.buffer(-near);k=shapely.contains_xy(J,gx.ravel(),gy.ravel())&(np.ones(gx.size,bool) if keep is None else keep(gx.ravel(),gy.ravel()));uv+=list(zip(gx.ravel()[k],gy.ravel()[k]))
    vv,_,ff,ov,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,[],0,1e-5);A=np.array([tuple(v) for v in vv]);F=np.array([list(f) for f in ff if len(f)==3]);c=A[F].mean(1);F=F[shapely.contains_xy(R,c[:,0],c[:,1])]
    back={j:i for i,o in enumerate(ov) for j in o};V=np.asarray(mp(A[:,0],A[:,1]),float);N=kit.normal(mp,A,.12);s=np.sign(((V-np.array(out,float))*N).sum(1).sum());N*=s
    t=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=(t*N[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,::-1];V=list(V);N=list(N);F=[tuple(f) for f in F]
    for li,L in enumerate(ids):
        L=[back[i] for i in L];a=A[L];b=fb(a)[:,None];d=np.maximum(fr(a)[:,None],b+.05);p=np.array([V[i] for i in L]);n=np.array([N[i] for i in L]);tg=np.roll(a,-1,0)-np.roll(a,1,0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
        q=np.stack([tg[:,1],-tg[:,0]],1);s=-1 if shapely.contains_xy(R,*(a[0]+q[0]*.02)) or shapely.contains_xy(R,*(a[3]+q[3]*.02)) else 1;q*=s
        o=np.asarray(mp(a[:,0]+q[:,0]*.1,a[:,1]+q[:,1]*.1))-np.asarray(mp(a[:,0],a[:,1]));o-=n*(o*n).sum(1,keepdims=True);o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-9;w=len(L);Q=[L]
        for k in range(1,nr+2):
            g=np.pi/2*min(k,nr)/nr;x=p+o*b*np.sin(g)-n*(b*(1-np.cos(g)) if k<=nr else d);Q.append(list(range(len(V),len(V)+w)));V+=list(x);N+=list(n*np.cos(g)+o*np.sin(g))
        for a_,b_ in zip(Q,Q[1:]):
            for i in range(w):
                j=(i+1)%w;f=(a_[i],a_[j],b_[j],b_[i]);X=[V[x] for x in f];nn=np.cross(X[2]-X[0],X[3]-X[1]);F.append(f if nn@(N[f[0]]+N[f[2]])>=0 else f[::-1])
    return kit.both(name,np.array(V),F,m,np.array(N),mirror=mirror)
def sweep(path,wid,thk,up=(0,0,1),n=20,p=2.,cap=True):
    """round or flat bar along a line; p=2 round, larger = squarer. Returns V,F."""
    Q=np.array(path,float);m=len(Q);w=np.broadcast_to(np.asarray(wid,float),m);h=np.broadcast_to(np.asarray(thk,float),m);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);V=[];F=[];a=np.arange(n)/n*2*np.pi
    c=np.sign(np.cos(a))*abs(np.cos(a))**(2/p);s=np.sign(np.sin(a))*abs(np.sin(a))**(2/p)
    for i in range(m):
        x=np.cross(up,T[i]);x/=np.linalg.norm(x);y=np.cross(T[i],x);V+=[Q[i]+x*w[i]*c[k]+y*h[i]*s[k] for k in range(n)]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
    if cap:F+=[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return V,F
def smooth(P,n=8):
    P=np.array(P,float);q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def turned(prof,c,ax,n=32):
    """turned part: prof (radius, distance along ax). Returns V,F."""
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);x=np.cross(ax,(0,0,1) if abs(ax[2])<.9 else (0,1,0));x/=np.linalg.norm(x);y=np.cross(ax,x);a=np.arange(n)/n*2*np.pi
    V=[np.array(c)+ax*d+(x*np.cos(t)+y*np.sin(t))*r for r,d in prof for t in a];q=len(prof);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(q-1) for j in range(n)];return V,F
def slab(P,o,ex,ey,t,b=.12):
    """flat plate of thickness t with softened edges: outline P (x along ex, y along ey), back face at o, front towards ex x ey. Returns V,F."""
    ex=np.array(ex,float);ex/=np.linalg.norm(ex);ey=np.array(ey,float);ey-=ex*(ex@ey);ey/=np.linalg.norm(ey);ez=np.cross(ex,ey);o=np.array(o,float);V=[];F=[]
    R0=P.buffer(0);loops=[list(r.coords)[:-1] for r in [R0.exterior,*R0.interiors]];lv=[]
    for d,z in((0,0),(0,t-b),(-b,t)):
        for L in loops:
            q=np.array(L);tg=np.roll(q,-1,0)-np.roll(q,1,0);tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;w=np.stack([tg[:,1],-tg[:,0]],1);s=-1 if shapely.contains_xy(R0,*(q[0]+w[0]*.01)) else 1
            q=q+w*s*d;lv.append((len(V),len(L)));V+=[o+ex*a+ey*c+ez*z for a,c in q]
    k=len(loops)
    def cap(j0,flip):
        uv=[];E=[];idx=[]
        for j in range(j0,j0+k):
            s,n=lv[j];b0=len(uv);uv+=[((V[s+i]-o)@ex,(V[s+i]-o)@ey) for i in range(n)];idx+=range(s,s+n);E+=[(b0+i,b0+(i+1)%n) for i in range(n)]
        vv,_,ff,ov,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,[],0,1e-6);r=[]
        for f in ff:
            c=np.mean([vv[i] for i in f],0)
            if shapely.contains_xy(R0,*c):
                g=[idx[ov[i][0]] for i in f];a=np.cross(V[g[1]]-V[g[0]],V[g[2]]-V[g[0]])@ez;r.append(tuple(g) if (a>0)!=flip else tuple(g[::-1]))
        return r
    for l in range(2):
        for j in range(k):
            s,n=lv[l*k+j];q=lv[(l+1)*k+j][0];pv=[V[s+i] for i in range(n)];ar=.5*sum(((pv[i]-o)@ex)*((pv[(i+1)%n]-o)@ey)-((pv[(i+1)%n]-o)@ex)*((pv[i]-o)@ey) for i in range(n));fw=(ar>0)==(j==0)
            for i in range(n):
                f=(s+i,s+(i+1)%n,q+(i+1)%n,q+i);F.append(f if fw else f[::-1])
    return V,F+cap(0,True)+cap(2*k,False)
def hexa(c,ax,s=1.5,h=.9):
    """bolt head with washer: s = across flats"""
    a=turned([(0.01,0),(s*.72,0),(s*.72,.18),(.01,.18)],c,ax,24);b=turned([(s*.577,.15),(s*.577,h-.1),(s*.5,h),(.01,h)],c,ax,6);return kit.join([a,b])
def solid(name,L,m,flat=35,mirror=False):
    V,F=kit.join(L);r=kit.both(name,V,F,m,mirror=mirror)
    for o in r:o.data.set_sharp_from_angle(angle=np.radians(flat))
    return r
def outward(name):
    import bmesh
    for n in(name,name+'_r'):
        o=bpy.data.objects.get(n)
        if o:bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()

# ---------------------------------------------------------------- bumper
_x=[0,20,40,50,60,65,70,75,80,85,90];_y=[369.5,369.4,368.8,368.2,367.3,366.5,365.6,363.6,360.8,357.2,352.]                      # rear face at the height of the lamp's lower edge
_rz=[45,57,59,62,66,68,70,72,74,74.5];_ro=[7.7,7.7,7.3,6.3,4.7,3.75,2.8,1.75,.45,0]                                                         # how far it comes out lower down
_sy=[296,302,310,318,326,335,345,355,365,370,377,384];_s56=[89.9,89.3,88.4,87.4,86.4,85.3,83.9,82.3,80.35,79.2,77.4,75.2];_s74=[90.,89.4,88.3,87.55,86.8,85.9,84.6,82.9,80.6,79.2,77.2,75.]
_Yt=PchipInterpolator(_x,_y);_S5=PchipInterpolator(_sy,_s56);_S7=PchipInterpolator(_sy,_s74);_Rm=PchipInterpolator(_rz,_ro)
def Yt(x,z):return _Yt(np.clip(x,0,90))+_Rm(np.clip(z,45,74.5))
def Xs(y,z):t=np.clip((z-56)/18,0,1);y=np.clip(y,296,384);return _S5(y)*(1-t)+_S7(y)*t
_zz=np.linspace(45,74.5,60);_c=[]
for z_ in _zz:
    x_=79.
    for _ in range(40):x_=.5*x_+.5*Xs(Yt(x_,z_),z_)
    _c.append((x_,Yt(x_,z_)))
_c=np.array(_c)
def corner(z):z=np.clip(z,45,74.5);return I(z,_zz,_c[:,0]),I(z,_zz,_c[:,1])
def base(u,z):
    """smooth upper surface: u = way round from the car's middle (80 = corner), z = height"""
    u,z=np.broadcast_arrays(np.asarray(u,float),np.asarray(z,float));zz=np.clip(z,45,74.5);xc,yc=corner(zz);w=I(zz,[45,50,54,57.5,60],[9,6.5,3.2,1.2,.8]);X=0;Y=0;W=0
    for t in np.linspace(-.9,.9,13):
        a=u+t*w;q=abs(a);k=1-t*t;r=q<=U0;xr=np.minimum(q,U0)*xc/U0;ys=yc-(q-U0);X=X+k*np.sign(a)*np.where(r,xr,Xs(ys,zz));Y=Y+k*np.where(r,Yt(xr,zz),ys);W+=k
    return X/W,Y/W,z
def plan_n(u,z):
    a=base(u+.2,z);b=base(u-.2,z);tx,ty=a[0]-b[0],a[1]-b[1];l=np.hypot(tx,ty)+1e-9;return -ty/l,tx/l
_t=np.array([1,.88,.75,.5,.25,.1,.02,0]);_o=np.array([0,-.12,-.6,-2.2,-4.7,-7.,-9.0,-10.]);_q=np.r_[0,np.cumsum(np.hypot(np.diff(_t)*14,np.diff(_o)))];_q/=_q[-1]
_T=PchipInterpolator(_q,_t);_O=PchipInterpolator(_q,_o);V0,V1=28.,46.                                                                       # lower part: rolls under
_L=PchipInterpolator([45,50,50.5,51,53,53.6,54.1,55,75],[1,1,.985,.90,.13,.03,0,0,0])                                                  # the sloping ledge
def bottom(u):return I(abs(u),[0,45,70,84,100,112,136,150],[36.,35.6,35.7,35.5,33.,31.2,28.6,28.])
def side_y(u,z):return corner(z)[1]-(abs(u)-U0)
def lower(v):q=np.clip((V1-v)/(V1-V0),0,1);return _T(q),_O(q)
def bumper(u,v,d=0.):
    u=np.asarray(u,float);v=np.asarray(v,float);t,o=lower(v);zb=bottom(u);z=np.where(v>=V1,v,zb+t*(V1-zb));X,Y,_=base(u,z);nx,ny=plan_n(u,z);a=abs(u);y=side_y(u,z)
    A=.95+.2*sm(60,95,a);o=o*(1-.6*np.exp(-((a-80)/10)**2));f=A*_L(np.clip(v,45,75))-sm(338,319,y)*I(v,[40,42,44,46,50,54],[1.,1.25,1.7,1.25,.4,0])*(a>U0)+np.where(v<V1,o,0)*(1-.35*sm(334,316,y)*(a>U0))+d
    return np.stack([X+nx*f,Y+ny*f,z],-1)
COV=44.6
_K=PchipInterpolator([44,46,49,51,52.2,53.8,55,55.9,56.7,58],[.93,.96,.985,.995,1.,.97,.85,.55,.20,.10])
_Kl=PchipInterpolator([28,32,37,42,46],[.45,.55,.76,.95,1.])
def cover(u,v,d=0.):
    u=np.asarray(u,float);v=np.asarray(v,float);t,o=lower(v);zb=36.2-.6*(u/45)**2;z=np.where(v>=V1,v,zb+t*(V1-zb));X,Y,_=base(u,z);nx,ny=plan_n(u,z);x=X
    k=_K(np.clip(v,44,58))*np.where(v<V1,_Kl(np.clip(v,28,46)),1);f=k*(3.05+1.35*np.clip(1-(x/42.)**2,0,1))+np.where(v<V1,o*.93,0)
    for c in(-33.6,-11.2,11.2,33.6):                                                                                              # moulded lines with a short notch at the top
        e=np.sign(c)*-1;f=f-.13*np.exp(-((x-c)/.22)**2)*sm(51,50.4,v)*sm(34,39,v)-.13*np.exp(-((v-50.6)/.2)**2)*sm(-.4,.2,(x-c)*e)*sm(4.4,3.6,(x-c)*e)
    return np.stack([X+nx*(f+d),Y+ny*(f+d),z],-1)
def on(mp,x,z,g=(60,48)):
    """u,v of the point of a sheet at x,z"""
    u,v=float(x),float(z)
    for _ in range(30):
        p=mp(np.array([u,u+.05,u]),np.array([v,v,v+.05]));J=np.array([[p[1,0]-p[0,0],p[2,0]-p[0,0]],[p[1,2]-p[0,2],p[2,2]-p[0,2]]])/.05;du=np.linalg.solve(J,[x-p[0,0],z-p[0,2]]);u+=du[0];v+=du[1]
    return u,v
def frame(mp,u,v):
    p=mp(np.array([u]),np.array([v]))[0];n=kit.normal(mp,np.array([[u,v]]),.3)[0];n*=np.sign(n@(p-np.array(OUT)));return p,n
def disc(c,r,n=36):a=np.arange(n)/n*2*np.pi;return Polygon(np.c_[c[0]+r*np.cos(a),c[1]+r*np.sin(a)])
def ux(x,z):return x*U0/corner(z)[0]
HATCH=[(0,62.05),(20,62.05),(34,62.05),(48,62.2),(56,62.55),(61.5,63.2),(64.2,64.4),(65.8,66.3),(66.6,68.6),(66.95,71.2),(67.1,74.1)]
TOP=[(70,74.1),(75,74.1),(79,74.1)]
def outline():
    R=[(ux(x,z),z) for x,z in HATCH+TOP];uy=lambda y,z:U0+corner(z)[1]-y
    R+=[(U0,74.1),(uy(354,74),74.1),(uy(345,74),74.0),(uy(338,74),73.7),(uy(322,73),73.1),(uy(312,73),72.8)];A=np.array(ARCH_R);A=A[(A[:,0]>300)]
    for z in(72.2,70,68,66,63,60,57,54,51,48,45,42.3):R.append((uy(I(z,A[::-1,1],A[::-1,0])-1.0,z),z))
    f=lambda z:U0+corner(56)[1]-(276.5+np.sqrt(38.8**2-(z-33.5)**2))
    # below the arch piece the bumper itself forms the edge of the wheel opening
    R.append((f(42),42.2))
    for v in np.arange(41,V0+.55,-1.):
        u=f(38.)
        for _ in range(5):t,_o2=lower(v);z=bottom(u)+t*(V1-bottom(u)) if v<V1 else v;u=f(z)
        R.append((u,v))
    R+=[(u,V0+.6) for u in np.arange(int(R[-1][0])-2,0,-3.)];return Polygon(R+[(-a,b) for a,b in R[::-1]]).buffer(0)
def lines(a,b,step,extra=()):
    L=[*np.arange(a,b+1e-6,step)]
    for lo,hi,s in extra:L=[x for x in L if not lo-.35*step<x<hi+.35*step]+[*np.arange(lo,hi+1e-6,s)]
    return np.array(sorted(L))
def build_bumper():
    P=outline();P=P.difference(box(-41,0,41,55.4));S={}
    for s,sf in((1,''),(-1,'_r')):
        u,v=on(bumper,69.8*s,49.1);S[sf]=(bumper,u,v);P=P.difference(disc((u,v),1.42))
    eu,ev=on(bumper,-58.2,43.4);lid=kit.rnd(box(eu-3.9,ev-3.,eu+3.9,ev+3.),.8);P=P.difference(lid.buffer(.12))
    hz=lambda a:sm(69.5,67.5,abs(a[:,0]))*sm(60.6,61.4,a[:,1])                                                                    # 1 along the tailgate
    bev=lambda a:.3+.25*hz(a)*sm(72,63,a[:,1])-.16*np.isclose(shapely.distance(shapely.points(a),shapely.LineString(lid.exterior.coords)),.2,atol=.35)
    rim=lambda a:2.2+hz(a)*np.clip(7.2-(a[:,1]-61.6)*.5,1.5,7.2)
    vs=np.r_[np.arange(28.6,46,1.25),46.6,48.2,49.4,50.,50.35,50.7,51.2,52.1,52.9,53.3,53.6,53.9,54.3,55.2,56.6,58,59.4,60.8,62.2,np.arange(63.6,74,1.4)]
    us=lines(-146,146,1.8,((-89,-71,1.0),(71,89,1.0)));us=np.array(sorted([*us,-80.35,-79.65,79.65,80.35]))
    sheet('rear_bumper',bumper,P,'plastic',us,vs,bev,rim,seg=.75,near=.42)
    sheet('towing_eye_cover',lambda u,v:bumper(u,v,-.03),lid.buffer(-.02),'plastic',lines(eu-5,eu+5,1.3),lines(ev-4,ev+4,1.1),.16,.6)
    solidbox=[bumper(np.array([eu+a*4.4,eu+a*4.4]),np.array([ev-3.5,ev+3.5]),-.75) for a in(-1,1)];G=np.array([solidbox[0],solidbox[1]]);kit.grid('towing_eye_cover_recess',G,'black')
    C=kit.rnd(box(-COV,V0+.6,COV,57.4),4.).union(box(-COV,V0+.6,COV,40))
    for s,sf in((1,''),(-1,'_r')):
        u,v=on(cover,22.1*s,49.1);S['i'+sf]=(cover,u,v);C=C.difference(disc((u,v),1.42))
    x=[a for c in(-33.6,-11.2,11.2,33.6) for a in(c-.45,c-.2,c,c+.2,c+.45)];top=np.arange(-44.2,44.3,1.7);low=[a for a in top if min(abs(a-b) for b in x)>.6]+x;us=np.array(sorted({*top,*low}))   # close columns only where the moulded lines are
    vs=np.r_[np.arange(28.6,46,1.3),46.5,47.8,48.9,49.7,50.2,50.4,50.6,50.8,51.05,51.6,52.4,53.,53.8,54.4,54.9,55.3,55.7,56.1,56.6]
    bev=lambda a:np.where(abs(a[:,0])>COV-1.6,.95,np.where(a[:,1]>55,.55,.35))
    sheet('rear_bumper_cover',cover,C,'plastic',us,vs,bev,lambda a:np.full(len(a),3.4),seg=.7,near=.4,nr=4,keep=lambda u,v:np.where(v<51.8,np.isin(u,low),np.isin(u,top)))
    for k,(mp,u,v) in S.items():
        p,n=frame(mp,u,v);nm='parking_sensor_'+('inner' if k[0:1]=='i' else 'outer')+('_r' if k.endswith('_r') else '')
        V,F=turned([(1.5,-1.6),(1.5,-.5),(1.12,-.5),(1.12,-.42),(1.04,-.34),(.8,-.3),(.01,-.28)],p,n,36);kit.obj(nm,V,F,['black','sensor' if k[0:1]=='i' else 'plastic'],mi=[0]*36*2+[1]*36*4)
        outward(nm)
    # dark sheet behind the slot between bumper and tailgate (raised shelf narrows the dark slot)
    X=np.linspace(-66,66,34);xx=abs(X);Y=I(xx,[0,40,60,66],[368.0,367.6,366.4,365.2]);G=np.array([np.stack([X,Y,np.full(34,65.5)],1),np.stack([X,Y,np.full(34,60.8)],1)]);kit.grid('rear_bumper_gap_lining',G,'black')
    G=np.array([np.stack([X,Y+d,np.full(34,61.15)],1) for d in(-.2,8.5)]);kit.grid('rear_bumper_shelf',G,'plastic')
    outward('rear_bumper_gap_lining');b=bpy.data.objects['rear_bumper_shelf'].data
    if b.polygons[0].normal.z<0:b.flip_normals()

# ---------------------------------------------------------------- tail lamps
LAMP=[[float(a) for a in re.split(r'[ ,]+',l)] for l in '''
75.2 22.5 66.9,366.5 68.5,366.2 70.1,365.8 71.6,365.3 73.1,364.8 74.6,364.2 76.0,363.4 77.4,362.7 78.9,362.0 80.3,361.2 81.5,360.2 82.1,358.7 82.6,357.2 82.9,355.6 83.0,354.0
78.2 22.6 66.9,366.5 68.4,366.2 70.0,365.8 71.5,365.3 73.1,364.8 74.5,364.2 76.0,363.5 77.4,362.8 78.6,361.8 80.1,361.2 81.5,360.4 82.0,358.9 82.4,357.3 82.8,355.8 83.0,354.2
81.2 22.7 66.8,366.6 68.4,366.3 69.9,365.9 71.5,365.4 73.0,364.9 74.5,364.3 75.9,363.6 77.4,362.9 78.8,362.2 80.2,361.4 81.4,360.6 82.1,359.1 82.5,357.5 82.7,355.9 83.0,354.4
84.2 22.6 66.6,366.6 68.2,366.3 69.8,365.8 71.3,365.4 72.8,364.9 74.3,364.3 75.7,363.7 77.2,363.0 78.6,362.2 79.8,361.3 81.3,360.7 81.9,359.2 82.3,357.7 82.7,356.1 82.9,354.5
87.2 22.4 66.4,366.5 68.0,366.2 69.5,365.9 71.1,365.4 72.5,364.7 74.1,364.3 75.5,363.6 76.9,362.9 78.2,362.2 79.7,361.6 81.1,360.8 81.7,359.3 82.1,357.7 82.3,356.2 82.7,354.6
90.2 22.3 66.2,366.5 67.8,366.2 69.3,365.8 70.8,365.3 72.3,364.8 73.8,364.2 75.2,363.6 76.6,363.0 78.1,362.3 79.4,361.5 80.8,360.8 81.3,359.3 81.8,357.8 82.1,356.3 82.3,354.7
93.2 21.9 66.0,366.5 67.5,366.2 69.1,365.8 70.5,365.3 72.0,364.8 73.5,364.3 74.9,363.6 76.1,362.8 77.6,362.3 79.0,361.6 80.3,360.8 81.0,359.4 81.4,357.9 81.6,356.3 81.9,354.8
96.2 21.5 65.7,366.2 67.2,365.9 68.6,365.5 70.1,365.1 71.6,364.6 72.9,364.0 74.4,363.5 75.8,362.9 77.2,362.3 78.6,361.6 79.8,360.7 80.3,359.3 80.8,357.8 81.0,356.3 81.2,354.8
99.0 21.0 65.3,365.9 66.8,365.6 68.3,365.3 69.7,364.9 71.1,364.4 72.6,364.0 73.9,363.3 75.3,362.7 76.5,362.0 77.6,361.2 78.8,360.6 79.4,359.2 79.6,357.7 79.9,356.3 80.1,354.8
101.0 19.8 65.1,365.6 66.4,365.3 67.8,365.1 69.2,364.7 70.5,364.3 71.8,363.7 73.1,363.2 74.3,362.7 75.5,362.0 76.8,361.5 77.3,360.2 77.7,358.8 77.9,357.4 78.3,356.1 78.5,354.7
103.0 17.6 64.8,365.3 66.0,365.1 67.2,364.7 68.5,364.5 69.7,364.2 70.8,363.8 72.0,363.3 73.0,362.6 73.5,361.5 74.0,360.4 74.6,359.3 74.9,358.1 75.1,356.8 75.3,355.6 75.5,354.4
105.0 16.7 64.5,365.0 65.7,364.9 66.8,364.6 68.0,364.2 69.1,363.9 70.1,363.3 70.9,362.4 71.8,361.7 72.5,360.7 73.1,359.7 73.8,358.7 74.1,357.6 74.2,356.4 74.3,355.2 74.4,354.0
107.0 16.3 64.4,364.8 65.5,364.6 66.7,364.3 67.7,363.8 68.8,363.4 69.7,362.7 70.6,361.9 71.4,361.1 72.1,360.2 72.7,359.2 73.3,358.2 73.6,357.1 73.7,355.9 73.7,354.7 73.9,353.6
109.0 16.1 64.0,364.3 65.2,364.1 66.2,363.7 67.3,363.3 68.4,362.9 69.2,362.1 70.2,361.4 71.0,360.6 71.6,359.7 72.3,358.8 72.9,357.8 73.0,356.7 73.1,355.5 73.3,354.4 73.4,353.3
112.0 15.9 63.5,363.6 64.6,363.4 65.7,363.1 66.8,362.7 67.8,362.2 68.7,361.6 69.6,360.8 70.4,360.0 71.1,359.1 71.7,358.2 72.2,357.2 72.4,356.1 72.6,355.0 72.7,353.9 72.8,352.8
115.0 15.5 62.9,362.8 63.9,362.5 65.0,362.3 66.1,362.0 67.0,361.4 67.9,360.8 68.8,360.1 69.5,359.2 70.1,358.4 70.8,357.5 71.4,356.6 71.6,355.5 71.7,354.4 71.8,353.3 71.9,352.2
118.0 15.1 62.2,361.9 63.2,361.7 64.3,361.4 65.3,361.0 66.3,360.6 67.1,359.9 67.9,359.3 68.6,358.5 69.3,357.6 69.9,356.8 70.4,355.8 70.6,354.8 70.7,353.7 70.8,352.6 70.9,351.6
121.0 14.7 61.5,361.0 62.5,360.7 63.5,360.5 64.5,360.2 65.4,359.7 66.3,359.1 67.1,358.5 67.8,357.7 68.4,356.8 69.0,356.0 69.4,355.1 69.7,354.1 69.9,353.1 69.9,352.0 70.0,351.0
124.0 14.3 60.7,360.0 61.7,359.8 62.7,359.6 63.7,359.2 64.6,358.9 65.4,358.3 66.2,357.6 66.8,356.8 67.5,356.0 68.1,355.2 68.6,354.3 68.8,353.3 68.9,352.3 68.9,351.3 68.9,350.3
127.0 13.8 59.9,359.0 60.8,358.8 61.8,358.6 62.7,358.3 63.6,357.9 64.4,357.2 65.1,356.6 65.7,355.8 66.3,355.1 66.9,354.3 67.3,353.4 67.4,352.5 67.5,351.5 67.7,350.5 67.7,349.5
130.0 13.2 59.0,357.9 59.9,357.7 60.8,357.4 61.7,357.2 62.5,356.8 63.3,356.2 64.0,355.6 64.6,354.9 65.2,354.1 65.7,353.4 66.0,352.5 66.2,351.6 66.4,350.7 66.4,349.7 66.5,348.8
133.0 12.7 58.1,356.8 59.0,356.7 59.8,356.4 60.7,356.1 61.5,355.7 62.2,355.1 62.9,354.6 63.5,353.9 64.0,353.1 64.5,352.4 64.9,351.6 65.0,350.7 65.0,349.8 65.1,348.9 65.1,348.0
136.0 12.1 57.1,355.6 57.9,355.4 58.8,355.2 59.6,354.9 60.3,354.5 61.0,353.9 61.6,353.4 62.2,352.7 62.6,352.0 63.0,351.2 63.3,350.4 63.4,349.6 63.4,348.7 63.5,347.8 63.5,347.0
139.0 11.2 56.0,354.2 56.8,354.0 57.5,353.7 58.3,353.5 59.0,353.1 59.6,352.5 60.1,351.9 60.6,351.4 61.0,350.6 61.3,349.9 61.7,349.2 61.6,348.4 61.7,347.7 61.8,346.9 61.8,346.1
142.0 9.4 54.9,352.4 55.6,352.2 56.2,351.9 56.7,351.6 57.3,351.2 57.7,350.7 58.0,350.1 58.3,349.5 58.5,348.9 58.7,348.3 59.0,347.7 59.1,347.0 59.2,346.4 59.3,345.7 59.1,345.1
144.3 5.5 54.1,348.9 54.5,348.8 54.6,348.4 54.8,348.1 55.0,347.8 55.2,347.5 55.2,347.1 55.3,346.7 55.4,346.4 55.6,346.1 55.7,345.7 55.8,345.3 55.8,344.9 55.9,344.5 55.6,344.3'''.strip().splitlines()]
EDGE=[(83.0,354.,74.8),(82.8,354.4,82.6),(82.4,354.6,88.9),(81.6,354.8,93.7),(81.,354.8,96.1),(80.4,354.8,98.),(79.6,354.7,99.6),(78.9,354.7,100.4),(77.9,354.6,101.2),(76.2,354.5,102.),(74.8,354.3,103.4),(74.3,354.1,104.7),(74.,353.9,105.8),(72.4,352.6,112.8),(69.1,350.5,123.2),(65.6,348.3,131.9),(64.1,347.4,134.8),(62.5,346.5,137.7),(60.6,345.5,140.7),(58.6,345.,142.4),(56.6,344.5,143.8),(55.2,344.2,144.6)]
_Z=np.array([r[0] for r in LAMP]);_XY=np.array([r[2:] for r in LAMP]).reshape(len(LAMP),15,2);_C=_XY.min(1)-1.
_zf=np.arange(74,145.51,.5);_g=PchipInterpolator(_Z,_XY,axis=0)(np.clip(_zf,75.2,144.3));_g[_zf>144.3]+=(_zf[_zf>144.3]-144.3)[:,None,None]*np.array([-.35,-1.1])
_uf=np.linspace(0,20,57);_g=PchipInterpolator(np.linspace(0,20,15),_g,axis=1)(_uf);_g=gaussian_filter1d(gaussian_filter1d(_g,3.,axis=0,mode='nearest'),2.,axis=1,mode='nearest');
# smoothing must not move the two borders: the front one lies on the edge of the body, the inner one beside the tailgate
_e=np.array(EDGE);_e1=np.stack([I(_zf,_e[:,2],_e[:,k]) for k in(0,1)],1);_g+=(_e1-_g[:,-1])[:,None]*(np.clip((_uf-15)/5,0,1)**2)[None,:,None]
_e0=PchipInterpolator(_Z,_XY[:,0])(np.clip(_zf,75.2,144.3));_g[_zf<143]+=((_e0-_g[:,0])[:,None]*(np.clip((4-_uf)/4,0,1)**2)[None,:,None])[_zf<143]
_LI=RegularGridInterpolator((_zf,_uf),_g,bounds_error=False,fill_value=None)
_cf=gaussian_filter1d(PchipInterpolator(_Z,_C)(np.clip(_zf,75.2,144.3)),2,axis=0,mode='nearest')
def lamp(d=0.,fl=None):
    """outer surface of the tail lamp, d cm further in (towards the lamp's own middle). u 0..20 from the tailgate round to the side."""
    def m(u,v):
        u=np.asarray(u,float);v=np.asarray(v,float);q=_LI(np.stack([v,u],-1));c=np.stack([I(v,_zf,_cf[:,0]),I(v,_zf,_cf[:,1])],-1);r=np.linalg.norm(q-c,axis=-1,keepdims=True);e=d+(fl(u,v) if fl else 0.);e=np.minimum(np.asarray(e)[...,None],r*.75) if np.ndim(e) else np.minimum(e,r*.75);q=q+(c-q)/r*e
        return np.concatenate([q,v[...,None]],-1)
    return m
def build_lamps():
    LO=(55,340,100)
    def lens(n,P,m,r=.5,holes=()):
        for h in holes:P=P.difference(h)
        a,b,c,d=P.bounds;sheet(n,lamp(.04),P,m,lines(a+.5,c-.3,1.05),lines(b+.6,d-.3,1.5),.22,1.1,r=r,mirror=True,seg=.7,out=LO,near=.35)
    Q=lambda a,b:Polygon([(.2,a),(19.85,a),(19.85,b),(.2,b)]);win=kit.rnd(box(.55,116.6,11.6,126.4),1.1)
    lens('tail_lamp_indicator_lens',Q(74.9,82.25),'lamp_clear');lens('tail_lamp_lower_lens',Q(82.4,105.45),'lamp_red_deep');lens('tail_lamp_upper_lens',Q(105.95,144.35),'lamp_red_deep',1.2,[win.buffer(.07)]);lens('tail_lamp_reversing_lens',win.buffer(-.05),'lamp_clear',0)
    # closed dark case: rounded top matches tail_lamp_upper_lens (removes stray tabs at top corners)
    cp=kit.rnd(box(.08,74.7,19.92,144.22),1.15);L_c=LineString(cp.exterior.coords);e=np.array([L_c.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,144,endpoint=False)])
    G=np.array([lamp(d)(e[:,0],e[:,1]) for d in(.5,.16,.7,3.6)]);G[0]=lamp(.5)(*(e+(np.array([10,110])-e)*np.array([.022,.006])).T);kit.grid('tail_lamp_case',G,'lamp_dark',mirror=True,closeu=True)
    g=np.meshgrid(np.linspace(.4,19.6,16),np.linspace(75.0,143.6,40));B=lamp(3.5)(g[0],g[1]);kit.grid('tail_lamp_case_back',B,'lamp_dark',mirror=True,flip=True)
    def bar(z,n,m='lamp_dark'):
        u=np.linspace(0.1,19.9,24);G=np.array([lamp(d)(u,np.full(24,q)) for d,q in((3.5,z-.12),(.5,z-.12),(.5,z+.12),(3.5,z+.12))]);kit.grid(n,G,m,mirror=True,flip=True)
    bar(82.32,'tail_lamp_divider_indicator','lamp_silver');bar(105.7,'tail_lamp_divider_middle')
    def refl(n,P,d,m,per=.0,amp=.18,ax=0,nu=None,nv=None,r=.4,rim=1.2):
        """reflector with moulded ribs"""
        a,b,c,e=P.bounds;w=(lambda u,v:np.clip((np.minimum(v-b,e-v)-.45)/.75,0,1) if ax==0 else np.clip((np.minimum(u-a,c-u)-.35)/.5,0,1));f=(lambda u,v:w(u,v)*amp*np.cos(2*np.pi*(u if ax==0 else v)/per)) if per else None   # ribs run out towards a straight border
        us=lines(a+.2,c-.1,per/4 if per and ax==0 else 1.2);vs=lines(b+1.2,e-1.2,(e-b-2.4)/max(1,round((e-b-2.4)/2.6))) if per and ax==0 else lines(b+.2,e-.1,per/4 if per else 2.2);sheet(n,lamp(d,f),P,m,us,vs,.12,rim,r=r,mirror=True,seg=.5 if per else .8,out=LO,near=.1,nr=1)
    refl('tail_lamp_reflector_indicator',box(.6,75.3,13.2,81.9),1.5,'lamp_silver',1.,.2);refl('tail_lamp_reflector_indicator_side',box(13.5,75.3,19.4,81.9),1.3,'lamp_silver')
    refl('tail_lamp_reflector_brake',box(.8,83.2,12.8,93.4),1.7,'lamp_red_ribs_deep',1.,.2);refl('tail_lamp_reflector_tail',box(.8,93.9,12.8,103.4),1.7,'lamp_red_ribs_deep',1.,.2)
    refl('tail_lamp_side_reflector',box(14.2,84.2,19.2,97.),.6,'lamp_red_solid_deep')
    refl('tail_lamp_reflector_fog',box(.8,107.,12.2,115.6),1.7,'lamp_red_ribs_deep',1.,.2)
    refl('tail_lamp_reflector_reversing',win.buffer(-.15),1.4,'lamp_silver',.7,.10,rim=1.5)
    refl('tail_lamp_reflector_upper',box(6.2,128.2,12.2,141.),1.7,'lamp_red_ribs_deep',.9,.13,1)

# ---------------------------------------------------------------- tow bar
def build_towbar():
    path=smooth([(3.2,364,33.6),(3.,373,32.6),(2.7,383,31.3),(2.5,391,30.6),(2.3,396.6,31.0),(1.95,400.6,33.2),(1.75,402.0,36.1),(1.7,402.1,38.2)],7);s=np.linspace(0,1,len(path));R=I(s,[0,.72,.88,1],[1.85,1.85,1.6,1.4])
    solid('tow_bar_neck',[sweep(path,R,R,up=(1,0,0),n=24)],'cast_iron',60)
    a=np.radians(np.linspace(-56,78,16));solid('tow_bar_ball',[turned([(.01,-2.6),(1.42,-2.55),(1.42,-2.07)]+[(2.5*np.cos(t),2.5*np.sin(t)) for t in a]+[(.01,2.5*np.sin(a[-1]))],(1.7,402.1,39.3),(0,0,1),36)],'cast_iron',40)
    ck=kit.rnd(Polygon([(360.5,42.5),(366.8,42.5),(367.6,35.4),(377,33.6),(383.6,34.2),(384.4,33),(384.4,29.6),(382.5,29.2),(368,29.4),(360.5,32)]),.7).difference(disc((382.4,31.4),.75,20))
    solid('tow_bar_cheek_left',[slab(ck,(4.95,0,0),(0,1,0),(0,0,1),.6)],'cast_iron');solid('tow_bar_cheek_right',[slab(ck,(-.1,0,0),(0,1,0),(0,0,1),.6)],'cast_iron')
    solid('tow_bar_cross_beam',[sweep([(x,363.6,39.5) for x in(-47,47)],3.,3.,up=(0,0,1),n=32,p=7)],'cast_iron')
    for i,(y,z) in enumerate(((374.3,31.7),(369.2,31.6))):solid(f'tow_bar_bolt_{i+1}',[hexa((5.5,y,z),(1,0,0))],'steel')
    br=kit.rnd(box(377.4,33.0,384.,38.0),.7).difference(disc((380.4,35.4),.6,16));solid('socket_bracket',[slab(br,(-.35,0,0),(0,1,0),(0,0,1),.5)],'cast_iron');solid('socket_bracket_bolt',[hexa((.1,380.4,35.4),(1,0,0),1.3,.8)],'steel')
    # socket on its holding plate, turned 15 degrees and leaning back 25 degrees
    a=np.radians(25);n=np.array([0,np.cos(a),np.sin(a)]);w=np.radians(15);h=np.array([1,0,0]);u=-np.cross(n,h);ex=np.sin(w)*u-np.cos(w)*h;ey=np.cos(w)*u+np.sin(w)*h;c=np.array([-5.5,389.9,33.6])-n*4.6
    pl=kit.rnd(Polygon([(-3.7,7.8),(4.1,7.8),(4.1,-1),(3.2,-3.4),(0,-4.1),(-3.2,-3.4),(-4.1,-1)]),.9).difference(disc((3.2,5.),.4,14))
    solid('socket_plate',[slab(pl,c-n*.3,ex,ey,.3,.08)],'steel');solid('socket_plate_label',[slab(kit.rnd(box(-3.2,4.1,2.4,7.2),.2),c+n*.0,ex,ey,.05,.02)],'label')
    solid('socket_13_pin',[turned([(3.1,-1.8),(3.1,0),(3.6,.0),(3.6,.9),(3.3,1.),(3.3,4.0),(3.0,4.1),(.01,4.1)],c,n,40)],'plastic');lid=[turned([(3.55,4.12),(3.7,4.3),(3.7,4.75),(3.45,5.0),(2.4,5.05),(2.2,4.85),(.01,4.85)],c,n,40),sweep([c+n*4.4+ey*3.5+ex*d for d in(-1.1,1.1)],.55,.55,up=n,n=14)]
    solid('socket_lid',lid,'plastic')
    solid('socket_cable',[sweep(smooth([(12.5,357,33.5),(10.5,363.2,30.8),(6,368.3,27.6),(1.5,372,26.6),(-2.6,376.6,27.2),(-4.9,381,29.2),tuple(c-n*1.2)],7),1.15,1.15,up=(0,0,1),n=16)],'black',60)
    for o in('tow_bar_neck','tow_bar_ball','tow_bar_cross_beam','socket_13_pin','socket_lid','socket_cable'):outward(o)

# ---------------------------------------------------------------- rear wiper, badges, handle
def glass(x,z):return I(abs(np.asarray(x,float)),[0,20,40,55,62],[368.4,368.35,367.3,366.2,365.5])-np.clip(np.asarray(z,float)-103,0,40)*.17
def tail(x,z=80):
    zz=np.asarray(z,float);dy=1.6*sm(96.,62.,zz)   # matches lower-tailgate rearward shift in rear_extras.py
    return dy+np.clip(zz-65,0,5)*.09*(zz<74)+I(abs(np.asarray(x,float)),[0,20,40,50,60,64],[368.9,368.9,368.35,367.75,366.9,366.55])
def build_wiper():
    g=lambda x,z,d:(x+I(x,[-37,-4],[0,1.6]),float(glass(x,z))+d,z+.8)
    solid('wiper_rear_pivot',[turned([(1.9,-.6),(1.9,.35),(1.6,.6),(1.05,.7),(1.05,1.6),(.01,1.6)],g(-1.2,102.4,0),(0,1,.08),32)],'black')
    solid('wiper_rear_arm_head',[sweep(smooth([g(-.9,101.3,1.3),g(-1.3,102.6,1.75),g(-2.4,104.4,2.),g(-3.7,105.7,2.05),g(-5.4,106.2,2.0)],6),I(np.linspace(0,1,25),[0,.12,.5,.85,1],[1.0,1.75,1.9,1.45,1.15]),I(np.linspace(0,1,25),[0,.15,1],[.35,.8,.75]),up=(0,1,0),n=20,p=3.2)],'black',50)
    solid('wiper_rear_nut',[turned([(.95,0),(.95,.25),(.8,.5),(.45,.68),(.01,.72)],g(-1.2,102.4,2.45),(0,1,.08),24)],'steel',50)
    solid('wiper_rear_arm',[sweep([g(-4.9,106.25,2.0),g(-12,105.9,2.1),g(-20,105.4,2.05),g(-29.5,104.6,1.9)],[1.2,1.15,1.05,.85],[.68,.62,.55,.45],up=(0,1,0),n=16,p=3.5),sweep([g(-29,104.65,1.75),g(-34,104.1,1.6),g(-37.5,103.6,1.35)],[.55,.5,.4],.18,up=(0,1,0),n=10,p=4)],'black',50)
    z=lambda x:I(-x,[6,44],[104.2,101.7]);X=np.linspace(-6,-44,20);f=I(np.linspace(0,1,20),[0,.06,.5,.94,1],[.35,.55,.6,.45,.25])
    solid('wiper_rear_blade',[sweep([g(x,z(x),.95) for x in X],f*.75,.32,up=(0,1,0),n=12,p=3),sweep([g(x,z(x),.36) for x in X],.10,.32,up=(0,1,0),n=8,p=4),sweep([g(-24.6,z(-24.6),1.25),g(-28.4,z(-28.4),1.25)],.6,.55,up=(0,1,0),n=12,p=4)],'black',50)
    for o in('wiper_rear_pivot','wiper_rear_arm_head','wiper_rear_nut','wiper_rear_arm','wiper_rear_blade'):outward(o)
def text(name,t,x0,x1,z0,z1,h,m,shear=0.,face=None,bold=0.):
    """plain raised letters on the tailgate, read from behind the car: x0 is the reader's left (car's left)"""
    u=bpy.data.curves.new('t','FONT');u.body=t;u.resolution_u=6;u.offset=bold;o=bpy.data.objects.new('t',u);kit.coll().objects.link(o);bpy.context.view_layer.update();me=o.to_mesh();P=np.array([v.co for v in me.vertices]);F=[tuple(f.vertices) for f in me.polygons];o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
    a,b=P.min(0),P.max(0);q=(P-a)/np.where(b-a>0,b-a,1);z=z0+q[:,1]*(z1-z0);x=x0+(x1-x0)*q[:,0]-shear*(z-z0);y=tail(x,z);n=len(P);V=[*np.stack([x,y+h,z],1),*np.stack([x,y-.3,z],1)];E={(g[i],g[(i+1)%len(g)]) for g in F for i in range(len(g))}
    G=[*F]+[(c,a_,a_+n,c+n) for a_,c in E if (c,a_) not in E];o=kit.obj(name,V,G,m);o.data.set_sharp_from_angle(angle=np.radians(30));s=np.sign(sum(p.normal.y*p.area for p in o.data.polygons if abs(p.normal.y)>.8))
    if s<0:o.data.flip_normals()
def build_badges():
    text('badge_volvo','VOLVO',61.8,46.7,80.1,82.4,.25,'chrome',bold=.02);text('badge_xc70','XC70',-46.,-61.9,79.4,82.5,.25,'chrome');text('badge_d5_awd','D5 AWD',-47.6,-60.6,75.5,77.5,.25,'chrome')
    text('lettering_cross_country','CROSS COUNTRY',35,-35,64.6,69.4,.2,'paint')
    # under the lip of the number plate recess
    solid('boot_handle',[sweep([(x,366.6,91.25) for x in(-9.5,9.5)],1.5,.42,up=(0,0,1),n=20,p=5)],'plastic');solid('plate_lamp',[sweep([(x,366.6,91.35) for x in(13,18)],1.0,.32,up=(0,0,1),n=20,p=5)],'clear',mirror=True)
    for o in('boot_handle','plate_lamp'):outward(o)
def build():
    build_bumper();build_lamps();build_towbar();build_wiper();build_badges()
