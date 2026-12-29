"""Enclosure of the headlamp: black plastic shell behind the glass with its groove frame, mounting ears, clip nuts and label.
SOURCES  headlamp_points (four ad photos with solved cameras, 0.5 to 1 cm).
SEEN     1109606716/04, oto6147380389/05 (from behind), 921201439/03 and /04 (from above and behind): deep box behind the dipped
         beam, shallower one behind the main beam that follows the outline, step between them with the label; round cap seats; cone
         behind the indicator; outer wing with level ribs and two tubes; open cells and a clip nut underneath; two hanging ears with a
         hole, one ear at the inner end; two clip nuts on towers on top; hooks along the top edge.
ESTIMATES wall 2.5 mm, all heights of ribs and hooks, cell depth, the shape of the shell hidden under caps and motor. The ads show
         halogen lamps, the owner's is xenon; its shell is taken to be the same.
LEFT OUT moulded lettering, the label's print."""
import numpy as np,kit,shapely
from shapely.geometry import Polygon,Point,box,LineString
from scipy.interpolate import RBFInterpolator
from areas.haldex import put,tri,fix,prism,rev,ring,cyl,rr,solid,volume,unit,X,Y,Z
from lib import headlamp_points as P
NAME='headlamp_housing';SPEC='lights/headlamp_housing';ORIGIN='car zero; left lamp where it is fitted'
kit.MAT.setdefault('shell',((.030,.030,.032),0,.55,1));kit.MAT.setdefault('clip',((.55,.53,.48),.9,.35,1));kit.MAT.setdefault('label',((.80,.80,.76),0,.6,1))
B=P.REAR;OUT=Polygon(B[:,[0,2]]).buffer(0)
_r=RBFInterpolator(B[:,[0,2]],B[:,1],smoothing=.05,kernel='thin_plate_spline')
def rs(x,z):x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));return _r(np.c_[x.ravel(),z.ravel()])
def slab(poly,front,back,step=1.6):
    """solid between two surfaces y=front(x,z) and y=back(x,z) over a polygon"""
    poly=shapely.segmentize(shapely.simplify(poly,.02),step);p,f=tri(poly,step);n=len(p);x,z=p[:,0],p[:,1];g=lambda q:q(x,z) if callable(q) else np.full(n,float(q))
    V=np.r_[np.c_[x,g(front),z],np.c_[x,g(back),z]];E={(a,b) for q in f for a,b in zip(q,q[1:]+q[:1])}
    F=[tuple(q) for q in f]+[tuple(i+n for i in q[::-1]) for q in f]+[(b,a,a+n,b+n) for a,b in E if (b,a) not in E];return fix(V,F)
def wing(x,z):return -51.6+(np.asarray(x,float)-68.)*.45                  # back edge of the ribs
def plate(poly,z,h):return prism(poly,Z*z,X,Y,h,.05)                      # level plate, outline in x,y
def post(poly,x,h):return prism(poly,X*x,Y,Z,h,.05)                       # upright plate across the car, outline in y,z
LOWB=box(52.9,61.6,63.95,73.5).difference(box(0,0,54.2,66.4)).buffer(-.3).buffer(.6,quad_segs=5).buffer(-.3);HIGHB=OUT.intersection(box(0,61.4,53.3,73.4)).buffer(-.6).buffer(.55)
WING=OUT.intersection(box(67.9,0,99,99)).buffer(-.3)
D=unit(P.IND_FRONT-P.IND_AXIS)
def shell():
    base=OUT.buffer(-.12)
    A=[slab(LOWB,-67.,-54.5),slab(HIGHB,lambda x,z:rs(x,z)+.4,lambda x,z:np.interp(x,[40.5,41.15],[-67.9,-61.])),slab(WING,lambda x,z:rs(x,z)+.4,lambda x,z:np.maximum(rs(x,z)+1.,wing(x,z)-2.4)),
       rev([(2.5,-.1),(2.7,.1),(2.9,1.5),(4.4,4.6),(5.,7.)],P.IND_AXIS,D,36),slab(box(62.5,62.4,69.,73.2),lambda x,z:rs(x,z)+.4,-57.9)]
    I=[slab(LOWB.buffer(-.25),-90.,-54.75),slab(HIGHB.buffer(-.25),-90.,lambda x,z:np.interp(x,[40.75,41.4],[-68.15,-61.25])),slab(OUT.buffer(-.55),-95.,lambda x,z:rs(x,z)+.75),
       rev([(2.2,.25),(2.45,.4),(2.65,1.6),(4.15,4.7),(4.7,6.6),(4.7,7.5)],P.IND_AXIS,D,36),
       cyl(4.3,-3,3,P.CAP_LOW,Y,48,.02),cyl(4.3,-3,3,P.CAP_HIGH,Y,48,.02),cyl(1.45,-2,2,P.IND_AXIS,D,30,.02)]
    # the slab's back stops at the shells: never open the wing from inside
    o=put('headlamp_housing',[slab(base,lambda x,z:rs(x,z)+.12,lambda x,z:rs(x,z)+1.1)],'shell');
    for how,L in(('UNION',A),('DIFFERENCE',I[3:]+I[:3])):
        for q in L:
            v=volume(o.data);solid(o,how,[q])
            if abs(volume(o.data)-v)<1e-4:raise RuntimeError(f'housing: {how} step did nothing')
    return P.seal(o)
