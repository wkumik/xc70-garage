"""Light alloy wheels, bolts, centre caps and brakes. The tyres and their lettering come from xc.tyre and stay.

Sources (owner's photos): DSC03621, 3628 front left; 3600 rear left; 3719 front right; 3740 rear right. The camera position was worked out for
the first four from the rim edge and the five bolts (108 mm circle); outlines were read off the straightened pictures and averaged over the six
spokes. Disc diameters: measurements.txt.
Read from the photos: 6 Y-shaped spokes = 12 tips, 6 narrow and 6 wide windows, 5 bolts, one bolt in line with a narrow window, valve 90 degrees
clockwise from that bolt on BOTH sides of the car (so the right wheel is the left one turned round, not mirrored), cap 6.4 cm across,
rim edge radius 21.9, bolt face about 1.1 behind the rim edge, caliper towards the front of the car and a little up on both axles.
Estimates: depth of the spokes (about 3.7) and their back, the barrel inside, hub face 4.3 outside the wheel centre, disc thickness and offset,
bell, caliper, carrier, pads, shield, bolt shanks, valve length, turn of the rear right wheel and cap. Caliper and carrier are plain: too dark to see."""
import bpy,numpy as np,shapely
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon
import kit
kit.MAT.setdefault('alloy',((.27,.262,.258),.75,.36,1))
kit.MAT.setdefault('cast',((.075,.06,.052),.3,.7,1))
kit.MAT.setdefault('disc',((.16,.145,.135),.8,.42,1))
kit.MAT.setdefault('caliper',((.022,.022,.024),.2,.6,1))
AX=(('front',0,80.5),('rear',276.3,77.4));Z0=33.
#        wheel: angle of the bolt that lines up with a narrow window, angle of the writing on the cap (seen from outside, anticlockwise from the right)
TURN={'front':(224.4,-23),'rear':(59.2,221),'front_r':(51.5,27),'rear_r':(5,62)}   # rear right by eye
REPLACES=[f'wheel_{a}_{p}{s}' for a in('front','rear') for s in('','_r') for p in ['spokes','rim','cap','cap_badge']+[f'{q}_{k}' for q in('recess','bolt') for k in range(1,6)]]+[f'brake_disc_{a}{s}' for a in('front','rear') for s in('','_r')]
# --- windows, half of each: (degrees from the middle, radius) on the front face and the matching point at the back
WIDE=([(0,8.),(4,8.05),(7.5,8.5),(9.5,9.2),(11.3,10.1),(13,11.3),(14.6,12.8),(15.5,14.2),(16,16),(16.1,18),(15.8,19.1),(14.6,19.55),(11,19.65),(5.5,19.65),(0,19.65)],
      [(0,9.5),(4,9.6),(7,10),(8.6,10.5),(9.8,11.2),(10.8,12.2),(11.6,13.3),(12.2,14.3),(12.6,15.4),(12.6,16.3),(12,16.9),(10.5,17.2),(8,17.25),(4,17.25),(0,17.25)])
SLIM=([(0,11.2),(1.6,11.35),(3.2,11.8),(4.6,12.5),(5.8,13.4),(7,14.8),(7.9,16.4),(8.7,18),(9.1,19),(8.6,19.5),(7,19.65),(3.5,19.65),(0,19.65)],
      [(0,13.2),(1.2,13.3),(2.3,13.6),(3.2,14.1),(4,14.7),(4.8,15.5),(5.3,16.2),(5.5,16.7),(5.3,17),(4.7,17.2),(3.6,17.25),(1.8,17.25),(0,17.25)])
