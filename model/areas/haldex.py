"""Rear axle: Haldex coupling, rear differential, propshaft rear section, rear drive shafts, rear subframe.
FIRST DRAFT from published photos and texts, no photo of this car yet. To be corrected with the owner's photos.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's.

SOURCES (looked at only, nothing saved)
 A Volvo TechTips "Volvo DEM and Haldex", automotivetechinfo.com 2018/04 (pdf)
 B matthewsvolvosite.com viewtopic t=107666 (2007 XC70, pump + filter), t=103895 (2007 XC70), t=106465 (2003 XC70), t=102024 (2006, subframe)
 C used-part photos: XC70 2004 diff 86036811, XC70 2003-07 diff 08689632, V70 II R AWD diff 7754509, XC70 I lump 8603681
 D used-part photos of DEM boxes, pumps (30783079) and filters
 E XC70 2003-07 propshaft and rear drive shaft photos
 F XC70/V70 AWD rear subframe photos (2001-07), V70 AWD complete axle from below
SEEN IN A SOURCE
 pump: 2 screws, black cylinder pointing forward, under the shaft (A, B). filter cover: 2 screws, right of the shaft (A, B).
 flange: 6 bolts, 4 plain holes, one centre nut, damper ring round it (B). centre bearing: 4 bolts (B, text only; photos E show 2 holes).
 DEM: on the left, two sockets, 2 screws visible (B, C, D). Haldex filler plug: left side, behind the coupling (B, C).
 diff: main case + light rear cover with split running diagonally, cover holds the left output, 2 rear bushings on arms,
 1 upright bushing on the right of the case (C). subframe: 4 upright bushings, front pair wider, on longer arms (F).
ESTIMATES
 EVERY size and position in cm below. Only the wheel centre (77.4, 276.3, 33), the 20.9 clearance and the neighbours are measured.
 Scale of the diff is read off photo C with the damper ring taken as 12.7 across. Height of the shaft 37.5 follows from the clearance.
 Counts not certain: diff cover bolts 8 (6 seen), coupling bolts 4, DEM screws 2, filler plug of the diff itself (a large bolt on the cover).
 Propshaft: centre bearing place, height, joint behind (not in front of) the bearing, tube sizes, front end cut off.
 Subframe: depth, holes, arm shapes, the bracket that carries the diff's rear bushings (kept plain).
LEFT OUT (not seen well enough): drain plug, exhaust, arms, springs, dampers, anti-roll bar, brake pipes, wheel hubs."""
import numpy as np,bpy,bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
REPLACES=()
# ---- positions (cm, all estimates unless noted) ----
WHEEL=(77.4,276.3,33.)          # rear wheel centre, measured
SZ=37.5                         # height of propshaft flange, coupling and diff outputs
FL_Y=229.6                      # flange plate, front face
RING=(6.35,5.55,224.1,232.3)    # damper ring: outer r, inner r, front, rear
CPL=(234.7,242.9)               # coupling housing front and rear
CASE_Y=242.9                    # front of the main case
OUT_Y=276.3                     # output axis
SKEW=-.62                       # split of the cover: y changes this much per cm of x
PUMP=(-1.5,28.1)                # pump axis x, z
PUMP_EAR=(3.7,35.)              # screw distance from axis, angle of the ears in degrees
FILT=(-9.3,34.5)                # filter axis x, z
FILT_EAR=4.1                    # screws above and below the axis
DEM=(6.9,11.6,226.6,242.4,25.4,34.)   # box x0,x1,y0,y1,z0,z1
DEMC=(10.0,7.95)                # x of its two sockets
HPLUG=(258.6,34.6)              # haldex filler plug y, z on the left of the case
BUSH_R=(12.5,295.,32.5)         # rear diff bushings (left; right mirrored), axis fore-aft
BUSH_F=(-15.9,251.,41.2)        # front diff bushing, right side, axis upright
COVER_BOLTS=[(-8.2,8.6),(0,11.2),(8.2,8.6),(12,4.4),(-12,3.6),(11.4,-5.6),(-11.4,-5.6),(0,-11.2)]   # x, z from the output axis
COUPLING_BOLTS=[(-7.6,43.4),(7.4,43.0),(-7.9,27.2),(5.3,26.4)]                                      # x, z
CB=(140.,36.4)                  # centre bearing y, z
UJ_Y=147.5                      # universal joint
FRONT_CUT=112.                  # front tube ends here
DS_IN=11.9;DS_OUT=64.5          # drive shaft: face of the inner joint, middle of the outer joint (x)
SF_F=(55.,236.,47.);SF_R=(41.,287.,47.)     # subframe bushings, front and rear pair (left)
SF_Z=(50.2,54.4)                # subframe plate, underside and top at the middle
M=kit.MAT.setdefault
M('alu_cast',((.36,.36,.345),.25,.55,1));M('alu_grey',((.13,.13,.125),.2,.65,1));M('rust',((.085,.035,.018),.2,.8,1))
M('rubber',((.02,.02,.021),0,.75,1));M('bolt',((.30,.27,.21),.8,.45,1));M('gasket',((.35,.03,.015),0,.6,1));M('subframe',((.23,.23,.225),.25,.6,1))
AL,GR,RU,RB,BO,PL='alu_cast','alu_grey','rust','rubber','bolt','plastic'
X,Y,Z=np.eye(3)
# ---- shapes: each returns (V,F), closed, faces outward ----
def fix(V,F):
    V=np.asarray(V,float);k=np.round(V*2e3).astype(int);_,a,b=np.unique(k,axis=0,return_index=True,return_inverse=True);b=b.ravel();V=V[a];G=[]
    for f in F:
        g=[]
        for i in f:
            j=int(b[i])
            if not g or g[-1]!=j:g.append(j)
        if len(g)>1 and g[0]==g[-1]:g.pop()
        if len(g)>2:G.append(tuple(g))
    s=0
    for f in G:
        for i in range(1,len(f)-1):s+=V[f[0]]@np.cross(V[f[i]],V[f[i+1]])
    return V,(G if s>0 else [f[::-1] for f in G])
