"""Clear front glass of the headlamp with its rim, the ribbed indicator window moulded on its inside, and three spring clips.
SOURCES  headlamp_points; window outline and rib spacing from DSC03635, 3637, 3694 straightened to cm.
SEEN     smooth clear glass over both beams, ribbed window with round corners over the indicator (x 70 to 84), upright ribs
         4 mm apart, ribs along the glass rim (ad 921201439/03), H-shaped spring clips top, bottom and outer end (1029283110/06).
ESTIMATES glass 3 mm thick, rib depth, rim ribs only as a coarse wave, clip sheet 0.6 mm.
LEFT OUT approval marks, the halogen lamp's ribs over the two beams (the owner's glass is clear there)."""
import numpy as np,kit,shapely
from shapely.geometry import Polygon,box
from areas.haldex import put,tri,fix,prism,unit,X,Y,Z
from lib import headlamp_points as P
NAME='headlamp_cover';SPEC='lights/headlamp_lens';ORIGIN='car zero; left lamp where it is fitted'
kit.MAT.setdefault('ribglass',((.70,.73,.76),0,.06,.13))
kit.MAT.setdefault('ribedge',((.86,.89,.92),0,.08,.42))
kit.MAT.setdefault('clip',((.55,.53,.48),.9,.35,1))
WINDOW=shapely.intersection(box(70.1,62.3,90,73.4).buffer(-1.6).buffer(1.6),Polygon(P.RING[:,[0,2]]).buffer(-.7)).buffer(-1.2).buffer(1.2)
def outline(d=0.):
    q=Polygon(P.RING[:,[0,2]]).buffer(d);return shapely.segmentize(q,1.)
def loops():
    """section of the glass edge: front corner, side wall, rear edge, back inside"""
    R=P.RING;B=P.REAR;c=np.array((63.,-60.,67.8));o=R-c;o[:,1]=0;o=o/np.linalg.norm(o,axis=1,keepdims=True)
    a=B-R;L=[R-o*.45+[0,0,0],R-o*.14+a*.03,R+a*.13,R+a*.5,R+a*.97,R+a-o*.1,R+a-o*.28,R+a*.5-o*.34,R+a*.22-o*.42,R+a*.14-o*.7]
    L[0][:,1]=P.lens_y(L[0][:,0],L[0][:,2]);return L
def sheet(loop,d,flip,step=1.6):
    """surface over a loop, d behind the glass front"""
    Q=Polygon(loop[:,[0,2]]);p,f=tri(Q,step);p=np.array([tuple(q) for q in p]);y=P.lens_y(p[:,0],p[:,1])+d
    k=((p[:,None]-loop[None][:,:,[0,2]])**2).sum(-1);j=k.argmin(1);on=k.min(1)<1e-6;y[on]=loop[j[on],1]
    return np.c_[p[:,0],y,p[:,1]],[tuple(q[::-1]) if flip else tuple(q) for q in f]
def glass():
    L=loops();n=len(L[0]);V=list(np.concatenate(L));F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(L)-1) for j in range(n)]
    for l,d in((L[0],0.),(L[-1],.3)):
        v,f=sheet(l,d,False);k=len(V);V+=list(v);F+=[tuple(k+i for i in q) for q in f]
    return weld(V,F)
def weld(V,F):
    V=np.asarray(V,float);_,i,j=np.unique(V.round(4),axis=0,return_index=True,return_inverse=True);j=j.ravel()
    G=[]
    for f in F:
        g=[int(j[q]) for q in f];g=[a for a,b in zip(g,g[1:]+g[:1]) if a!=b]
        if len(set(g))>2:G.append(tuple(g))
    return fix(V[i],G)
def window(per=.4,sub=4,rows=9):
    """ribbed plate against the inside of the glass"""
    x0,_,x1,_=WINDOW.bounds;x0+=.03;x1-=.03;n=int((x1-x0)/per)*sub;U=np.linspace(x0,x1,n+1);A=[];B=[]
    for i,u in enumerate(U):
        g=WINDOW.intersection(shapely.LineString([(u,0),(u,200)])).bounds;z=np.linspace(g[1],g[3],rows);t=(i%sub)/sub
        A.append(P.lens(np.full(rows,u),z,.33));B.append(P.lens(np.full(rows,u),z,.40+.17*np.sin(np.pi*t)))
    A=np.array(A);B=np.array(B);m=(n+1)*rows;V=np.r_[A.reshape(-1,3),B.reshape(-1,3)];F=[]
    for i in range(n):
        for j in range(rows-1):
            a,b,c,d=i*rows+j,(i+1)*rows+j,(i+1)*rows+j+1,i*rows+j+1;F+=[(a,b,c,d),(d+m,c+m,b+m,a+m)]
    E=[i*rows for i in range(n+1)]+[n*rows+j for j in range(1,rows)]+[i*rows+rows-1 for i in range(n-1,-1,-1)]+[j for j in range(rows-2,0,-1)]
    F+=[(E[(i+1)%len(E)],E[i],E[i]+m,E[(i+1)%len(E)]+m) for i in range(len(E))]
    V,F=fix(V,F);x=[(np.mean([V[i][0] for i in f])-x0)/((x1-x0)/U_N(x0,x1,per))%1 for f in F]
    a=[(V,[f for f,q in zip(F,x) if q<.72]),(V,[f for f,q in zip(F,x) if q>=.72],1)];return a
def U_N(a,b,p):return int((b-a)/p)
def clip(i,name):
    """H-shaped spring clip over the joint of glass and housing at outline point i"""
    n=len(P.RING);B=P.REAR[i];t=unit(P.REAR[(i+1)%n]-P.REAR[i-1]);a=unit(P.REAR[i]-P.RING[i]);o=np.cross(t,a);o=unit(o);o=o if o@(B-np.array((63.,-60,67.8)))>0 else -o
    H=box(-.95,-1.1,.95,1.1).difference(box(-.28,.3,.28,1.2)).difference(box(-.28,-1.2,.28,-.3)).buffer(-.06).buffer(.06)
    u=np.cross(a,o);q=[prism(H,B+o*.62+a*.15,u,a,.07,.015)]
    for s in(-1,1):
        for x in(-.62,.62):q.append(prism(box(x-.3,-.62,x+.3,.03),B+o*.66+a*(.15+s*1.06)-a*.035,u,o,.07,.015))
    return put(name,q,'clip')
def index(x,top):
    r=P.RING;k=[i for i in range(len(r)) if (r[i,2]>68)==top];return min(k,key=lambda i:abs(P.REAR[i,0]-x))
def join_seams(o):
    import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);b.to_mesh(o.data);b.free();return o
def build():
    g=put(NAME,[glass()],['cover'],False,ang=40);w=join_seams(put('headlamp_window',window(),['ribglass','ribedge'],False,ang=50))
    e=max(range(len(P.RING)),key=lambda i:P.RING[i,1]-3*abs(P.RING[i,2]-65.5))
    return [g,w,clip(index(P.CLIP_TOP,True),'headlamp_clip_top'),clip(index(P.CLIP_BOT,False),'headlamp_clip_bottom'),clip(e,'headlamp_clip_outer')]