FACE=([0,3.3,4.2,5.12,5.3,7,9,12,15.5,18.5,20,21],[9.42,9.38,9.22,8.93,8.82,8.8,8.86,9.08,9.44,9.74,9.83,9.85])
BACK=([0,7.4,8.4,10,13,17.9],[4.3,4.3,4.6,5.5,5.95,6.05])
from scipy.interpolate import PchipInterpolator
_f=PchipInterpolator(*FACE);_b=PchipInterpolator(*BACK)
face=lambda p:_f(np.minimum(np.hypot(p[:,0],p[:,1]),21));back=lambda p:_b(np.minimum(np.hypot(p[:,0],p[:,1]),17.9))
def xy(L):a=np.radians([p[0] for p in L]);r=np.array([p[1] for p in L]);return np.stack([r*np.sin(a),r*np.cos(a)],1)
def loop(half,ref):
    """closed smooth outline from one half, mirrored; anticlockwise round the window whose middle is up"""
    m=len(half);one={i for i in range(m-1) if min(ref[i][1],ref[i+1][1])>19.4 or min(ref[i][1],ref[i+1][1])>14 and max(ref[i][1],ref[i+1][1])<=18};one|={2*m-3-i for i in one}   # nearly straight stretches need no point in between
    p=xy(half);p=np.r_[p,(p*[-1,1])[-2:0:-1]];n=len(p);o=[]
    for i in range(n):
        a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        for t in((0,) if i in one else(0,.5)):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def turn(p,deg):a=np.radians(deg);c,s=np.cos(a),np.sin(a);return p@np.array([[c,s],[-s,c]])
def ring(r,n,c=(0,0),a0=0.):t=a0+np.arange(n)/n*2*np.pi;return np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t)],1)
def inset(p,d):
    """move a closed outline towards its inside"""
    t=np.roll(p,-1,0)-np.roll(p,1,0);n=np.stack([-t[:,1],t[:,0]],1);n/=np.linalg.norm(n,axis=1,keepdims=True);return p+n*d*np.sign(.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]))
class Mesh:
    def __init__(s):s.V=[];s.F=[];s.M=[];s.N={}
    def add(s,P):k=len(s.V);s.V+=[tuple(p) for p in P];return np.arange(k,k+len(P))
    def strip(s,A,B,m=0):
        n=len(A)
        for i in range(n):s.F.append((A[i],A[(i+1)%n],B[(i+1)%n],B[i]));s.M.append(m)
    def fill(s,outer,holes,h,sign,extra,m=0):
        """flat-ish skin between loops of existing points, height from h; sign +1 looks outwards"""
        ids=np.concatenate([outer]+holes);P=np.array(s.V)[ids][:,1:];E=[];k=0;L=[]
        for g in [outer]+holes:E+=[(k+i,k+(i+1)%len(g)) for i in range(len(g))];L.append(P[k:k+len(g)]);k+=len(g)
        A=Polygon(L[0],L[1:]);g=shapely.contains_xy(A.buffer(-.28),extra[:,0],extra[:,1]);X=extra[g];new=s.add(np.c_[h(X),X]);ids=np.r_[ids,new];P=np.r_[P,X]
        vv,_,ff,ov,_,_=delaunay_2d_cdt([Vector(p) for p in P],E,[],0,1e-6);assert len(vv)==len(P),(len(vv),len(P))
        o=[q[0] for q in ov];Q=np.array([tuple(v) for v in vv])
        for f in ff:
            c=Q[list(f)].mean(0)
            if A.contains(shapely.Point(c)):
                a,b,d=Q[list(f)];ccw=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])>0;t=tuple(ids[o[i]] for i in f);s.F.append(t if ccw==(sign>0) else t[::-1]);s.M.append(m)
        e=.03;gx=(h(P+[e,0])-h(P-[e,0]))/(2*e);gy=(h(P+[0,e])-h(P-[0,e]))/(2*e);n=np.stack([np.ones(len(P)),-gx,-gy],1)*sign;n/=np.linalg.norm(n,axis=1,keepdims=True)
        for i,v in zip(ids,n):s.N[int(i)]=v
    def out(s):
        V=np.array(s.V);N=np.zeros_like(V)
        for f in s.F:
            q=V[list(f)];n=np.cross(q[2]-q[0],q[-1]-q[1] if len(f)==4 else q[2]-q[1])
            for i in f:N[i]+=n
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        for i,n in s.N.items():N[i]=n
        return V,s.F,N,s.M