def frame(d):
    d=np.asarray(d,float);d=d/np.linalg.norm(d);a=Z if abs(d[2])<.9 else X;u=np.cross(a,d);u/=np.linalg.norm(u);return u,np.cross(d,u),d
def rev(prof,c,d,n=32,loop=False):
    """Turned part. prof (radius, distance along d). loop: the profile is a closed ring."""
    u,v,d=frame(d);c=np.asarray(c,float);t=np.arange(n)/n*2*np.pi;p=list(prof)+([prof[0]] if loop else [])
    if not loop:
        if p[0][0]>0:p=[(0,p[0][1])]+p
        if p[-1][0]>0:p=p+[(0,p[-1][1])]
    V=[c+d*x+r*(np.cos(a)*u+np.sin(a)*v) for r,x in p for a in t];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(p)-1) for j in range(n)]
    return fix(V,F)
def cyl(r,a,b,c,d,n=32,e=.12):return rev([(r-e,a),(r,a+e),(r,b-e),(r-e,b)],c,d,n)
def ring(ro,ri,a,b,c,d,n=36,e=.15):return rev([(ri+e,a),(ro-e,a),(ro,a+e),(ro,b-e),(ro-e,b),(ri+e,b),(ri,b-e),(ri,a+e)],c,d,n,True)
def sweep(P,r,n=12):
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u,_,_=frame(T[0]);V=[];m=len(P)
    for p,t in zip(P,T):
        u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);V+=[p+r*(np.cos(a)*u+np.sin(a)*w) for a in np.arange(n)/n*2*np.pi]
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)];V+=[P[0],P[-1]]
    F+=[((j+1)%n,j,m*n) for j in range(n)]+[((m-1)*n+j,(m-1)*n+(j+1)%n,m*n+1) for j in range(n)];return fix(V,F)
def spline(p,n=8):
    p=np.asarray(p,float);q=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]];o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];o+=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in np.arange(n)/n]
    return np.array(o+[p[-1]])
def tri(P,step=0):
    """Triangles over a polygon with holes. Outline points are kept."""
    oV=[];oF=[]
    for g in ([P] if P.geom_type=='Polygon' else P.geoms):
        uv=[];E=[]
        for L in [g.exterior]+list(g.interiors):
            c=list(L.coords)[:-1];k=len(uv);uv+=c;E+=[(k+i,k+(i+1)%len(c)) for i in range(len(c))]
        if step:
            x0,y0,x1,y1=g.bounds;a,b=[q.ravel() for q in np.meshgrid(np.arange(x0+step/2,x1,step),np.arange(y0+step/2,y1,step))];I=g.buffer(-step*.4)
            if not I.is_empty:k=shapely.contains_xy(I,a,b);uv+=list(zip(a[k],b[k]))
        v,_,f,_,_,_=delaunay_2d_cdt([Vector(p) for p in uv],E,[],0,1e-6);v=np.array([tuple(q) for q in v]);U=np.array(uv);D=((v[:,None]-U[None])**2).sum(2);j=D.argmin(1);v=np.where((D.min(1)<1e-6)[:,None],U[j],v);f=np.array([list(q) for q in f if len(q)==3])
        e=v[f];w=np.cross(np.c_[e[:,1]-e[:,0],0*e[:,0,0]],np.c_[e[:,2]-e[:,0],0*e[:,0,0]])[:,2]<0;f[w]=f[w][:,::-1]
        c=v[f].mean(1);f=f[shapely.contains_xy(g,c[:,0],c[:,1])];k=len(oV);oV.extend(v);oF.extend((f+k).tolist())
    return np.array(oV),oF
def offs(P,d):
    """Same points, moved into the material by d (small bevels)."""
    def one(L,s):
        c=np.array(L.coords)[:-1];ar=np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]);a=c-np.roll(c,1,0);b=np.roll(c,-1,0)-c
        na,nb=[np.stack([-q[:,1],q[:,0]],1)/(np.linalg.norm(q,axis=1,keepdims=True)+1e-9) for q in (a,b)];m=na+nb;m/=np.maximum((m*m).sum(1,keepdims=True)/2,.5);return c+m*d*s*np.sign(ar)
    return Polygon(one(P.exterior,1),[one(q,-1) for q in P.interiors])
def walls(lay,pt):
    """Side faces between outlines with the same points. lay: (polygon, height) from low to high."""
    V=[];F=[];P=lay[0][0]
    for li in range(1+len(P.interiors)):
        Q=[pt(list(([q.exterior]+list(q.interiors))[li].coords)[:-1],t) for q,t in lay];n=len(Q[0]);c=np.array(([P.exterior]+list(P.interiors))[li].coords)
        ok=(np.sum(c[:-1,0]*c[1:,1]-c[1:,0]*c[:-1,1])>0)==(li==0)
        for a,b in zip(Q,Q[1:]):
            k=len(V);V+=a+b
            for i in range(n):j=(i+1)%n;f=(k+i,k+j,k+n+j,k+n+i);F.append(f if ok else f[::-1])
    return V,F
