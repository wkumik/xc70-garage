"""Inside of the headlamp, seen through the glass: bezel, main and dipped beam reflectors, burner, main beam bulb, indicator.
SOURCES  headlamp_points (rims, burner, bulb cap and indicator bowl triangulated in the owner's photos, 0.1 to 0.6 cm).
SEEN     DSC03635, 3638, 3641, 3385, 3694: dark bezel falling smoothly from the glass edge to the reflector rims; round main beam
         bowl with a fluted band and a dark round cap over the bulb; dipped beam reflector with flat top and bottom, a round bulge
         above and below the burner, upright facets in the upper half, a fluted strip on its inner edge; burner with a round shield;
         amber bulb in a chrome bowl cut off straight on the inner side, with a flat pocket outwards. No projector lens.
ESTIMATES depth and curve of the reflectors (parabolas through the measured rim and burner), number and depth of facets, everything
         behind the shield and the bulb cap.
LEFT OUT position lamp bulb (place not visible), cables, reflector pivots."""
import numpy as np,kit,shapely
from shapely.geometry import Polygon,Point,box
from scipy.interpolate import RBFInterpolator
from areas.haldex import put,tri,fix,prism,rev,ring,cyl,sweep,spline,unit,X,Y,Z
from lib import headlamp_points as P
NAME='headlamp';SPEC='lights/headlamp_inner';ORIGIN='car zero; left lamp where it is fitted'
kit.MAT.setdefault('bezel',((.055,.058,.065),.25,.33,1))
kit.MAT.setdefault('mirror',((.90,.91,.92),1,.09,1))
kit.MAT.setdefault('quartz',((.9,.93,.95),0,.03,.25))
H,L=P.HIGH,P.LOW
hi=Point(H[0],H[2]).buffer(P.HIGH_R,quad_segs=16)
CUT=[None,51.7,54.,56.2,61.4,63.6,None];ROWS=44
def low_grid():
    """x,z of the dipped beam reflector: columns along the facets; flat top and bottom, bowed sides, bulge over and under the burner"""
    (x0,x1),(z0,z1)=P.LOW_X,P.LOW_Z;v=np.linspace(0,1,ROWS+1);X_=[];Z_=[];K=[];T=[]
    def half(x):d=abs(x-L[0]);return np.sqrt(P.LOW_R**2-d*d) if d<3.45 else 0
    n=[4,6,6,12,6,7]
    for k in range(6):
        for i in range(n[k]+(k==5)):
            t=i/n[k];q=CUT[k]+t*(CUT[k+1]-CUT[k]) if 0<k<5 else None;b,tp=(max(62.45,min(z0,L[2]-half(q))),max(z1,L[2]+half(q))) if q else (z0,z1);z=b+(tp-b)*v;w=(z-z0)/(z1-z0)
            if k==0:e=x0+1.5*(1-np.sin(np.pi*(.12+.80*w)));x=e+t*(CUT[1]-e)
            elif k==5:e=x1-1.3*(1-np.sin(np.pi*(.12+.80*w)));x=CUT[5]+t*(e-CUT[5])
            else:x=np.full(ROWS+1,q)
            X_.append(x);Z_.append(z);K.append(k);T.append(t)
    return np.array(X_),np.array(Z_),np.array(K),np.array(T)