_C={}
def wheel():
    """rim and spokes in one closed skin; x = outwards from the middle of the wheel, bolt number 1 and a narrow window at the top"""
    if 'w' in _C:return _C['w']
    M=Mesh();n=120;f0=[];b0=[]
    def lift(p,h):return np.c_[h,p]
    for k in range(12):
        fr,bk=(SLIM if k%2==0 else WIDE);A=turn(loop(fr,fr),30*k);B=turn(loop(bk,fr),30*k);fa=face(A);bb=back(B)
        L=[M.add(lift(A,fa))]
        for d,w in((.05,.09),(.17,.20)):q=inset(A,w);L.append(M.add(lift(q,face(A)-d)))
        q0=inset(A,.27);h0=face(A)-.36
        for t in(0,.48):e=t+.16*np.sin(np.pi*t);L.append(M.add(lift(q0+(B-q0)*e,h0+(bb+.12-h0)*t)))
        L+=[M.add(lift(B,bb+.12)),M.add(lift(inset(B,-.12),back(inset(B,-.12))))]
        for a,b in zip(L,L[1:]):M.strip(a,b)
        f0.append(L[0]);b0.append(L[-1])
    # centre bore and bolt seats
    for c,r0,sk in [((0,0),3.27,44)]+[((5.4*np.cos(a),5.4*np.sin(a)),1.52,28) for a in np.pi/2+np.arange(5)*2*np.pi/5]:
        p=ring(r0+.13,sk,c);L=[M.add(lift(p,face(p)))];q=ring(r0+.04,sk,c);L.append(M.add(lift(q,face(p)-.04)));q=ring(r0,sk,c);L.append(M.add(lift(q,face(p)-.14)))
        for r,x in ([(r0,4.4)] if sk==44 else [(1.45,6.95),(.76,6.95),(.76,4.4)]):L.append(M.add(lift(ring(r,sk,c),np.full(sk,x))))
        e=ring(L and (r0 if sk==44 else .76)+.1,sk,c);L.append(M.add(lift(e,back(e))))
        for i,(a,b) in enumerate(zip(L,L[1:])):M.strip(a,b,1 if sk!=44 and i>1 else 0)
        f0.append(L[0]);b0.append(L[-1])
    prof=[(21.05,9.86),(21.13,9.90),(21.2,10.0),(21.33,10.09),(21.5,10.12),(21.68,10.07),(21.8,9.94),(21.84,9.8),(21.74,9.73),(21.4,9.52),(20.56,8.97)];hid=[(20.3,7.),(18.9,4.6),(18.7,-4.5),(20.3,-7.),(20.56,-8.97),(21.4,-9.52),(21.8,-9.88),(21.5,-10.1),(21.1,-9.95),(18.6,-5),(18.1,4.6)]
    R=[M.add(np.c_[np.full(n,x),ring(r,n)]) for r,x in prof];n2=n//2;H=[M.add(np.c_[np.full(n2,x),ring(r,n2)]) for r,x in hid];o=ring(20.9,n);O=M.add(np.c_[face(o),o]);i=ring(17.85,n2);I=M.add(np.c_[back(i),i])
    for C in([O]+R,H+[I]):
        for a,b in zip(C,C[1:]):M.strip(b,a)
    A,B=R[-1],H[0]
    for i in range(n2):j=(i+1)%n2;a,b,c=A[2*i],A[2*i+1],A[2*j];M.F+=[(B[i],b,a),(B[i],B[j],b),(B[j],c,b)];M.M+=[0]*3
    ex=np.concatenate([ring(r,m,a0=.013*j) for j,(r,m) in enumerate(((4.2,36),(4.7,44),(5.1,50),(5.31,50),(6.1,30),(7.3,30),(8.8,30),(10.4,36),(12.5,40),(15,42),(17.5,48),(20.25,60)))])
    M.fill(O,f0,face,1,ex);M.fill(I,b0,back,-1,np.concatenate([ring(r,m,a0=.013*j) for j,(r,m) in enumerate(((7.4,30),(8.6,30),(10.3,30)))]))
    _C['w']=M.out();return _C['w']
def turned(prof,n,close=True):
    """closed or open turned part, normals away from the metal when the profile runs outwards from the front; returns V,F"""
    V,F=kit.lathe(prof,(0,0,0),n=n);return np.array(V),F