def prism(P,o,u,v,h,bev=.2,step=0):
    """Polygon in the plane o+u,v pushed by h along u x v, edges bevelled."""
    P=shapely.simplify(P,.015)
    if step:P=shapely.segmentize(P,step)
    o,u,v=[np.asarray(q,float) for q in (o,u,v)];w=np.cross(u,v);A=offs(P,bev) if bev else P
    pt=lambda p,t:[o+u*a+v*b+w*t for a,b in p]
    V,F=walls([(A,0),(P,bev),(P,h-bev),(A,h)] if bev else [(P,0),(P,h)],pt);p,f=tri(A,step)
    for t,s in((0,-1),(h,1)):k=len(V);V=V+pt(p,t);F=F+[tuple(k+i for i in q[::s]) for q in f]
    return fix(V,F)
def rr(hw,hh,r,c=(0,0),q=8):return box(c[0]-hw+r,c[1]-hh+r,c[0]+hw-r,c[1]+hh-r).buffer(r,quad_segs=q)
def loft(S,m=44,skew=None):
    """Casting along y. S: (y, centre x, centre z, half width, half height, corner radius)."""
    V=[]
    for y,cx,cz,a,b,r in S:
        L=rr(a,b,min(r,.98*a,.98*b)).exterior
        for q in np.arange(m)/m*2*np.pi:
            hit=LineString([(0,0),(np.cos(q)*a*3,np.sin(q)*b*3)]).intersection(L);hit=hit if hit.geom_type=='Point' else hit.centroid;V.append((cx+hit.x,y,cz+hit.y))
    n=len(S);F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m)]
    V+=[(S[0][1],S[0][0],S[0][2]),(S[-1][1],S[-1][0],S[-1][2])];F+=[((j+1)%m,j,n*m) for j in range(m)]+[((n-1)*m+j,(n-1)*m+(j+1)%m,n*m+1) for j in range(m)];V=np.array(V)
    if skew:V[:,1]+=np.array([skew(y) for y in V[:,1]])*V[:,0]
    return fix(V,F)
def smooth(S,n=2):o=spline(S,n);o[:,0]=np.maximum.accumulate(o[:,0]+np.arange(len(o))*1e-3);return o
# ---- objects ----
def sharp(me,ang):me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=np.radians(ang))
def put(name,parts,m,mirror=False,ang=32,mod=None):
    """parts: (V,F) or (V,F,material number)."""
    V=[];F=[];mi=[]
    for p in parts:k=len(V);V+=[tuple(x) for x in p[0]];F+=[tuple(i+k for i in f) for f in p[1]];mi+=[p[2] if len(p)>2 else 0]*len(p[1])
    r=kit.both(name,np.array(V) if mod is None else mod(np.array(V)),F,m,None,mi,mirror)
    for o in r:sharp(o.data,ang)
    return r[0]
def volume(me):b=bmesh.new();b.from_mesh(me);v=b.calc_volume(signed=True);b.free();return v
def solid(o,how,shapes,ang=32):
    """Cut or add shapes on an object."""
    for s in shapes:
        me=bpy.data.meshes.new('hx_tmp');me.from_pydata((np.asarray(s[0])/10).tolist(),[],[tuple(map(int,f)) for f in s[1]]);c=bpy.data.objects.new('hx_tmp',me);kit.coll().objects.link(c)
        d=o.modifiers.new('b','BOOLEAN');d.operation=how;d.object=c;v0=volume(o.data)
        for sv in('MANIFOLD','EXACT'):                                     # the second only if the first loses material
            d.solver=sv;bpy.context.view_layer.update();new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));v1=volume(new)
            if v1>=v0*.999 if how=='UNION' else v0*.3<v1<=v0*1.001:break
            bpy.data.meshes.remove(new)
        else:raise RuntimeError(f'{o.name}: {how} failed')
        o.modifiers.clear();old=o.data;n=old.name;mats=list(old.materials);o.data=new;bpy.data.meshes.remove(old);new.name=n
        new.materials.clear();[new.materials.append(q) for q in mats];bpy.data.objects.remove(c);bpy.data.meshes.remove(me)
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=2e-4);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=2e-4);b.to_mesh(o.data);b.free()
    me=o.data;me.polygons.foreach_set('material_index',[min(p.material_index,len(me.materials)-1) for p in me.polygons]);sharp(me,ang);return o
def hexa(af):r=af/np.sqrt(3);return Polygon([(r*np.cos(a),r*np.sin(a)) for a in np.radians(np.arange(6)*60+30)])
def hexbolt(p,d,af=1.3,L=2.5,wash=1.05,sh=.4):
    """Seat at p, head along d, shank the other way."""
    u,v,d=frame(d);p=np.asarray(p,float);return [rev([(sh,-L),(sh,0),(wash,0),(wash,.14),(wash*.8,.3)],p,d,16),prism(hexa(af),p+d*.28,u,v,af*.55,.08)]
def allen(p,d,r=.5,L=1.8,h=.6,sh=.28,key=.4):
    u,v,d=frame(d);p=np.asarray(p,float);C=Point(0,0).buffer(r,quad_segs=5);return [cyl(sh,-L,.02,p,d,12,.04),prism(C.difference(hexa(key)),p,u,v,h,.04),prism(C.buffer(-.05),p,u,v,h*.4,0)]
def many(name,P,m=BO):
    for i,s in enumerate(P):put(f'{name}_{i+1}',s,m)
def bellows(a,b,ra,rb,ia,ib,c,d,k=5,n=24,dep=.55):
    """Hollow boot from a (outside ra, bore ia) to b (outside rb, bore ib)."""
    q=[(ra-.1,a),(ra,a+.1),(ra,a+1)]
    for s in np.linspace(0,1,k*5+1):q.append((ra+(rb-ra)*s+dep*.5*(np.cos((s*k+.5)*2*np.pi)-.2)*(1-.35*s),a+1.1+(b-a-2.2)*s))
    q+=[(rb,b-1),(rb,b-.1),(rb-.1,b)]
    return rev(q+[(ib,b),(ib,b-1.1),((ia+ib)/2-.1,(a+b)/2),(ia,a+1.1),(ia,a)],c,d,n,True)
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)