def rim_index(n,m):return [i*m for i in range(n)]+[(n-1)*m+j for j in range(1,m)]+[i*m+m-1 for i in range(n-2,-1,-1)]+[j for j in range(m-2,0,-1)]
GX,GZ,GK,GT=low_grid();RIM=rim_index(*GX.shape);lo=Polygon(np.c_[GX.ravel(),GZ.ravel()][RIM])
bowl=Point(74.1,67.2).buffer(4.95,quad_segs=18).intersection(box(72.2,62.95,99,99)).buffer(-.25).buffer(.25,quad_segs=4)
pocket=box(77.9,65.35,81.6,68.15).buffer(-.25).buffer(.25,quad_segs=4)
ind=bowl.union(pocket)
IND_D=2.1
def ring_pts(p,s=.45):return np.array(shapely.segmentize(p,s).exterior.coords)[:-1]
def ind_y(x,z):return P.lens_y(x,z)+IND_D
def bezel():
    R=P.RING;c=np.array((63.,67.8));q=Polygon(R[:,[0,2]]).buffer(-.22);E=ring_pts(q,1.);h,l,d=ring_pts(hi,.4),ring_pts(lo,.6),ring_pts(ind,.4)
    B=[(E,P.lens_y(E[:,0],E[:,1])+1.3),(h,P.rim_y(h[:,0],h[:,1],H)),(l,P.rim_y(l[:,0],l[:,1])),(d,ind_y(d[:,0],d[:,1]))]
    f=RBFInterpolator(np.concatenate([b[0] for b in B])[::2],np.concatenate([b[1] for b in B])[::2],kernel='thin_plate_spline',smoothing=.02)
    p,F=tri(Polygon(E,[h,l,d]),.8);y=f(p);known=np.concatenate([b[0] for b in B]);ky=np.concatenate([b[1] for b in B])
    k=((p[:,None]-known[None])**2).sum(-1);j=k.argmin(1);on=k.min(1)<1e-6;y[on]=ky[j[on]];y=np.maximum(y,P.lens_y(p[:,0],p[:,1])+.55)
    V=np.c_[p[:,0],y,p[:,1]];V,F=P.weld(V,F)                      # (x,z) turning left shows forwards: -y
    return P.thick(V,F,.22)
def bowlmesh(loop,ys,yf,th=.14):
    """wall from the rim ys straight back to the reflector's edge; returns the band of faces, seen from inside"""
    n=len(loop);a=np.c_[loop[:,0],ys,loop[:,1]];b=np.c_[loop[:,0],yf,loop[:,1]];return np.r_[a,b],[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
def join(*M):
    V=[];F=[]
    for v,f in M:k=len(V);V+=list(v);F+=[tuple(i+k for i in q) for q in f]
    return P.weld(V,F)
def high():
    r=P.HIGH_R-.03;n=128;c=H;tilt=lambda x:P.SLOPE*(x-c[0]);t=np.arange(n)/n*2*np.pi;V=[];rows=[]
    def row(rad,y,fl=0,sl=0):
        q=rad+fl*(np.arange(n)%2);V.extend(np.c_[c[0]+q*np.cos(t),y+sl*P.SLOPE*q*np.cos(t),c[2]+q*np.sin(t)])
    prof=[(r,c[1],0,1),(r-.12,c[1]+.3,0,1),(r-.42,c[1]+.75,.16,.8),(r-.62,c[1]+1.35,.16,.55),(r-.70,c[1]+1.5,0,.45)]
    R0=r-.70;y0=c[1]+1.5
    for s in np.linspace(.93,.36,10):prof.append((R0*s,y0+(1-s*s)*5.0,0,.45*s*s))
    for p in prof:row(*p)
    m=len(prof);F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m-1) for j in range(n)];return P.thick(np.array(V),F,.13)
def low():
    """upright facets, each bulged a little, fluted strip on the inner edge, flat walls out to the rim"""
    n,m=GX.shape;k,t=GK[:,None],GT[:,None];up=np.clip((GZ-66.4)/1.4,0,1);up=up*up*(3-2*up)
    y=P.BURNER_BASE-np.where(GX<L[0],(GX-L[0])**2/8,(GX-L[0])**2/10.5)-(GZ-L[2])**2/9
    y=y-np.where((k==3)|(k==0),0,.34)*4*t*(1-t)*up-(k==0)*.13*(np.arange(m)[None]%2)
    V=np.c_[GX.ravel(),y.ravel(),GZ.ravel()];F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)]
    r=RIM;q=len(r);W=V[r].copy();W[:,1]=np.minimum(P.rim_y(W[:,0],W[:,2]),W[:,1]-.05);k=len(V)
    return P.thick(np.r_[V,W],F+[(r[i],k+i,k+(i+1)%q,r[(i+1)%q]) for i in range(q)],.13)