def solid(prof,n):
    """turned part from the front to the back, both ends closed"""
    V,F=turned(prof,n);k=len(V)-n;return V,[f[::-1] for f in F]+[tuple(range(n)),tuple(range(k,k+n))[::-1]]
def place(name,V,F,m,ax,y0,x0,phi,s,N=None,mi=None):
    a=np.radians(phi);c,d=np.cos(a),np.sin(a);R=np.array([[1,0,0],[0,c,-d],[0,d,c]]);S=np.array([-1,-1,1]) if s else np.ones(3)
    o=kit.obj(name+s,(np.asarray(V)@R.T)*S+[-x0 if s else x0,y0,Z0],F,m,None if N is None else (np.asarray(N)@R.T)*S,mi)
    if N is None:o.data.set_sharp_from_angle(angle=.6)
    return o
def bolt():
    """19 mm hexagon with rounded top, collar and shank"""
    t=np.radians(np.arange(24)*15.);k=np.cos(np.pi/6)/np.cos((t+np.pi/6)%(np.pi/3)-np.pi/6);hx=1.09*k/k.max()
    h=lambda r,x:list(np.broadcast_arrays(x,r*np.cos(t),r*np.sin(t)));L=[h(.5,8.66),h(.86,8.58),h(hx,8.58-(hx-.86)*.7),h(hx,7.35),h(1.22,7.3),h(1.22,6.98),h(.6,6.98),h(.6,4.4)]   # the chamfer is a cone, so it meets the flats in arcs
    M=Mesh();I=[M.add(np.stack(q,1)) for q in L]
    for a,b in zip(I,I[1:]):M.strip(b,a)
    M.F+=[tuple(I[0]),tuple(I[-1][::-1])];return M.V,M.F
def flat(P,x0,x1,fine=0):
    """slab of a shapely shape in the wheel plane between x0 (back) and x1 (front)"""
    V=[];F=[]
    for g in getattr(P,'geoms',[P]):
        if g.area<1e-4:continue
        if fine:g=g.segmentize(fine)
        ix={};T=[]
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            c=[tuple(np.round(q,5)) for q in t.exterior.coords[:3]];c=c if t.exterior.is_ccw else c[::-1];T.append([ix.setdefault(q,len(ix)) for q in c])
        k=len(V);n=len(ix);V+=[(x1(np.hypot(*q)) if callable(x1) else x1,*q) for q in ix]+[(x0(np.hypot(*q)) if callable(x0) else x0,*q) for q in ix];E={(t[i],t[(i+1)%3]) for t in T for i in range(3)}
        F+=[tuple(k+i for i in t) for t in T]+([] if fine else [tuple(k+n+i for i in t[::-1]) for t in T])+[(k+b,k+a,k+n+a,k+n+b) for a,b in E if (b,a) not in E]
    return np.array(V),F
capx=lambda r:9.50-.012*r*r
def cap():
    r=[.8,1.8,2.85,3.05,3.17,3.2,3.2];x=[capx(q) for q in r[:3]]+[9.36,9.27,9.15,8.2];return solid(list(zip(r,x)),48)
def badge():
    """two half moons with a double line and the name between them"""
    if 'b' in _C:return _C['b']
    d=Polygon(ring(2.68,56));A=[]
    for s in(1,-1):
        g=d.intersection(shapely.box(-3,.62,3,3) if s>0 else shapely.box(-3,-3,3,-.62));A+=[g.difference(g.buffer(-.11,join_style=2)),g.buffer(-.21,join_style=2).difference(g.buffer(-.28,join_style=2))]
    V,F=flat(shapely.union_all(A),lambda r:capx(r)-.03,lambda r:capx(r)+.025,.6)
    u=bpy.data.curves.new('t','FONT');u.body='VOLVO';u.align_x='CENTER';u.resolution_u=5;u.offset=.035;o=bpy.data.objects.new('t',u);kit.coll().objects.link(o);bpy.context.view_layer.update()
    me=o.to_mesh();P=np.array([v.co for v in me.vertices]);G=[tuple(p.vertices) for p in me.polygons];o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
    P=P[:,:2];P=(P-(P.min(0)+P.max(0))/2)/np.ptp(P,axis=0)*[4.9,.86];T=shapely.union_all([Polygon(P[list(g)]).buffer(1e-4) for g in G if len(g)>2]).simplify(.004);v,f=flat(T,lambda r:capx(r)-.03,lambda r:capx(r)+.025,.6);_C['b']=kit.join([(V,F),(v,f)]);return _C['b']