def diff():
    fy=OUT_Y                                       # split plane on the centreline
    sk=lambda y:SKEW*np.clip((y-254)/12.,0,1);skc=lambda y:SKEW*(1-np.clip((y-fy)/11.,0,1)**1.5) if y>fy else sk(y)
    S=[(CASE_Y,-.6,33.9,10.9,11.3,1.6)]+list(smooth([(243.3,-.6,33.9,11.2,11.6,1.8),(247,-.6,33.9,11.3,11.6,2.2),(251.5,-.5,34,11.1,11.4,2.8),(254.8,-.3,34.9,10,10,3.6),(258,0,36.2,8.2,8.2,4.5),(262,0,37,8,8,5.5),(267,0,37.4,9.1,9,7),(272.8,0,37.5,10.7,10,8.6),(274.9,0,37.5,11,10.2,9)]))
    case=put('rear_diff_housing',[loft(S,skew=sk)],GR,ang=40)
    fl=Polygon(rr(11.4,10.6,8.4).union(unary_union([Point(p).buffer(1.35) for p in COVER_BOLTS])).buffer(.9).buffer(-1.8).buffer(.9).simplify(.04).exterior)
    def plate(y0,h):V,F=prism(fl,(0,y0+h,SZ),X,Z,h,.18,3.5);V=np.array(V);V[:,1]+=SKEW*V[:,0];return V,F
    solid(case,'UNION',[plate(fy-1.5,1.5),
        cyl(5.3,5,11.2,(0,OUT_Y,SZ),-X,48,.4),                             # right output
        prism(Point(0,0).buffer(4.5).union(box(0,-3.6,9,3.6)).buffer(-.5).buffer(.5),(BUSH_F[0],BUSH_F[1],BUSH_F[2]-2.6),X,Y,5.2,.4),   # eye of the front bushing
        cyl(1.5,5.5,9.0,(0,HPLUG[0],HPLUG[1]),X,32,.2),                    # haldex filler boss
        rev([(1.9,42),(1.9,45.6),(1.7,45.8)],(1.5,256.5,0),Z,28)],40)      # bump on top
    solid(case,'DIFFERENCE',[cyl(3.6,-4,4,BUSH_F,Z,40,0),cyl(3.9,8.0,14,(0,OUT_Y,SZ),-X,40,0),cyl(6.05,4.95,14,(0,OUT_Y,SZ),X,56,0),cyl(3.2,-3,.45,(-.5,247.5,22.2),Z,40,0)],40)
    cov=put('rear_diff_cover',[loft([(fy+.35,0,37.5,10.97,10.17,9)]+list(smooth([(fy+1.5,0,37.5,10.9,10.1,9),(fy+4,0,37.5,10.2,9.6,8.6),(fy+7,0,37.4,8.8,8.6,8),(fy+9.5,0,37.3,6.9,7,6.6),(fy+11.2,0,37.2,4.4,4.6,4.3),(fy+11.7,0,37.2,1.6,1.7,1.5)])),skew=skc)],AL,ang=40)
    def arm(s):
        A=np.array([s*5.5,280. if s>0 else 283.5,33.8]);B=np.array([s*BUSH_R[0],BUSH_R[1]-3.9,BUSH_R[2]]);L=np.linalg.norm(B-A);d=(B-A)/L;n=unit(np.cross(d,Z));up=np.cross(n,d)
        o=[prism(Polygon([(0,-2.8),(L,-1.6),(L,1.6),(0,2.8)]),A+n*q,d,up,.7,.12) for q in(-1.7,-.35,1.)]          # three ribs
        o.append(prism(Polygon([(0,-2.05),(L+.6,-1.85),(L+.6,1.85),(0,2.05)]),A-up*.4,d,-n,.8,.12));o.append(cyl(1.9,-4.6,3.2,(s*BUSH_R[0],BUSH_R[1],BUSH_R[2]),Y,40));return o
    solid(cov,'UNION',[plate(fy,1.5),cyl(6,5,11,(0,OUT_Y,SZ),X,56,.4)]+arm(1)+arm(-1),40)
    solid(cov,'DIFFERENCE',[cyl(5.05,10,14,(0,OUT_Y,SZ),X,48,0),cyl(3.9,8.0,14,(0,OUT_Y,SZ),X,40,0),cyl(5.35,4.95,14,(0,OUT_Y,SZ),-X,48,0)]+[cyl(.62,-6,4,(s*BUSH_R[0],BUSH_R[1],BUSH_R[2]),Y,40,0) for s in(1,-1)],40)
    g=Point(0,0).buffer(5,quad_segs=12).difference(Point(0,0).buffer(3.1,quad_segs=10))      # left bearing adjuster with notches
    for a in np.radians(np.arange(20)*18):g=g.difference(Polygon([(np.cos(a+e)*r,np.sin(a+e)*r) for r,e in((4.3,-.07),(5.3,-.07),(5.3,.07),(4.3,.07))]))
    put('rear_diff_bearing_ring',[prism(g,(10.05,OUT_Y,SZ),Y,Z,.8,.06)],GR)
    lk=(11.04,OUT_Y+5.4,SZ-3.3);put('rear_diff_bearing_lock',[prism(LineString([(-1.4,1.1),(0,0)]).buffer(.55),lk,Y,Z,.18,.03)]+hexbolt((11.22,lk[1],lk[2]),X,1.,1.2,.7,.3),BO)
    for s,n,x in((1,'rear_diff_output_seal',8.65),(-1,'rear_diff_output_seal_r',9.45)):put(n,[ring(3.88,2.0,x,x+1.0,(0,OUT_Y,SZ),s*X,40)],RB)
    many('rear_diff_cover_bolt',[hexbolt((a,fy+1.5+SKEW*a,SZ+b),Y,1.3,2.8) for a,b in COVER_BOLTS])
    put('rear_diff_breather',[rev([(.35,-1.5),(.35,.2),(.75,.25),(.75,1.1),(.5,1.3)],(2.2,fy+3.2,47.1),Z,20)],BO)
    ok,hit,_,_=cov.ray_cast((.46,32,3.06),(0,-1,0));assert ok;py=hit[1]*10+.5     # plug sits on a low boss on the curved cover (estimate)
    solid(cov,'UNION',[cyl(1.6,py-2.2,py,(4.6,0,30.6),Y,28,.1)],40)
    put('rear_diff_filler_plug',hexbolt((4.6,py,30.6),Y,1.7,2.,1.35,.8),BO)
    for s,n in((1,''),(-1,'_r')):
        c=(s*BUSH_R[0],BUSH_R[1],BUSH_R[2]);put('rear_diff_mount_bushing_rear'+n,[ring(3.3,1.92,-2.9,3.1,c,Y,28,.25)],RB)
        put('rear_diff_mount_bolt_rear'+n,hexbolt((c[0],299.45,c[2]),Y,1.8,9.4,1.3,.55),BO)
    put('rear_diff_mount_bushing_front',[ring(3.58,.65,-2.9,2.9,BUSH_F,Z,40,.25)+(0,),ring(1.15,.6,-3.2,3.2,BUSH_F,Z,24,.05)+(1,)],[RB,'steel'])
    put('rear_diff_mount_bolt_front',hexbolt((BUSH_F[0],BUSH_F[1],BUSH_F[2]-3.2),-Z,1.8,9,1.5,.55),BO)
    put('haldex_filler_plug',hexbolt((9.05,HPLUG[0],HPLUG[1]),X,1.3,1.6,1.05,.6),RU)