def indicator():
    d=unit(P.IND_FRONT-P.IND_AXIS);c0=P.IND_AXIS+d*1.9;b=ring_pts(bowl.buffer(-.03),.4);R=np.c_[b[:,0],ind_y(b[:,0],b[:,1]),b[:,1]];n=len(R);v=R-c0;a=v@d;q=v-a[:,None]*d;m=np.linalg.norm(q,axis=1);V=[];K=12
    for i in range(K+1):
        h=(1-i/K)**2;s=np.sqrt(h);r=1.25/m;V.extend(c0+q*(r+(1-r)*s)[:,None]+(a*h)[:,None]*d)
    F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(K) for j in range(n)];bo=P.thick(np.array(V),F,.13)
    g=pocket.difference(bowl.buffer(.1)).buffer(-.03);l=ring_pts(g,.4);ys=ind_y(l[:,0],l[:,1]);p,f=tri(Polygon(l),.5);k=((p[:,None]-l[None])**2).sum(-1).argmin(1)
    po=join((np.c_[p[:,0],ind_y(p[:,0],p[:,1])+1.3,p[:,1]],f),bowlmesh(l,ys,ys+1.3));po=P.thick(*po,.1)
    return [bo,po],d
def build():
    o=[put('headlamp',[bezel()],'bezel',ang=50),put('headlamp_high_reflector',[high()],'mirror',ang=35),put('headlamp_low_reflector',[low()],'mirror',ang=28)]
    c=np.array((L[0],0,L[2]));f=-Y;T=-P.BURNER;b=-P.BURNER_BASE                    # distances along -y
    o.append(put('headlamp_low_ring',[ring(1.95,.95,b-.9,b+.45,c,f,40,.12),ring(.86,.74,T-1.5,T,c,f,36,.04),
        sweep([c+f*(b+.3)-Z*1.05,c+f*(b+1.6)-Z*1.05,c+f*(T-1.2)-Z*.82],.09,8)],'chrome'))
    o.append(put('headlamp_low_bulb',[rev([(.42,b-1.6),(.45,b+1.2),(.33,b+1.9),(.45,b+2.6),(.46,b+3.2),(.34,b+3.8),(.24,b+4.6),(.2,T-.5)],c,f,24),(*ring(.94,.40,b-1.8,b+.1,c,f,30,.08),1),(*cyl(.5,T-.62,T-.42,c,f,24,.04),1)],['quartz','black']))
    h=np.array((H[0]+1.,0,H[2]));t=-P.HIGH_TIP
    o.append(put('headlamp_high_bulb',[rev([(0,t),(.7,t-.03),(1.1,t-.14),(1.28,t-.36),(1.3,t-.62),(1.3,t-1.2),(1.2,t-1.2),(1.2,t-.7),(.9,t-.4),(0,t-.3)][::-1],h,f,36),
        (*rev([(.55,t-4.6),(.6,t-1.6),(.45,t-.95),(0,t-.8)],h-X*.0,f,20),1),(*ring(1.12,.5,t-5.2,t-4.3,h,f,28,.08),0),
        *[(*sweep([h+f*(t-4.4)+X*s*.95,h+f*(t-1.1)+X*s*1.22],.07,8),0) for s in(-1,1)]],['bezel','quartz']))
    I,d=indicator();o.append(put('turn_signal_reflector',I,'mirror',ang=40));a=P.IND_AXIS
    o.append(put('turn_signal_bulb',[rev([(.75,1.2),(.78,2.4),(1.02,3.2),(1.2,4.1),(1.1,5.),(.75,5.65),(.3,5.9),(0,5.93)],a,d,28)],'amber'))
    return [P.seal(q) for q in o]
