"""Body of the XC70: the base mesh ("volvo v70", Dennis Andersson, CC-BY 4.0) cut into parts, refined, with rolled edges, dark lining and tinted glass.
Photos: DSC03341..3355, 3496 (right), 3390..3418 (left), 3520..3565 (roof, rails, windows), 3376, 3383 (front, wipers), 3425..3474 (rear), 3726, 3733 (door gaps, sill).
Shape and part borders: from the base mesh, unchanged. The photos show no sunroof, so the V70 sunroof panel is closed and part of the roof.
ESTIMATES (cm): edge roll 1.2 deep, radius .18; panel gap .4; glass .25 below the frame; black window seal .7 wide; bulkhead and dash top (plain sheets,
until the interior is built); moulding ends .25 longer so the gap fits; dark sheet behind the tail lamps; fuel flap 18.8 x 15.7 (scan view preview/ortho_right.png), corner 2; key lock 1.1 across, place from DSC03404; black line round the handles .34 wide; rail foot in the middle 12.4 long, slot 4.6; glass tint; windscreen aerial."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import MultiPoint,Polygon,box
import kit
REPLACES=()
kit.MAT.setdefault('lining',((.02,.02,.022),0,.85,1))
kit.MAT.setdefault('glass_light',((.05,.075,.07),0,.04,.38))
kit.MAT.setdefault('glass_dark',((.006,.007,.008),0,.04,.93))
kit.MAT.setdefault('mirror_cover',((.022,.018,.018),.1,.22,1))
GAP,ROLL,DEEP=.4,.18,1.2
SRC=('xbody','xfdr','green_xbdr','xfdmld','xbdrmld','xhood','xhatch','xwind','xwndt','xwndtrm','xrwtrm','xfdwtrm','dkgreyxbdr','dkgryxgaps','greenxgaps','whitexgaps','flblckxgps','flblckxbdr','xsnrf','xbodtrm')
def comps(n,F):
    p=np.arange(n)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for t in F:
        a=f(t[0])
        for b in t[1:]:p[f(b)]=a
    return np.array([f(i) for i in range(n)])
def read(n):
    o=bpy.data.objects['b_'+n];return np.array([v.co*10 for v in o.data.vertices],float),[tuple(p.vertices) for p in o.data.polygons]
def label(n,lo,hi,s):
    """part name of one loose piece of a base object; s = '' left, '_r' right"""
    if n=='xbody':return 'fender_front'+s if lo[2]<50 and lo[0]*hi[0]>0 else 'body_shell'
    if n=='xsnrf' or (n=='flblckxgps' and lo[1]>120 and hi[1]<180):return 'body_shell'
    if n in('flblckxgps','dkgryxgaps','greenxgaps','whitexgaps'):return 'gap'
    if n=='xfdr':return 'door_front'+s
    if n in('green_xbdr','flblckxbdr'):return 'door_rear'+s
    if n in('xfdmld','xbdrmld'):
        d='door_front' if n=='xfdmld' else 'door_rear';return d+('_moulding' if hi[2]>50 else '')+s
    if n=='xbodtrm':return 'sill'+s
    if n=='xwind':
        if lo[0]*hi[0]<0:return 'tailgate_glass' if lo[1]>300 else 'windscreen'
        return ('door_front_glass' if hi[1]<171 else 'door_rear_glass' if hi[1]<250 else 'side_glass_rear')+s
    return {'xhood':'bonnet','xhatch':'tailgate','xwndt':'windscreen_trim','xwndtrm':'windscreen_trim','xrwtrm':'side_glass_rear_trim'+s,'xfdwtrm':'door_front_window_trim'+s,'dkgreyxbdr':'door_rear_window_trim'+s}[n]
def kind(l):return 'glass' if 'glass' in l and 'trim' not in l or l=='windscreen' else 'trim' if 'trim' in l or l.startswith('sill') else 'gap' if l=='gap' else 'mould' if 'moulding' in l else 'paint'
unit=lambda a:a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
class Skin:
    """all body pieces welded into one triangle net: P points, T corners, C corner normals (index in N), L part of each triangle, B black faces (lower door edge under the cladding)"""
    def __init__(s):
        P=[];T=[];L=[];B=[]
        for n in SRC:
            V,F=read(n);c=comps(len(V),F);k=len(P);nm={}
            for r in np.unique(c):
                q=V[c==r];nm[r]=label(n,q.min(0),q.max(0),'_r' if q[:,0].mean()<0 else '')
            P+=V.tolist()
            for f in F:
                for i in range(1,len(f)-1):T.append((k+f[0],k+f[i],k+f[i+1]));L.append(nm[c[f[0]]]);B.append(n in('xfdmld','xbdrmld') and 'moulding' not in L[-1])
        P=np.array(P);T=np.array(T);_,i,v=np.unique(np.round(P/.02).astype(int),axis=0,return_index=True,return_inverse=True);P=P[i];T=v.ravel()[T]
        g=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);s.P=P;s.T=T[g];s.L=np.array(L)[g];s.B=np.array(B)[g];s.stitch();s.normals()
        s.P0,s.T0,s.L0,s.N0=s.P,s.T,s.L,s.N[s.C]
    def stitch(s):
        """drop needle triangles that lie doubled on an edge which already joins two others (one in the tailgate glass)"""
        u,fe=s.edges();k=np.bincount(fe.ravel(),minlength=len(u));q=s.P[s.T];e=np.linalg.norm(q-np.roll(q,-1,1),axis=2);h=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/e.max(1)
        bad=(h<.05)&(k[fe].max(1)>2)&((k[fe]==1).sum(1)==2);s.T,s.L,s.B=s.T[~bad],s.L[~bad],s.B[~bad]
    def edges(s):
        E=np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]);u,inv=np.unique(np.sort(E,1),axis=0,return_inverse=True);return u,inv.ravel().reshape(3,-1).T
    def normals(s,ang=42):
        P,T=s.P,s.T;fn=unit(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]));G=np.array([{'glass':1,'trim':2}.get(kind(l),0) for l in s.L])
        n=len(T);p=np.arange(3*n)
        def f(a):
            while p[a]!=a:p[a]=p[p[a]];a=p[a]
            return a
        u,fe=s.edges();H=[[] for _ in u]
        for t in range(n):
            for j in range(3):H[fe[t,j]].append(t)
        s.sharp=np.zeros(len(u),bool)
        for e,ts in enumerate(H):
            for i in range(len(ts)):
                for j in range(i):
                    a,b=ts[i],ts[j]
                    if G[a]!=G[b]:continue
                    if fn[a]@fn[b]<np.cos(np.radians(ang)):s.sharp[e]=True;continue
                    for w in u[e]:p[f(3*a+list(T[a]).index(w))]=f(3*b+list(T[b]).index(w))
        r=np.array([f(i) for i in range(3*n)]);_,c=np.unique(r,return_inverse=True);s.C=c.ravel().reshape(n,3)
        A=np.zeros((c.max()+1,3))
        for j in range(3):
            a=unit(P[T[:,(j+1)%3]]-P[T[:,j]]);b=unit(P[T[:,(j+2)%3]]-P[T[:,j]]);np.add.at(A,s.C[:,j],fn*np.arccos(np.clip((a*b).sum(1),-1,1))[:,None])
        s.N=unit(A)
    def feature(s,u,fe):
        """edges that carry a line: part borders, open borders and sharp folds"""
        n=len(u);ids={l:i for i,l in enumerate(np.unique(s.L))};l=np.array([ids[x] for x in s.L]);lo=np.full(n,999);hi=np.full(n,-1);k=np.zeros(n,int)
        for j in range(3):np.minimum.at(lo,fe[:,j],l);np.maximum.at(hi,fe[:,j],l);np.add.at(k,fe[:,j],1)
        return (lo!=hi)|(k!=2)|s.sharp
    def refine(s,tol):
        P,T,C,N=s.P,s.T,s.C,s.N;u,fe=s.edges();ft=s.feature(u,fe);a,b=u.T;m=(P[a]+P[b])/2
        # curved surface (PN triangle) midpoint, mean over the triangles at the edge
        S=np.zeros((len(u),3));k=np.zeros(len(u));nm={}
        for j in range(3):
            i0,i1=T[:,j],T[:,(j+1)%3];n0,n1=N[C[:,j]],N[C[:,(j+1)%3]];e=P[i1]-P[i0];d=(-(e*n0).sum(1)[:,None]*n0+(e*n1).sum(1)[:,None]*n1)/8;np.add.at(S,fe[:,j],d);np.add.at(k,fe[:,j],1)
        S/=k[:,None]
        # lines: circle through neighbours
        nb={}
        for i in np.nonzero(ft)[0]:nb.setdefault(a[i],[]).append(i);nb.setdefault(b[i],[]).append(i)
        def tang(v,i):
            w=b[i] if a[i]==v else a[i];d=P[w]-P[v];l=np.linalg.norm(d);best=None
            for j in nb[v]:
                if j==i:continue
                x=b[j] if a[j]==v else a[j];g=P[v]-P[x];c=(g@d)/(l*np.linalg.norm(g)+1e-9)
                if c>.8 and(best is None or c>best[0]):best=(c,g)
            if best is None:return d/l
            g=best[1];q=np.linalg.norm(g)
            if l>2*q:return d/l          # a long straight run beside a short piece of arc stays straight
            if q>2*l:return g/q
            t=d/l*q+g/q*l;return t/np.linalg.norm(t)
        for i in np.nonzero(ft)[0]:l=np.linalg.norm(P[b[i]]-P[a[i]]);S[i]=l/8*(tang(a[i],i)+tang(b[i],i))   # tang points along the edge, away from its own end
        l=np.linalg.norm(P[b]-P[a],axis=1);h=np.linalg.norm(S,axis=1);cap=.12*l
        flat=np.zeros(len(u),bool);mo=np.array(['moulding' in q for q in s.L])
        for j in range(3):flat[fe[mo,j]]=True      # mouldings and handle cups are flat faces with folds: long diagonals must not bulge there
        for y0,z0 in((0,0),(90.85,2.8)):flat|=(m[:,1]>133+y0)&(m[:,1]<160+y0)&(m[:,2]>81.5+z0)&(m[:,2]<97+z0)&(abs(m[:,0])>80)
        flat&=~ft;cap[flat]=.004*l[flat];S*=np.minimum(1,cap/(h+1e-9))[:,None];cut=(h>tol)&(l>.5)
        mid=np.full(len(u),-1);mid[cut]=len(P)+np.arange(cut.sum());P=np.r_[P,(m+S)[cut]];NN=list(N);key={}
        def nmid(c0,c1,e):
            q=(min(c0,c1),max(c0,c1),e)
            if q not in key:
                d=s.P[u[e,1]]-s.P[u[e,0]];h=N[c0]+N[c1];r=h-1.0*(h@d)/(d@d)*d*1.0;key[q]=len(NN);NN.append(r/(np.linalg.norm(r)+1e-12))
            return key[q]
        T2=[];C2=[];L2=[];B2=[];sh=set()
        for t in range(len(T)):
            v=T[t];c=C[t];M=[mid[fe[t,j]] for j in range(3)];q=[nmid(c[j],c[(j+1)%3],fe[t,j]) if M[j]>=0 else -1 for j in range(3)];z=sum(x>=0 for x in M)
            pt=[(v[j],c[j]) for j in range(3)];mm=[(M[j],q[j]) for j in range(3)]
            if z==0:o=[pt]
            elif z==3:o=[(pt[0],mm[0],mm[2]),(mm[0],pt[1],mm[1]),(mm[2],mm[1],pt[2]),(mm[0],mm[1],mm[2])]
            elif z==1:
                j=next(x for x in range(3) if M[x]>=0);A,D,E=pt[j],pt[(j+1)%3],pt[(j+2)%3];o=[(A,mm[j],E),(mm[j],D,E)]
            else:
                j=next(x for x in range(3) if M[x]<0);A,D,E=pt[j],pt[(j+1)%3],pt[(j+2)%3];x,y=mm[(j+1)%3],mm[(j+2)%3]   # A-D whole, x on D-E, y on E-A
                o=[(y,x,E)]+([(A,D,x),(A,x,y)] if np.linalg.norm(P[A[0]]-P[x[0]])<np.linalg.norm(P[D[0]]-P[y[0]]) else [(A,D,y),(D,x,y)])
            for w in o:T2.append([i[0] for i in w]);C2.append([i[1] for i in w]);L2.append(s.L[t]);B2.append(s.B[t])
        so={}
        for i in np.nonzero(s.sharp)[0]:
            if mid[i]<0:so[tuple(u[i])]=1
            else:
                for x in u[i]:so[tuple(sorted((int(x),int(mid[i]))))]=1
        s.P,s.T,s.C,s.N,s.L,s.B=P,np.array(T2),np.array(C2),np.array(NN),np.array(L2),np.array(B2);u,_=s.edges();s.sharp=np.array([tuple(map(int,x)) in so for x in u])
def mesh(name,V,F,CN,mats,mi):
    """object with a normal for every face corner"""
    o=bpy.data.objects.get(name)
    if o:bpy.data.objects.remove(o)
    V=np.asarray(V,float);F=[tuple(map(int,f)) for f in F];us=np.unique(np.concatenate([np.array(f) for f in F]));re=np.full(len(V),-1);re[us]=np.arange(len(us))
    me=bpy.data.meshes.new(name);me.from_pydata((V[us]/10).tolist(),[],[tuple(int(re[i]) for i in f) for f in F])
    for m in mats:me.materials.append(kit.mat(m))
    me.polygons.foreach_set('material_index',np.asarray(mi,'i4'));me.polygons.foreach_set('use_smooth',[True]*len(F));me.update()
    if len(me.loops)==sum(map(len,F)):me.normals_split_custom_set([tuple(map(float,x)) for f in CN for x in f])
    else:print('BAD FACES',name)
    o=bpy.data.objects.new(name,me);kit.coll().objects.link(o);return o
def border(T,N,P):
    """open edges of a piece: per corner point the way out of the panel, in its surface, and its normal"""
    d={}
    for t in range(len(T)):
        for j in range(3):d[(T[t,j],T[t,(j+1)%3])]=(t,j)
    E=[(a,b,t,j) for (a,b),(t,j) in d.items() if (b,a) not in d];o={};n={}
    for a,b,t,j in E:
        e=unit(P[b]-P[a])
        for v,q in((a,N[t,j]),(b,N[t,(j+1)%3])):
            x=unit(np.cross(e,q));o.setdefault(v,[]).append(x);n.setdefault(v,[]).append(q)
    O={};M={}
    for v in o:
        s=unit(np.sum(o[v],0));c=max(.6,min(float(s@x) for x in o[v]));O[v]=s/c;M[v]=unit(np.sum(n[v],0))
    return E,O,M
def split(K):
    """parts out of the net"""
    P=K.P;E,O,M=border(K.T[K.L=='gap'],K.N[K.C[K.L=='gap']],P);gv=set(O);ge={frozenset((a,b)) for a,b,_,_ in E}
    q=np.array([P[a]*(1-t)+P[b]*t for a,b,_,_ in E for t in(0,.25,.5,.75)]);side={}
    owner={}
    for t in range(len(K.T)):
        l=K.L[t]
        if l=='gap':continue
        for j in range(3):
            k=frozenset((K.T[t,j],K.T[t,(j+1)%3]))
            if k in ge:owner[k]=l
    own=np.array([k in owner for k in(frozenset((a,b)) for a,b,_,_ in E) for _ in range(4)])
    full={frozenset((K.T[t,j],K.T[t,(j+1)%3])) for t in range(len(K.T)) if kind(K.L[t])in('glass','trim','mould') for j in range(3)}
    for l in sorted(set(K.L)):
        k=kind(l);S=K.L==l;T=K.T[S];CN=K.N[K.C[S]];E,O,M=border(T,CN,P)
        if k=='gap':
            V=P.copy()
            for v in O:V[v]=P[v]+O[v]*.35
            vn=np.zeros_like(P)
            for j in range(3):np.add.at(vn,T[:,j],CN[:,j])
            fc=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);yc=P[T][:,:,1].mean(1);ok=~((abs(unit(fc)[:,1])>.7)&(yc>90)&(yc<270));T,CN=T[ok],CN[ok]      # end faces of the mouldings are not part of the gap
            pt=np.array([kind(x)=='paint' for x in K.L]);pn=np.zeros_like(P)        # outward is where the paint beside the gap faces: the base mesh has gap faces turned inside out (bonnet)
            for j in range(3):np.add.at(pn,K.T[pt][:,j],K.N[K.C[pt]][:,j])
            pi=np.unique(K.T[pt]);u=np.unique(T);near=pi[np.array([np.argmin(((P[pi]-P[v])**2).sum(1)) for v in u])];flip=np.zeros(len(P),bool);flip[u]=(vn[u]*pn[near]).sum(1)<0
            vn[flip]*=-1;ft=flip[T].sum(1)>1;T=T.copy();CN=CN.copy();T[ft]=T[ft][:,::-1];CN[ft]=-CN[ft][:,::-1];print('gap points turned outward',flip.sum(),'of',len(u))
            V=V-unit(vn)*(DEEP-.1);mesh('panel_gap_back',V,T,CN,['lining'],[0]*len(T));continue
        if k=='glass':
            V=P.copy();vn=np.zeros_like(P)
            for j in range(3):np.add.at(vn,T[:,j],CN[:,j])
            vn=unit(vn);V=V-vn*.25
            for v in O:V[v]=V[v]+O[v]*.2
            mesh(l,V,T,CN,['glass_light' if l.startswith(('windscreen','door_front')) else 'glass_dark'],[0]*len(T))
            if l.startswith('door'):seal(l,E,O,M,P)
            continue
        ed={}
        for v in O:ed[v]=[]
        wid={}
        for a,b,_,_ in E:
            f=frozenset((a,b));c='gap' if f in ge else 'join' if f in full else 'open'
            for v,w in((a,b),(b,a)):ed[v].append((w,c))
        for v in O:
            c={x for _,x in ed[v]}
            if 'gap' in c:
                d=q-P[v];r=np.linalg.norm(d,axis=1);g=((d@unit(O[v]))>.85*r)&(r>.08)&(r<2.5)
                if g.any():
                    i=np.argmin(np.where(g,r,9));w=r[i];wid[v]=np.clip((w-GAP)/2 if own[i] else w-GAP,-.2,.6)
        for _ in range(12):
            for v in O:
                if any(c=='gap' for _,c in ed[v]) and v not in wid:
                    z=[wid[w] for w,_ in ed[v] if w in wid]
                    if z:wid[v]=np.mean(z)
        for _ in range(3):wid={v:.5*wid[v]+.5*np.mean([wid.get(w,wid[v]) for w,_ in ed[v]]) for v in wid}
        V=P.copy()
        if k=='mould':       # its end faces move out until the gap is right
            for t in range(len(T)):
                for j in range(3):
                    if abs(CN[t,j,1])>.8:V[T[t,j]]=P[T[t,j]]+unit(CN[t,j])*.25
        VV=[];F=[tuple(t) for t in T];FN=[c for c in CN];mt=[1 if x else 0 for x in K.B[S]]
        small=k in('trim','mould');dp=.5 if small else DEEP
        ring={};turned={}
        for v in O:
            r=.07 if small else .1 if all(c=='join' for _,c in ed[v]) and any(f in full for f in()) else ROLL
            if k=='paint' and all(c=='join' for _,c in ed[v]) and P[v][2]<70:r=.08
            e=wid.get(v,0.);n=M[v];o=O[v];turned[v]=k=='mould' and abs(n[1])>.7
            if turned[v]:ring[v]=len(P)+len(VV);VV+=[V[v]+o*.3,V[v]+o*.6,V[v]+o*.9];continue
            V[v]=P[v]+o*(e-r);ring[v]=len(P)+len(VV)
            VV+=[P[v]+o*(e-.3*r)-n*.3*r,P[v]+o*e-n*(r+.1),P[v]+o*e-n*dp]
        for a,b,t,j in E:
            na,nb=M[a],M[b];oa,ob=unit(O[a]),unit(O[b]);A,B_=ring[a],ring[b]
            na0,nb0=CN[t,j],CN[t,(j+1)%3];R=[((a,na0),(b,nb0)),((A,unit(na+oa)),(B_,unit(nb+ob))),((A+1,oa),(B_+1,ob)),((A+2,oa),(B_+2,ob))]
            if turned[a] and turned[b]:R=[((x[0],na),(y[0],nb)) for x,y in R]
            for i in range(3):
                (p0,m0),(p1,m1)=R[i];(p3,m3),(p2,m2)=R[i+1];F.append((p1,p0,p3,p2));FN.append((m1,m0,m3,m2));mt.append((1 if K.B[S][t] else 0) if i<2 or small else 2)
        if k=='paint':       # dark inner sheet, on the unrefined net
            S0=(K.L0==l)|(K.L0==(l[:-2]+'_moulding_r' if l.endswith('_r') else l+'_moulding'));T0=K.T0[S0];C0=K.N0[S0];vn=np.zeros_like(K.P0)
            for j in range(3):np.add.at(vn,T0[:,j],C0[:,j])
            vn=unit(vn);Q=K.P0-vn*(DEEP+.05);k0=len(P)+len(VV)
            E0,O0,_=border(T0,C0,K.P0)
            for v in O0:Q[v]=Q[v]+O0[v]*(wid.get(v,0.)+.03)
            if l.startswith('door'):   # cup of the handle and moulding: straight inward, so the sheet cannot cut through the walls of the cup
                y0=0 if 'front' in l else 90.85;z0=0 if 'front' in l else 2.8;X=K.P0;w=(X[:,1]>132+y0)&(X[:,1]<161+y0)&(X[:,2]>81+z0)&(X[:,2]<97+z0)|(X[:,2]>50)&(X[:,2]<72);w&=~np.isin(np.arange(len(X)),list(O0));Q[w]=X[w]-np.sign(X[w][:,:1])*[1.3,0,0]
            VV+=Q.tolist();F+=[(k0+t[0],k0+t[2],k0+t[1]) for t in T0];FN+=[(-c[0],-c[2],-c[1]) for c in C0];mt+=[2]*len(T0)
        m='plastic' if k=='trim' else 'paint'
        mesh(l,np.r_[V,np.array(VV)],F,FN,[m,'black','lining'],mt)
def mirrored(n):
    """right-hand part as the exact mirror of the left one, so the gaps are the same on both sides"""
    o=bpy.data.objects[n];me=o.data;V=np.array([v.co[:] for v in me.vertices])*[-10,10,10];c=np.array([x.vector[:] for x in me.corner_normals])*[-1,1,1]
    mesh(n+'_r',V,[tuple(p.vertices)[::-1] for p in me.polygons],[c[list(p.loop_indices)][::-1] for p in me.polygons],[m.name.replace('xc70_','') for m in me.materials],[p.material_index for p in me.polygons])
def seal(l,E,O,M,P):
    """black rubber round a door window"""
    VV=[];r={}
    for v in O:
        n,o=M[v],O[v];r[v]=len(VV);VV+=[P[v]+o*.15-n*.12,P[v]-o*.55-n*.12,P[v]-o*.68-n*.17,P[v]-o*.7-n*.3]
    F=[];N=[]
    for a,b,_,_ in E:
        A,B=r[a],r[b];na,nb=M[a],M[b];oa,ob=unit(O[a]),unit(O[b]);R=[(na,nb),(na,nb),(unit(na-oa),unit(nb-ob)),(-oa,-ob)]
        for i in range(3):F.append((A+i,B+i,B+i+1,A+i+1));N.append((R[i][0],R[i][1],R[i+1][1],R[i+1][0]))
    mesh(l.replace('glass','window_seal'),VV,F,N,['black'],[0]*len(F))
def solid(n,name,m,tol=.02,ang=42,levels=2,pick=None,sides=True):
    """a base part on its own: refined, left and right apart"""
    V,F=read(n);c=comps(len(V),F);out={}
    for r in np.unique(c):
        q=V[c==r];nm=pick(q.min(0),q.max(0)) if pick else name
        if nm is None:continue
        if sides and abs(q[:,0].mean())>1:nm+='_r' if q[:,0].mean()<0 else ''
        out.setdefault(nm,set()).add(r)
    for nm,rs in out.items():
        T=np.array([(f[0],f[i],f[i+1]) for f in F if c[f[0]] in rs for i in range(1,len(f)-1)]);K=Skin.__new__(Skin);K.P,K.T,K.L,K.B=V,T,np.array(['part']*len(T)),np.zeros(len(T),bool);K.normals(ang)
        for _ in range(levels):K.refine(tol)
        mesh(nm,K.P,K.T,K.N[K.C],[m],[0]*len(K.T))
def surface(names):
    V=[];F=[]
    for n in names:
        o=bpy.data.objects[n];k=len(V);V+=[v.co*10 for v in o.data.vertices];F+=[[i+k for i in p.vertices] for p in o.data.polygons if p.material_index<2]
    return BVHTree.FromPolygons(V,F)
def extras():
    # fuel flap, right side only
    T=surface(['body_shell'])
    def mp(d):
        def g(y,z):
            y=np.asarray(y,float);z=np.asarray(z,float);return np.array([(T.ray_cast(Vector((-150,a,b)),Vector((1,0,0)))[0] or Vector((-88,a,b)))-Vector((d,0,0)) for a,b in zip(y.ravel(),z.ravel())])
        return g
    f=box(*FLAP).buffer(-2).buffer(2)
    kit.panel('fuel_flap_gap',mp(.02),f.buffer(.3),'black',mirror=False,r=0,rim=0,bev=.02,step=2,seg=.6);kit.panel('fuel_flap',mp(.07),f,'paint',mirror=False,r=0,rim=.06,bev=.05,step=2,seg=.6)
    # key lock in the driver's door (left)
    D=surface(['door_front']);p=D.ray_cast(Vector((150,*LOCK)),Vector((-1,0,0)))[0]
    V,F=kit.lathe([(.01,.1),(.42,.1),(.55,.02),(.58,-.3)],tuple(p),n=28);kit.obj('door_front_key_lock',V,[f[::-1] for f in F],'steel');bpy.data.objects['door_front_key_lock'].data.set_sharp_from_angle(angle=.6)
    kit.obj('door_front_key_slot',[(p.x+.12,p.y+a,p.z+b) for a,b in((-.06,-.25),(.06,-.25),(.06,.25),(-.06,.25))],[(0,1,2,3)],'black')
    # aerial on the windscreen, top right (DSC03376, 3523)
    W=surface(['windscreen']);h,nn=W.ray_cast(Vector((-48,-100,131.5)),Vector((0,1,0)))[:2]
    if h:
        n=np.array(nn);n*=-np.sign(n[1]) if n[1] else 1;h=np.array(h);A=[]
        def rod(p,q,r):
            t=unit(q-p);x=unit(np.cross(t,[1,0,.2]));y=np.cross(t,x);a=np.arange(14)/14*2*np.pi;R=[c+x*r*k*np.cos(w)+y*r*k*np.sin(w) for c,k in((p,1),(q-t*.1,1),(q,.6)) for w in a]
            A.append((R+[q],[(i*14+j,i*14+(j+1)%14,(i+1)*14+(j+1)%14,(i+1)*14+j) for i in range(2) for j in range(14)]+[(28+j,28+(j+1)%14,42) for j in range(14)]))
        rod(h-n*.1,h+n*.6,1.3);rod(h+n*.5,h+n*2.4,.4);k=h+n*2.2;rod(k,k+unit(np.array([0,-.15,1.]))*5.5,.3);kit.obj('windscreen_aerial',*kit.join(A),'black');bpy.data.objects['windscreen_aerial'].data.set_sharp_from_angle(angle=.6)
FLAP=(302,78.9,320.8,94.6);LOCK=(154.9,89.3)
def cabin():
    """plain dark sheets that close the cabin at the front and below, until the real interior is built"""
    X=np.linspace(-1,1,17);w=np.interp
    R=[(24.,96.),(30,95.5),(45,95.2),(62,95),(68,92.5),(70,86),(66,72),(52,55),(44,38),(42,31)]
    G=np.array([[(x*(70 if z>90 else 78 if z>60 else 80),y+(1-min(1,max(0,(z-50)/40)))*0+x*x*(13 if z>90 else 5),z) for x in X] for y,z in R]);kit.grid('cabin_bulkhead',G,'lining')
def lamp_backs(K):
    """dark sheet between the rear edge of the body and the tailgate, behind the tail lamps"""
    def edge(f):
        S=np.array([f(l) for l in K.L]);T=K.T[S];E,O,M=border(T,K.N[K.C[S]],K.P);return K.P[list(O)]
    A=edge(lambda l:l=='body_shell');A=A[(A[:,0]>55)&(A[:,1]>338)];B=edge(lambda l:l in('tailgate','tailgate_glass'));B=B[B[:,0]>48];Z=np.linspace(75,140,27);G=[]
    A=A[np.argsort(A[:,2])];B=B[np.argsort(B[:,2])]
    for z in Z:
        a=A[np.argsort(abs(A[:,2]-z))[:3]].mean(0);b=B[np.argsort(abs(B[:,2]-z))[:3]].mean(0);a=np.array([a[0]-1.5,a[1]-.6,z]);b=np.array([b[0]-.6,b[1]-1.5,z]);c=np.array([b[0]+1.,a[1]+1.,z]);G.append([a,(a+c)/2,c,(b+c)/2,b])
    G.append([q+[-3.5,-5,2.5] for q in G[-1]])      # top edge runs forward under the roof lining
    kit.grid('tail_lamp_back',np.array(G),'lining',mirror=True)
def outlines(K):
    """thin black line round the handle cups, over the groove of the base mesh"""
    P,T=K.P0,K.T0;q=P[T];e=np.linalg.norm(q-np.roll(q,1,1),axis=2).max(1);h=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/e;c=q.mean(1)
    for nm,y0,z0 in(('door_front',0,0),('door_rear',90.85,2.8)):
        S=K.L0==nm;S&=(h<.1)&(c[:,1]>132+y0)&(c[:,1]<161+y0)&(c[:,2]>81+z0)&(c[:,2]<97+z0);F=T[S];g=comps(len(P),F);G=[P[np.unique(F[g[F[:,0]]==r])] for r in np.unique(g[F[:,0]])];V=max(G,key=lambda v:np.ptp(v[:,1])*np.ptp(v[:,2]))
        f=MultiPoint(V[:,1:]).convex_hull.simplify(.03).buffer(-.12);A=np.array(f.exterior.coords)[:-1]
        for _ in range(3):A=np.stack([.75*A+.25*np.roll(A,-1,0),.25*A+.75*np.roll(A,-1,0)],1).reshape(-1,2)
        f=Polygon(A);n=96;W=[f.buffer(d).exterior for d in(.17,.0,-.17)];t0=f.centroid;R=[]
        for w in W:
            w=np.array([w.interpolate(i/960,normalized=True).coords[0] for i in range(960)]);a=np.arctan2(w[:,1]-t0.y,w[:,0]-t0.x);tt=np.linspace(-np.pi,np.pi,960,False);R.append(w)
        base=R[1][::10];out=[]
        for w in R:d=np.linalg.norm(w[None]-base[:,None],axis=2);out.append(w[d.argmin(1)])
        for sfx,sg in(('',1),('_r',-1)):
            B=surface([nm+sfx]);v=[]
            for w,d in zip(out,(.07,.14,.07)):
                x=[(B.ray_cast(Vector((sg*150,*p)),Vector((-sg,0,0)))[0] or Vector((sg*90,0,0))).x for p in w];x=np.abs(x);x=np.max([np.roll(x,k) for k in(-1,0,1)],0);v+=[(sg*(a+d),*p) for a,p in zip(x,w)]
            kit.obj(nm+'_handle_outline'+sfx,v,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)[::-sg] for k in range(2) for i in range(n)],'black')
        print('outline',nm,len(V),V.min(0).round(1),V.max(0).round(1))
def rails():
    solid('xrack','roof_rail','plastic',tol=.012,levels=2)
    V,_=read('xrcntr');V=V[V[:,0]>0];y0,y1=V[:,1].min(),V[:,1].max();z0,z1=V[:,2].min(),V[:,2].max();lo=V[V[:,2]<z0+1.5];up=V[V[:,2]>z1-1];xo=lo[:,0].max();xu=up[:,0].max();xi=up[:,0].min()
    c=(y0+y1)/2;S=Polygon([(y0,z0),(y0+.9,z1),(y1-.9,z1),(y1,z0)]).difference(Polygon([(c-1.9,z0+2.3),(c-2.4,z1+1),(c+2.4,z1+1),(c+1.9,z0+2.3)]).buffer(.2))
    out=lambda y,z:np.stack([xo+(xu-xo)*(np.asarray(z)-z0)/(z1-z0),np.asarray(y,float),np.asarray(z,float)],-1);inn=lambda y,z:np.stack([np.full(np.shape(y),xi-.1),np.asarray(y,float),np.asarray(z,float)],-1)
    print('RAIL FOOT',y0,y1,z0,z1,xo,xu,xi);kit.panel('roof_rail_centre_foot',out,S,'plastic',r=.35,rim=2.6,bev=.25,step=1.2,seg=.5,out=(50,c,147));kit.panel('roof_rail_centre_foot_inner',inn,S,'plastic',r=.35,rim=2.6,bev=.25,step=1.2,seg=.5,out=(60,c,147))
def small():
    solid('xfdrhndl','door_front_handle','paint',tol=.01);solid('xbdrhndl','door_rear_handle','paint',tol=.01)
    solid('xmirr','mirror_housing','mirror_cover',tol=.018);solid('xmirrtrm','mirror_housing_lower','plastic',tol=.025);solid('xmrrbse','mirror_base','plastic',tol=.012);solid('xmgls','mirror_glass','chrome',tol=.012)
    solid('xwnddrn','cowl_panel','plastic',tol=.02,sides=False);solid('xhdnos','washer_nozzle','black',tol=.02)
    side=lambda n,x=-10:lambda a,b:n+('_left' if (a[0]+b[0])/2>x else '_right')     # wipers are not mirrored: they are named by the side of their pivot
    solid('xarmspan','','plastic',pick=side('front_wiper_spring'),sides=False);solid('xwprblade','','black',pick=side('front_wiper_blade'),sides=False);solid('xwprb','','plastic',pick=side('front_wiper_pivot',30),sides=False);solid('xwprpvt','','plastic',pick=side('front_wiper_arm_root',10),sides=False)
    solid('xwprarm','','plastic',pick=lambda a,b:'rear_wiper_arm' if a[1]>300 else side('front_wiper_arm',0)(a,b),sides=False)
    solid('xwhlwls','','lining',tol=.05,levels=1,pick=lambda a,b:'wheel_well_front' if a[1]<100 else 'wheel_well_rear');solid('xunder','underbody','lining',levels=0,sides=False)
    for v in bpy.data.objects['underbody'].data.vertices:       # front corners pulled in behind the rounder bumper of front_bumper.py
        x,y=v.co.x*10,v.co.y*10
        if y<-30 and abs(x)>66:v.co.x=np.sign(x)*(66+(abs(x)-66)*.4)/10
def floor():
    """tunnel for the propshaft and bay for the Haldex and rear axle, pressed up into the flat plate; plain estimate. Heights clear haldex.py by about 1 cm"""
    import bmesh
    o=bpy.data.objects['underbody'];b=bmesh.new();b.from_mesh(o.data);zone=[(14.5,108,222,47.),(62.,222,305,57.)]      # half width, y from, y to, height
    for no,cs in(((1,0,0),(-62,-14.5,14.5,62)),((0,1,0),(108,222,305))):
        for c in cs:bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=Vector(no)*(c/10),plane_no=no,dist=1e-5)
    def z(x,y):return max([h for w,a,e,h in zone if abs(x)<w+.05 and a-.05<y<e+.05],default=0)
    F=[f for f in b.faces if z(*(f.calc_center_median()*10)[:2])]
    r=bmesh.ops.extrude_face_region(b,geom=F);V=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)];bmesh.ops.delete(b,geom=[f for f in F if f.is_valid],context='FACES')
    for v in V:v.co.z=z(v.co.x*10,v.co.y*10)/10
    for f in b.faces:f.smooth=False
    b.to_mesh(o.data);b.free()
    if o.data.has_custom_normals:o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
    for n in('b_gryfrntset','b_bckseat'):       # undersides of the plain seat blocks end above the tunnel and the bay
        q=bpy.data.objects.get(n)
        if q:
            for v in q.data.vertices:
                h=max([h for w,a,e,h in zone if abs(v.co.x*10)<w+4 and a-6<v.co.y*10<e+4],default=0)
                if h and v.co.z*10<h+1:v.co.z=(h+1)/10
CLAD=('arch_','door_front_cladding','door_rear_cladding','sill','rear_bumper','towing_eye','b_xbmpr')
def finish():
    """things that need the other areas: one colour for all unpainted cladding, no second rear wiper, black printed edge on the tailgate glass"""
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    from shapely.ops import unary_union
    if bpy.data.objects.get('wiper_rear_arm') and bpy.data.objects.get('rear_wiper_arm'):bpy.data.objects.remove(bpy.data.objects['rear_wiper_arm'])
    if bpy.data.objects.get('tail_lamp_case_back'):      # rear_end.py has closed lamp cases, so the filler sheets are not needed
        for n in('tail_lamp_back','tail_lamp_back_r'):
            if n in bpy.data.objects:bpy.data.objects.remove(bpy.data.objects[n])
    if 'bumper' in kit.MAT:         # the photos (3446, 3638) show the same warm grey on both bumpers and the arches
        for o in kit.coll().all_objects:
            if o.type=='MESH' and o.name.startswith(CLAD):
                for i,m in enumerate(o.data.materials):
                    if m and m.name=='xc70_plastic':o.data.materials[i]=kit.mat('bumper')
    g=bpy.data.objects['tailgate_glass'];V=np.array([v.co for v in g.data.vertices])*10
    A=unary_union([Polygon(V[list(q.vertices)][:,[0,2]]).buffer(.01) for q in g.data.polygons]);A=max(getattr(A,'geoms',[A]),key=lambda q:q.area);A=Polygon(A.exterior).simplify(.05).buffer(-.3)
    a=LinearNDInterpolator(V[:,[0,2]],V[:,1]);b=NearestNDInterpolator(V[:,[0,2]],V[:,1])
    def mp(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float);y=a(x,z);y=np.where(np.isnan(y),b(x,z),y);return np.stack([x,y-.2,z],-1)
    kit.panel('tailgate_glass_border',mp,A,'black',holes=[A.buffer(-8.5).buffer(4)],mirror=False,out=(0,200,100),r=0,rim=0,bev=.01,step=3)
USED=SRC+('xfdrhndl','xbdrhndl','xmirr','xmirrtrm','xmrrbse','xmgls','xrack','xrcntr','xwhlwls','xunder','xwnddrn','xhdnos','xarmspan','xwprpvt','xwprblade','xwprb','xwprarm')
def build():
    K=Skin()
    for t in(.02,.022,.03):K.refine(t)
    split(K)
    for n in('door_front','door_rear','door_front_moulding','door_rear_moulding'):mirrored(n)
    small();rails();cabin();lamp_backs(K);extras();floor();outlines(K);finish()
    for n in USED:
        o=bpy.data.objects.get('b_'+n)
        if o:bpy.data.objects.remove(o)
    k={}
    for o in kit.coll().all_objects:k[o.name]=sum(len(p.vertices)-2 for p in o.data.polygons)
    mine=('body_','fender','door_','bonnet','tailgate','windscreen','side_glass','panel_gap','sill','mirror','front_wiper','rear_wiper_arm','cowl','washer_nozzle','wheel_well','underbody','roof_rail','cabin','fuel_flap','tail_lamp_back')
    m={n:t for n,t in k.items() if n.startswith(mine) and 'cladding' not in n};print('BODY TRIS',sum(m.values()),sorted(m.items(),key=lambda t:-t[1]))