def coupling():
    y0,y1=CPL;pa=np.radians(PUMP_EAR[1]);PC=np.array(PUMP);FC=np.array(FILT);ea=np.array([np.cos(pa),np.sin(pa)])*PUMP_EAR[0];PE=[PC+ea,PC-ea];fe=np.array([.9,FILT_EAR]);FE=[FC+fe,FC-fe]
    body=unary_union([rr(6.4,5.7,2,(0,SZ+1.2)),Point(0,SZ).buffer(7.6),Point(*PUMP).buffer(3.9),Point(*FILT).buffer(3.7),box(-9,27.5,6.6,37)]+[Point(*p).buffer(1.05) for p in PE+FE]).buffer(.8).buffer(-1.6).buffer(.8)
    fl=unary_union([body]+[Point(*p).buffer(1.3) for p in COUPLING_BOLTS]).buffer(.9).buffer(-.9)
    w=lambda P,ya,yb,b=.25:prism(Polygon(P.exterior),(0,yb,0),X,Z,yb-ya,b,2.5)
    o=put('haldex_coupling_housing',[w(body,y0,y1-1.2)],AL,ang=40)
    solid(o,'UNION',[w(fl,y1-1.6,y1,.15),rev([(5.4,.3),(5.1,-.4),(4.2,-1.1),(4,-1.3),(4,-2.0),(3.85,-2.15)],(0,y0,SZ),Y,40),
        prism(rr(1.8,4.3,.8,(238.6,29.7)),(5,0,0),Y,Z,1.8,.15)]      # face for the control unit
        +[prism(Polygon([(y0+.5,42),(y1-1.8,42),(y1-1.8,45.1),(y0+1.2,45.1),(y0+.5,44.2)]),(x-.22,0,1.3),Y,Z,.44,.1) for x in(-4.6,-2.8,-1,.8,2.6,4.4)],40)   # cooling ribs
    solid(o,'DIFFERENCE',[cyl(3.3,-4,.8,(0,y0,SZ),Y,40,0),cyl(2.42,-3,5.2,(PUMP[0],y0,PUMP[1]),Y,40,0),cyl(2.75,-3,6.4,(FILT[0],y0,FILT[1]),Y,40,0),cyl(1.12,4.4,9,(0,238.6,31.2),X,24,0),cyl(.72,4.8,9,(0,238.6,27.9),X,20,0)],40)
    many('haldex_coupling_bolt',[hexbolt((p[0],y1-1.6,p[1]),-Y,1.3,3.2) for p in COUPLING_BOLTS])
    put('haldex_shaft_seal',[ring(3.28,1.9,-1.95,-1.1,(0,y0,SZ),Y,40,.08)],RB)
    t=np.arange(72)/72*2*np.pi;sp=Polygon([((1.42+.1*np.sign(np.sin(18*a+.1)))*np.cos(a),(1.42+.1*np.sign(np.sin(18*a+.1)))*np.sin(a)) for a in t])
    put('haldex_shaft',[prism(sp,(0,y0+.7,SZ),X,Z,y0+.7-230.4,0),cyl(.95,-2.6,0,(0,230.5,SZ),Y,28)],'steel')
    # pump: comes out forward
    c=(PUMP[0],y0,PUMP[1]);ear=unary_union([Point(0,0).buffer(2.75,quad_segs=12)]+[LineString([(0,0),tuple(s*ea)]).buffer(.78) for s in(1,-1)]).buffer(.4).buffer(-.4)
    ear=ear.difference(unary_union([Point(*(s*ea)).buffer(.32) for s in(1,-1)]))
    R=lambda a:rev([(2.12,a),(2.39,a+.03),(2.39,a+.17),(2.12,a+.2)],c,Y,28,True)+(2,)
    put('haldex_pump',[rev([(1.3,-8.1),(1.9,-7.95),(2.3,-7.5),(2.45,-6.9),(2.45,-.75),(2.35,-.7)],c,Y,40)+(0,),prism(ear,(c[0],y0-.02,c[2]),X,Z,.68,.12)+(1,),
        rev([(2.36,-.1),(2.36,.5),(2.1,.55),(2.1,.85),(2.36,.9),(2.36,1.9),(2.1,1.95),(2.1,2.25),(2.36,2.3),(2.36,2.8),(1.9,2.9),(1.9,3.5)],c,Y,28)+(1,),R(.6),R(2.),
        rev([(1.15,3.45),(1.15,4.6),(.85,4.9)],c,Y,24)+(3,)],['black','steel',RB,'white'])
    many('haldex_pump_screw',[allen((p[0],y0-.7,p[1]),-Y,.48,2.2,.5) for p in PE])
    # filter and its cover
    c=(FILT[0],y0,FILT[1])
    put('haldex_filter',[rev([(.55,.9),(.55,1.4),(2.3,1.45),(2.5,1.6),(2.5,2),(2.25,2.05),(2.25,5.3),(2.5,5.35),(2.5,5.7),(2.3,5.85)],c,Y,28)]+[prism(box(2.2,-.13,2.48,.13),(c[0],y0+5.4,c[2]),np.cos(a)*X+np.sin(a)*Z,-np.sin(a)*X+np.cos(a)*Z,3.4,0) for a in np.arange(14)/14*2*np.pi],PL)
    loz=unary_union([Point(0,0).buffer(3.15,quad_segs=10)]+[Point(*(s*fe)).buffer(.95) for s in(1,-1)]).convex_hull.buffer(.2).buffer(-.2).difference(unary_union([Point(*(s*fe)).buffer(.33) for s in(1,-1)]))
    cv=put('haldex_filter_cover',[prism(loz,(c[0],y0-.02,c[2]),X,Z,1.25,.18)],AL)
    pk=[Polygon([(r*np.cos(a),r*np.sin(a)) for r,A in((2.55,np.linspace(b+.16,b+.88,7)),(.95,np.linspace(b+.72,b+.32,4))) for a in A]).buffer(-.08).buffer(.08) for b in np.arange(6)*np.pi/3]
    solid(cv,'DIFFERENCE',[prism(p,(c[0],y0-.75,c[2]),X,Z,3,0) for p in pk],12);solid(cv,'UNION',[rev([(2.7,-.1),(2.7,.35),(2.45,.4),(2.45,.7),(2.7,.75),(2.7,.88)],c,Y,28)],12)
    put('haldex_filter_cover_seal',[rev([(2.46,.42),(2.73,.46),(2.73,.64),(2.46,.68)],c,Y,28,True)],RB)
    many('haldex_filter_screw',[allen((p[0],y0-1.27,p[1]),-Y,.48,2.6,.5) for p in FE])
    # control unit on the left
    x0,x1,a0,a1,b0,b1=DEM;side=Polygon([(a0+2.2,b0),(a1,b0),(a1,b1),(a0+1,b1),(a0,b1-1.2),(a0,b0+2.6)]).buffer(-.6).buffer(.6);bx=Polygon([(a0+2.6,b0+.5),(a1-.4,b0+.5),(a1-.4,b1-.5),(a0+1.4,b1-.5),(a0+.5,b1-1.5),(a0+.5,b0+2.9)]).buffer(-.3).buffer(.3)
    scr=[(a1-1.1,b0+1.1),(233.6,b1-.95)];inn=side.buffer(-1)
    rib=[prism(Point(a,b).buffer(.28,quad_segs=2),(x1-.05,0,0),Y,Z,.16,0) for a in np.arange(a0+1.6,a1-1,1.4) for b in np.arange(b0+1.4,b1-1.2,1.4) if inn.contains(Point(a,b)) and min(np.hypot(a-p,b-q) for p,q in scr)>1.2]
    put('haldex_dem',[prism(bx,(x0,0,0),Y,Z,x1-x0-.9,.25),prism(side,(x1-1,0,0),Y,Z,1,.25)]+rib+[
        cyl(1.08,-1.3,.1,(x0,238.6,31.2),X,24)+(1,),cyl(.85,-2.2,-1.2,(x0,238.6,31.2),X,24)+(1,),cyl(.68,-1.2,.1,(x0,238.6,27.9),X,20)+(1,)]+[prism(rr(.95,1.25,.25,(q,30.6)),(0,a0+.7,0),X,Z,1.5,.08)+(2,) for q in DEMC],[GR,'steel',PL])
    put('haldex_dem_gasket',[prism(rr(1.8,3.2,.8,(238.6,29.7)).difference(Point(238.6,31.2).buffer(1.14)).difference(Point(238.6,27.9).buffer(.75)),(6.81,0,0),Y,Z,.085,0)],'gasket')
    many('haldex_dem_screw',[allen((x1+.01,p,q),X,.55,4.6,.45,.3) for p,q in scr])
    for q,n in zip(DEMC,('haldex_dem_connector','haldex_pump_connector')):put(n,[prism(rr(.85,1.15,.2),(q,a0-.82,30.6),X,Z,1.9,.1)],'black')
    q=a0-2.65;a,b=DEMC
    put('haldex_pump_cable',[sweep(spline([(b,q,30.5),(b-.1,q-.9,30),(6.6,q-1,27.2),(4,q+1,24.9),(1.5,229.5,24.4),(.1,231.6,25.2),(-.55,232.9,25.6)]),.28,12)],PL)
    put('haldex_dem_cable',[sweep(spline([(a,q,30.6),(a+.2,q-1.2,31.6),(a+.6,q-1,35),(10.9,q+1.5,39.5),(10.8,229,44),(10,236,47.2)]),.5,14)],PL)