def details(o):
    q=[]
    for z,x0,x1 in((70.6,69.5,82.),(68.6,69.5,83.5),(65.9,69.5,83.8),(63.7,69.,82.6)):       # level ribs of the wing
        xs=np.linspace(x0,x1,9);f=rs(xs,z)+.7;b=np.maximum(wing(xs,z),f+.4);b[0]=min(b[0],-50.9);q.append(plate(Polygon(np.r_[np.c_[xs,f],np.c_[xs,b][::-1]]),z-.11,.22))
    for x,z0,z1 in((73.,63.6,73.3),(79.2,63.4,72.6)):
        zz=np.linspace(z0,z1,7);f=rs(x,zz)+.7;q.append(post(Polygon(np.r_[np.c_[f,zz],np.c_[np.maximum(wing(x,0)-1.2,f+.2),zz][::-1]]),x,.22))
    for b in(P.BOSS_UP,P.BOSS_LO):
        y0=float(rs(b[0],b[2])[0])+.7;q.append(ring(.78,.36,y0-b[1],0,b,Y,28,.08));q.append(cyl(.72,y0-b[1],-2.6,b,Y,28,.04))
    # boxed cells underneath, open to the rear
    fl=Polygon([(67.6,-59.),(80.1,-52.5),(80.1,-47.2),(67.6,-49.6)]);q.append(plate(fl,58.75,.25))
    for x,z1 in((68.,62.8),(72.1,62.9),(76.1,62.9),(79.7,63.)):
        f=float(rs(x,62.6)[0])+.5;q.append(post(Polygon([(f,z1),(max(f+1.5,wing(x,0)-5.),58.85),(wing(x,0)+(.6 if x>70 else 1.6),58.85),(wing(x,0)+(.2 if x>70 else -.4),z1)]),x,.24))
    q.append(prism(box(75.8,58.85,79.8,60.6),Y*(P.NUT_LOW[1]-.9),X,Z,.22,.04))
    # guide hook at the outer end, on top; lug below
    # kept behind the glass and inside the wing panel (fitted to the car, shorter than in the ads by about 1.5 cm)
    q.append(plate(Polygon([(76.6,-50.2),(78.8,-43.),(80.2,-40.6),(81.3,-41.4),(80.9,-44.6),(78.9,-49.)]),72.2,.25));q.append(prism(box(79.6,71.3,81.2,72.9).buffer(-.1),Y*-41.3,X,Z,.25,.05))
    q.append(post(Polygon([(-45.2,70.8),(-41.4,71.3),(-41.4,72.9),(-46.6,72.9)]),79.8,.22));q.append(plate(Polygon([(79.,-50.),(81.2,-43.4),(82.7,-43.),(83.,-44.6),(81.8,-48.4)]),62.3,.6))
    # hanging ears, each a plate with a hole and a gusset
    for e,w,w0 in((P.EAR_IN,1.35,1.45),(P.EAR_MID,1.15,1.9)):
        top=62.9;pl=Polygon([(e[0]-w,e[2]-.75),(e[0]+w,e[2]-.75),(e[0]+w0,top),(e[0]-w0,top)]).buffer(-.25).buffer(.25).difference(Point(e[0],e[2]).buffer(.33,quad_segs=6))
        q.append(prism(pl,Y*(e[1]+.15),X,Z,.3,.05));y1=float(rs(e[0],62.6)[0]);y1=max(y1+1.,e[1]+2.6)
        for s in(-1,1):q.append(post(Polygon([(e[1]+.1,e[2]-.2),(e[1]+.1,top),(y1,top),(y1,61.9),(e[1]+.9,e[2]-.2)]),e[0]+s*(w+.1)-.11,.22))
    e=P.EAR_END;q.append(prism(Polygon([(41.5,62.4),(41.5,64.8),(e[0],e[2]+.95),(e[0],e[2]-.95)]).union(Point(e[0],e[2]).buffer(.95)).difference(shapely.affinity.scale(Point(e[0],e[2]).buffer(.36),1.5,1)),Y*(e[1]+.15),X,Z,.3,.05))
    # key-shaped slot plate and seat of the main plug
    k=P.KEYHOLE;kp=rr(1.15,1.6,.15,(k[0],k[2])).difference(rr(.42,1.05,.1,(k[0]-.2,k[2]))).difference(box(k[0]-.3,k[2]+.25,k[0]+.65,k[2]+.75)).difference(box(k[0]-.3,k[2]-.75,k[0]+.65,k[2]-.2))
    q.append(prism(kp,Y*k[1],X,Z,3.7,.05));s=P.SOCKET;q.append(prism(rr(1.45,1.0,.2,(s[0],s[2])),Y*(s[1]-.3),X,Z,3.4,.08))
    # towers with clip nuts, hooks along the top edge, short ribs beside the clips
    for n in(P.NUT_IN,P.NUT_OUT):q.append(prism(box(n[0]-1.,-1.2,n[0]+1.,1.2),np.array((0,n[1],72.4)),X,Y,n[2]-72.4-.1,.08))
    for x in(42.6,48.6,50.8,57.6,60.6,67.4,71.):
        i=min((i for i in range(len(B)) if B[i,2]>67.5),key=lambda i:abs(B[i,0]-x));p=B[i];q.append(prism(box(-.85,-.25,.85,1.3),p+np.array((0,0,-.5)),X,Y,1.15,.08));q.append(prism(box(-.7,.95,.7,1.25),p+np.array((0,0,.5)),X,Y,.75,.05))
    for x in(47.,59.):                                                                     # block beside each nut tower
        i=min((i for i in range(len(B)) if B[i,2]>67.5),key=lambda i:abs(B[i,0]-x));p=B[i];q.append(prism(box(-.55,1.4,.55,3.6),np.array((p[0],p[1],72.6)),X,Y,1.75,.12))
    for x in(60.3,49.):
        i=min((i for i in range(len(B)) if B[i,2]<64),key=lambda i:abs(B[i,0]-x));p=B[i]
        for s in np.arange(-2,3)*.62:q.append(prism(box(s-.07,.3,s+.07,1.5),p+np.array((0,0,-.62)),X,Y,1.,0))
    m=put('headlamp_housing_ribs',q,'shell');return m