def valve():
    """rubber stem with its cap; stands on the sloping wall of a wide window, at the top"""
    V,F=solid([(.28,2.3),(.4,2.2),(.42,1.35),(.36,1.3),(.38,.8),(.62,.1),(.62,-.35)],14);d=np.array([.80,0,-.60]);d/=np.linalg.norm(d);u=np.array([0,1.,0]);w=np.cross(d,u);B=np.stack([d,u,w],1);return V@B.T+[7.75,0,18.3],F
# --- brakes. a = angle seen from outside on the left (0 = rearwards, 90 = up); the right side is the mirror
def sweep(prof,a0,a1,n,b=.22):
    """solid with the closed outline prof (radius, x) drawn along an arc, ends chamfered"""
    P=np.array(prof,float);s=np.sign(np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]));P=P if s<0 else P[::-1];I=inset(P,b);r=P[:,0].mean();e=np.degrees(b/r);S=[(I,a0),(P,a0+e)]+[(P,a) for a in np.linspace(a0+e,a1-e,n)[1:-1]]+[(P,a1-e),(I,a1)]
    M=Mesh();L=[M.add([(x,q*np.cos(np.radians(a)),q*np.sin(np.radians(a))) for q,x in p]) for p,a in S]
    for a,b_ in zip(L,L[1:]):M.strip(a,b_)
    T=shapely.constrained_delaunay_triangles(Polygon(I)).geoms;k={tuple(np.round(p,6)):i for i,p in enumerate(I)}
    for t in T:
        c=[k[tuple(np.round(p,6))] for p in t.exterior.coords[:3]];c=c if not t.exterior.is_ccw else c[::-1];M.F.append(tuple(L[0][i] for i in c[::-1]));M.F.append(tuple(L[-1][i] for i in c))
    return np.array(M.V),M.F