def flange():
    a,b,y0,y1=RING;g=Point(0,0).buffer(5.3,quad_segs=11);c=(0,0,SZ)
    for i in range(6):t=np.radians(60*i+30);g=g.difference(Point(4.15*np.cos(t),4.15*np.sin(t)).buffer(.42,quad_segs=5))
    for i in(0,60,180,240):t=np.radians(i);g=g.difference(Point(4.15*np.cos(t),4.15*np.sin(t)).buffer(.3,quad_segs=5))
    g=g.difference(Point(0,0).buffer(1.55,quad_segs=8))
    put('haldex_input_flange',[prism(g,(0,FL_Y+1.1,SZ),X,Z,1.1,.1)+(0,),ring(a,b,y0,y1,c,Y,48,.18)+(0,),rev([(5.28,FL_Y+.1),(5.58,FL_Y+.1),(5.58,FL_Y+1),(5.28,FL_Y+1)],c,Y,44,True)+(1,),
        rev([(1.56,FL_Y+1),(2.4,FL_Y+1),(2.1,FL_Y+1.7),(1.87,FL_Y+2),(1.87,y1+2.3),(1.56,y1+2.3)],c,Y,28,True)+(0,)],[RU,RB])
    put('haldex_flange_nut',[prism(hexa(2.4).difference(Point(0,0).buffer(.96,quad_segs=7)),(0,229.5,SZ),X,Z,1.4,.1),ring(1.52,.97,229.5,229.7,c,Y,28,.04)],BO)