def frame():
    n=len(B);a=np.array([unit(v) for v in B-P.RING]);t=np.roll(B,-1,0)-np.roll(B,1,0);o=np.cross(t,a);o/=np.linalg.norm(o,axis=1,keepdims=True);o*=np.sign(((B-np.array((63.,-60,67.8)))*o).sum(1))[:,None]
    S=[(.10,-.18),(.38,-.18),(.44,-.11),(.44,.38),(.36,.46),(-.55,.46),(-.62,.38),(-.62,.12),(-.55,.05),(.10,.05)];V=np.concatenate([B+o*u+a*w for u,w in S]);k=len(S)
    return fix(V,[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k) for j in range(n)])
def nut(c,name,low=False):
    s=-1 if low else 1;pl=box(-.72,-.85,.72,.85).difference(Point(0,0).buffer(.26,quad_segs=5));a=prism(pl,c,X,Y,.09,.015);b=ring(.42,.26,.05,.5,c,Z*-s,18,.04)
    return put(name,[a,b,prism(box(-.72,-.45,.72,.06),c+Y*(.93 if not low else .93),X,Z,.09,.015),prism(box(-.6,-.7,.6,.85),c-Z*.44,X,Y,.08,.015)],'clip')
def build():
    o=shell();r=details(o);f=put('headlamp_frame',[frame()],'black',ang=40)
    lab=prism(box(-59.6,68.9,-56.2,72.9),X*52.93,Y,Z,.03,0);lab=(lab[0]-np.array((.045,0,0)),lab[1])
    return [o,r,f,nut(P.NUT_IN,'headlamp_nut_in'),nut(P.NUT_OUT,'headlamp_nut_out'),nut(P.NUT_LOW-Y*.0,'headlamp_nut_low',True),put('headlamp_label',[lab],'label')]