def rounded(P,r=.35,q=2):p=Polygon(P);p=p.buffer(-r).buffer(2*r,quad_segs=q).buffer(-r,quad_segs=q);return list(p.simplify(.02).exterior.coords)[:-1]
def brakes(ax,y0,x0):
    fr=ax=='front';R=15.25 if fr else 14.4;c=np.array([x0,y0,Z0]);xo,xi=(2.5,-.3) if fr else (2.4,1.2);at=143. if fr else 150.
    put=lambda n,V,F,m,mi=None:[o.data.set_sharp_from_angle(angle=.6) for o in kit.both(n,np.asarray(V)+c,F,m,mi=mi)]
    # disc: rubbing faces bright, bell and edge dull
    p=[(3.15,4.28),(7.5,4.28),(7.8,4.05),(7.95,2.2),(9.2,2.2),(9.35,xo),(R-.1,xo),(R,xo-.1)]+([(R,1.6),(9.6,1.6),(9.6,.6),(R,.6)] if fr else [])+[(R,xi),(9.2,xi),(7.1,1.4),(7.1,3.6),(3.15,3.6),(3.15,4.28)]
    q=66;V,F=turned(p,q);F=[f[::-1] for f in F];mi=[];
    for i in range(len(p)-1):mi+=[1 if p[i][0]>=9.2 and p[i+1][0]>=9.2 and abs(p[i][1]-p[i+1][1])<1e-6 and p[i][1] in(xo,xi) else 0]*q
    if fr:
        t=np.radians(np.arange(36)*10.);W=[]
        for a in t:
            e=np.array([np.cos(a),np.sin(a)]);g=np.array([-e[1],e[0]])*.22;b=[(x,*(e*r+s*g)) for x in(.6,1.6) for r,s in((9.6,-1),(15.05,-1),(15.05,1),(9.6,1))];W.append((b,[(4,5,6,7),(1,2,6,5),(0,1,5,4),(2,3,7,6)]))
        w=kit.join(W);mi+=[0]*len(w[1]);V,F=kit.join([(V,F),w])
    put(f'brake_disc_{ax}',V,F,['cast','disc'],mi)
    k=R-15.25;yo=xo;P=[(9.4,yo+1.1),(9.5,yo+2.2),(10.6,yo+2.75),(14.3+k,yo+2.75),(16.1+k,yo+2.1),(16.9+k,yo+.9),(16.9+k,xi-3.6),(15.6+k,xi-5.2),(9.6,xi-5.2),(9.,xi-4),(9.,xi-1.1),(15.65+k,xi-1.1),(15.65+k,yo+1.1)]
    put(f'brake_caliper_{ax}',*sweep(rounded(P),at-26,at+26,9),'caliper')
    put(f'brake_pads_{ax}',*kit.join([sweep([(9.7,x),(15+k,x),(15+k,x+1.),(9.7,x+1.)],at-24,at+24,7,.1) for x in(yo+.04,xi-1.04)]),'black')
    G=[(13.2+k,yo+.45),(13.2+k,yo+1.5),(16.3+k,yo+1.5),(16.7+k,yo+1.1),(16.7+k,xi-2.4),(16.2+k,xi-2.9),(7.6,xi-2.9),(7.6,xi-.5),(15.7+k,xi-.5),(15.7+k,yo+.45)]
    put(f'brake_carrier_{ax}',*kit.join([sweep(rounded(G,.2),at+27,at+35,2),sweep(rounded(G,.2),at-35,at-27,2),sweep([(7.6,xi-2.7),(8.7,xi-2.7),(8.7,xi-.9),(7.6,xi-.9)],at-27.3,at+27.3,6,.1)]),'caliper')
    w=[(13.3,142),(12.6,137),(12.,131),(12.2,126),(12.9,121)] if fr else [(13.8,157),(12.9,154),(12.1,150),(12.,146),(12.6,142)]   # spring, the one bright thing seen on the caliper
    q=np.array(w,float);w=PchipInterpolator(range(5),q)(np.linspace(0,4,13))
    p=np.array([(xo+2.84,q*np.cos(np.radians(a)),q*np.sin(np.radians(a))) for q,a in w]);p[0,0]-=.2;p[-1,0]-=.2;M=Mesh();L=[]
    for i in range(len(p)):
        t=p[min(i+1,len(p)-1)]-p[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(t,u);L.append(M.add([p[i]+.12*(u*np.cos(k)+v*np.sin(k)) for k in np.arange(6)*np.pi/3]))
    for a,b in zip(L,L[1:]):M.strip(a,b)
    M.F+=[tuple(L[0][::-1]),tuple(L[-1])];put(f'brake_caliper_spring_{ax}',M.V,M.F,'steel')
    d=Polygon(ring(R+1.7,56)).difference(Polygon(ring(6.,36)));z=[np.radians(a) for a in np.linspace(at-38,at+38,20)];w=Polygon([(20*np.cos(a),20*np.sin(a)) for a in z]+[(7.2*np.cos(a),7.2*np.sin(a)) for a in z[::-1]]);put(f'brake_shield_{ax}',*flat(d.difference(w),xi-1.6,xi-1.45),'caliper')
def build():
    W=wheel();b=bolt();cp=cap();bd=badge();vl=valve()
    for ax,y0,x0 in AX:
        for s in('','_r'):
            phi,tx=TURN[ax+s];phi-=90;pl=lambda n,V,F,m,N=None,mi=None,turn=phi:place(f'wheel_{ax}{n}',V,F,m,ax,y0,x0,turn,s,N,mi)
            pl('',W[0],W[1],['alloy','black'],W[2],W[3])
            for k in range(5):
                a=2*np.pi*k/5;R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);pl(f'_bolt_{k+1}',(np.array(b[0])+[0,0,5.4])@R.T,b[1],'steel')
            pl('_cap',*cp,'black',turn=tx);pl('_cap_badge',*bd,'chrome',turn=tx);pl('_valve',*vl,'black',turn=phi-90)
        brakes(ax,y0,x0)