def yoke(B,d,ax):
    """Fork round the joint at B, arms along ax, shaft along d."""
    P=Point(0,0).buffer(1.5,quad_segs=8).union(Polygon([(0,-1.5),(4.4,-1.9),(4.4,1.9),(0,1.5)])).difference(Point(0,0).buffer(.98,quad_segs=8))
    return [prism(P,B+ax*(s*2.6)-unit(np.cross(d,np.cross(ax,d)))*.45,d,np.cross(ax,d),.9,.12)+(1,) for s in(1,-1)]+[cyl(3.0,3.9,5.0,B,d,36,.2)+(1,)]
def prop():
    A=np.array([0,FL_Y,SZ]);B=np.array([0,UJ_Y,CB[1]]);L=np.linalg.norm(B-A);d=(B-A)/L
    put('propshaft_rear',[rev([(2.6,.1),(5.05,.1),(5.18,.25),(5.2,2.9),(5.0,3.1),(3.9,3.15),(3.9,2.3),(2.6,2.3)],A,d,44,True)+(1,),
        rev([(2.2,1.9),(3.85,2.35),(3.85,4.5),(3.2,5.2),(2.45,5.5),(2.45,6.4)],A,d,36)+(1,),bellows(5.55,10.4,2.75,2.05,2.46,1.76,A,d,3,24,.45)+(2,),
        rev([(1.75,8),(1.75,14),(1.95,15),(3.0,18.5),(3.15,19),(3.15,L-9.5),(3.0,L-9),(2.3,L-6.4),(2.2,L-4.5)],A,d,36)+(0,)]+yoke(B,-d,X),['black','steel',RB])
    many('propshaft_joint_bolt',[allen(A+d*3.1+4.15*np.array([np.cos(t),0,np.sin(t)]),d,.62,4.4,.8,.38,.8) for t in np.radians(np.arange(6)*60+30)],'steel')
    e=unit([0,-1.,-.006]);v=np.cross(e,X);c=B+e*(UJ_Y-CB[0]);q=UJ_Y-FRONT_CUT
    put('propshaft_universal_joint',[cyl(.95,-3.1,3.1,B,X,24,.15),cyl(.95,-3.1,3.1,B,v,24,.15),cyl(1.35,-1.35,1.35,B,X,24,.3)],'steel')
    put('propshaft_front',[rev([(2.2,4.5),(2.3,5),(1.8,5.4),(1.8,9.2),(2.1,9.6),(3.0,12.2),(3.15,12.8),(3.15,q),(2.95,q),(2.95,13)],B,e,36)+(0,)]+yoke(B,e,v),['black','steel'])
    feet=[prism(Polygon([(s*a,b) for a,b in[(5.2,3.4),(9.6,6.9),(13.2,6.9),(13.2,7.25),(9.45,7.25),(4.9,3.9)]]),c+Y*2.2,X,Z,4.4,.06)+(0,) for s in(1,-1)]
    put('propshaft_centre_bearing',[ring(6.3,5.95,-1.7,1.7,c,Y,44,.1)+(0,),rev([(5.97,-1.4),(5.2,-1.5),(4.4,-.6),(3.6,-1.2),(3.4,-1.2),(3.4,1.2),(3.6,1.2),(4.4,.2),(5.2,1.5),(5.97,1.4)],c,Y,48,True)+(1,),ring(3.42,1.82,-1,1,c,Y,28,.12)+(2,)]+feet,['black',RB,'steel'])
    many('propshaft_centre_bearing_bolt',[hexbolt((s*12.1,c[1]+t,c[2]+6.9),-Z,1.0,2.6,.95,.38) for s in(1,-1) for t in(-1.15,1.15)])

def shafts():
    p=np.array([DS_IN,OUT_Y,SZ]);q=np.array([DS_OUT,WHEEL[1],WHEEL[2]]);I=p+X*4.5;L=np.linalg.norm(q-I);d=(q-I)/L
    put('drive_shaft_rear',[rev([(1.35,-3.2),(1.35,-.1),(1.9,-.1),(3.1,.15),(4.3,.6),(4.4,.9),(4.4,7.6),(4.3,7.7),(3.4,7.7)],p,X,36)+(0,),
        rev([(1.25,4.5),(1.25,L-1)],I,d,28)+(1,),rev([(3.4,-3.7),(4.2,-3.6),(4.5,-3.3),(4.5,1.2),(4.1,2.1),(2.6,2.9),(1.75,3.2),(1.75,4.4),(1.4,4.5),(1.4,9.6),(1.1,9.9),(1.1,11.1)],q,X,36)+(0,)],['steel','black'],True)
    put('drive_shaft_rear_boot_inner',[bellows(2.2,11.5,4.95,1.6,4.75,1.27,I,d,5)],RB,True);put('drive_shaft_rear_boot_outer',[bellows(2.5,11.5,5.05,1.6,4.85,1.27,q,-d,5)],RB,True)
    put('drive_shaft_rear_clamps',[ring(r+.13,r+.01,t-.3,t+.3,c,e,24,.03) for c,e,t,r in((I,d,2.7,4.95),(I,d,11.03,1.6),(q,-d,3.0,5.05),(q,-d,11.03,1.6))],'steel',True)

def subframe():
    half=[(0,238),(16,238.6),(24,240.5),(33,242),(43,238.6),(50,234.8),(56,232.4),(57,239.8),(51.5,244.5),(45,250.5),(39.5,257),(36.2,264),(35.6,271),(37.6,278),(44.2,283.4),(41,291),(33,285.6),(26,283.8),(18,286.4),(9,290.4),(0,290.6)]
    eye=[(SF_F,4.7,3.75),(SF_R,4.3,3.35)];both=lambda f:[f(s,e) for e in eye for s in(1,-1)]
    half=[(max(0,a),b) for a,b in spline(half,3)]
    P=Polygon(half+[(-a,b) for a,b in half[:0:-1]]).buffer(0).buffer(-2.2).buffer(4.4).buffer(-2.2).union(unary_union(both(lambda s,e:Point(s*e[0][0],e[0][1]).buffer(e[1],quad_segs=10)))).buffer(1).buffer(-1)
    H=[LineString([(-5,273),(5,273)]).buffer(3.4)]
    for s in(1,-1):H+=[LineString([(s*17,268),(s*23.5,268)]).buffer(2.1),Polygon([(s*27.5,252.5),(s*34,249.5),(s*30.5,259)]).buffer(.9),Point(s*21.4,253).buffer(2.1)]
    P=P.difference(unary_union(H));bore=unary_union(both(lambda s,e:Point(s*e[0][0],e[0][1]).buffer(e[2],quad_segs=12)))
    keep=unary_union(both(lambda s,e:Point(s*e[0][0],e[0][1]).buffer(e[1]))+[Point(BUSH_F[0],BUSH_F[1]).buffer(2.6)]);Q=P.buffer(-.75).difference(keep).buffer(-.35).buffer(.35)
    P,Q=[shapely.segmentize(shapely.simplify(q,.05),3.4) for q in(P.difference(bore),Q)];h=SF_Z[1]-SF_Z[0];Q=shapely.MultiPolygon([q for q in(Q.geoms if Q.geom_type!='Polygon' else [Q]) if q.area>8]);A=offs(P,.2)
    pt=lambda p,t:[(a,b,t) for a,b in p];V,F=walls([(P,0),(P,h-.2),(A,h)],pt)
    for p,z,s in((tri(A,4.5),h,1),(tri(P.difference(Q)),0,-1),(tri(Q,4.5),h-.8,-1)):k=len(V);V=V+pt(p[0],z);F=F+[tuple(k+i for i in t[::s]) for t in p[1]]
    for q in Q.geoms:v,f=walls([(q,0),(q,h-.8)],pt);k=len(V);V=V+v;F=F+[tuple(k+i for i in t[::-1]) for t in f]
    def drop(V):     # high in the middle, comes down to the four bushings
        r=np.abs(V[:,0]);k=np.clip((V[:,1]-250)/34,0,1);k=k*k*(3-2*k);t=np.clip((r-27+3*k)/(18-7*k),0,1);t=t*t*(3-2*t);V[:,2]+=SF_Z[0]-t*(SF_Z[0]-(SF_F[2]-h/2));return V
    V,F=fix(V,F);put('rear_subframe',[(drop(V),F),cyl(2.1,0,SF_Z[1]-1.2-BUSH_F[2]-3.25,(BUSH_F[0],BUSH_F[1],BUSH_F[2]+3.25),Z,28)],'subframe',ang=38)      # with a plain post down to the front diff bushing
    # bracket for the diff's rear bushings: plain, estimate
    bx=BUSH_R[0];br=put('rear_subframe_diff_bracket',[prism(rr(17,1.3,.6,(0,48.85)),(0,299.4,0),X,Z,11.2,.25)],'subframe')
    solid(br,'UNION',[prism(Polygon([(s*bx-2.6,48.5),(s*bx-1.6,31.3),(s*bx+1.6,31.3),(s*bx+2.6,48.5)]).buffer(-.5).buffer(1),(0,299.4,0),X,Z,.75,.15) for s in(1,-1)]);solid(br,'DIFFERENCE',[cyl(.62,285,305,(s*bx,0,BUSH_R[2]),Y,20,0) for s in(1,-1)])
    many('rear_subframe_diff_bracket_bolt',[hexbolt((x,289.6,47.5),-Z,1.5,4.5,1.2,.45) for x in(-7,7)])
    for c,r,b,n in((SF_F,4.7,3.75,'front'),(SF_R,4.3,3.35,'rear')):
        put('rear_subframe_bushing_'+n,[ring(b-.12,1.3,-2.6,2.6,c,Z,44,.3)+(0,),ring(1.75,.75,-3,3,c,Z,28,.08)+(1,)],[RB,'steel'],True)
        put('rear_subframe_bolt_'+n,hexbolt((c[0],c[1],c[2]-3),-Z,2.1,11,2.4,.68),BO,True)

def build():
    diff();coupling();flange();prop();shafts();subframe()
