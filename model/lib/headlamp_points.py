"""Shared positions of the headlamp (left side, cm, car coordinates: x left, y rear, z up, zero on the ground under the
middle of the front axle). Not a part: every headlamp_* part reads its positions from here so they always meet.
SOURCES
 lens surface and outline: smooth lamp surface of the base mesh, checked against the scan views.
 inside of the lamp (reflector rims, burner, indicator): the same points in DSC03635, 3637, 3638, 3641, 3385, 3631 with the
   scan's camera positions; the sight lines miss each other by 0.1 to 0.6 cm.
 enclosure: the same points in four ad photos (1109606716/04, 921201439/03 and /04, oto6147380389/05), cameras solved
   from the glass rim and the two cap axes; about 0.5 to 1 cm. These are halogen lamps, the owner's is xenon: the shell is taken
   to be the same (estimate)."""
import numpy as np
from scipy.interpolate import RBFInterpolator
RING=np.array([(40.8,-78.6,62.0),(40.9,-78.5,63.3),(41.4,-78.1,64.6),(41.9,-77.7,65.9),(42.3,-77.3,67.2),(42.9,-76.8,68.6),(43.5,-76.3,69.8),(44.4,-
 75.8,70.9),(45.3,-75.1,71.9),(46.4,-74.2,72.8),(47.6,-73.5,73.4),(49.0,-72.9,73.8),(50.4,-72.1,73.9),(51.8,-71.1,74.0),(53.2,-70.3,74.0),(54.6,-
 69.7,74.1),(56.0,-69.2,74.2),(57.3,-68.6,74.2),(58.8,-68.0,74.2),(60.2,-67.3,74.3),(61.5,-66.7,74.4),(63.0,-66.0,74.4),(64.3,-65.3,74.5),(65.8,-
 64.5,74.5),(67.2,-63.6,74.5),(68.6,-62.7,74.6),(69.9,-61.8,74.6),(71.3,-60.7,74.6),(72.8,-59.4,74.6),(74.2,-58.1,74.6),(75.5,-56.6,74.5),(76.9,-
 54.8,74.5),(78.3,-52.8,74.4),(79.7,-50.7,74.3),(81.1,-48.8,73.9),(82.3,-47.2,73.3),(83.4,-45.8,72.4),(84.1,-45.1,71.2),(84.5,-45.7,69.9),(84.8,-
 46.1,68.5),(85.0,-46.0,67.1),(85.1,-46.6,65.8),(85.1,-47.4,64.3),(84.9,-48.1,63.0),(83.5,-50.7,62.7),(82.1,-53.6,62.4),(80.8,-56.1,62.3),(79.4,-
 58.3,62.1),(78.0,-60.0,62.0),(76.6,-61.4,62.0),(75.2,-62.7,61.9),(73.8,-63.9,61.9),(72.4,-65.0,61.9),(71.0,-66.0,61.8),(69.6,-66.9,61.8),(68.2,-
 67.8,61.8),(66.8,-68.6,61.8),(65.4,-69.4,61.7),(64.0,-70.1,61.7),(62.6,-70.8,61.6),(61.2,-71.4,61.6),(59.8,-72.1,61.6),(58.4,-72.7,61.5),(57.0,-
 73.3,61.5),(55.6,-73.8,61.5),(54.2,-74.4,61.5),(52.8,-74.9,61.5),(51.4,-75.4,61.4),(50.0,-76.0,61.4),(48.6,-76.5,61.4),(47.2,-76.9,61.5),(45.8,-
 77.3,61.5),(44.4,-77.7,61.5),(43.0,-78.2,61.6),(41.6,-78.5,61.6)])
SURF=np.array([(40.6,-78.9,62.0),(40.7,-78.8,62.8),(41.4,-78.7,61.6),(41.4,-78.6,62.3),(42.7,-77.0,68.2),(43.5,-76.4,69.8),(43.7,-76.8,68.2),(44.6,-
 75.4,71.3),(44.7,-76.1,69.9),(45.9,-75.1,71.3),(46.3,-73.9,72.9),(47.3,-74.0,72.4),(48.2,-72.1,73.8),(48.6,-72.9,73.1),(48.8,-74.1,71.5),(49.0,-
 75.1,68.4),(49.1,-71.5,73.9),(49.2,-76.4,61.4),(49.2,-76.3,62.2),(49.3,-72.5,73.3),(57.1,-67.8,74.2),(57.5,-68.7,73.8),(58.0,-70.2,71.9),(58.4,-
 71.4,68.7),(58.7,-72.7,61.5),(58.8,-72.6,62.4),(64.1,-64.2,74.5),(64.5,-65.1,74.0),(65.2,-66.6,72.1),(65.5,-67.8,68.9),(65.8,-69.2,61.7),(65.8,-
 69.2,62.5),(69.9,-60.4,74.7),(70.4,-61.2,74.2),(70.9,-62.9,72.1),(71.1,-66.0,61.8),(71.1,-64.3,69.1),(71.2,-66.0,62.6),(73.4,-57.5,74.7),(73.8,-
 58.1,74.2),(74.5,-59.9,72.2),(74.7,-63.2,61.8),(74.7,-56.2,74.7),(74.8,-63.2,62.7),(74.8,-61.2,69.1),(75.0,-56.9,74.2),(75.6,-55.1,74.6),(75.9,-
 58.4,72.2),(76.1,-55.5,74.2),(76.6,-59.5,69.2),(77.1,-60.8,61.9),(77.2,-60.8,62.8),(77.4,-56.5,72.3),(77.5,-52.6,74.5),(78.0,-52.9,74.2),(78.3,-
 57.2,69.3),(79.2,-53.6,72.4),(79.5,-58.0,62.1),(79.5,-49.6,74.4),(79.6,-58.0,62.9),(79.9,-49.9,74.0),(80.2,-54.3,69.3),(80.8,-50.6,72.4),(81.4,-
 46.4,73.9),(81.5,-54.9,62.3),(81.5,-54.9,63.1),(81.8,-51.2,69.5),(81.8,-46.7,73.4),(82.4,-46.8,72.5),(82.6,-45.2,73.0),(82.6,-44.4,73.3),(83.2,-
 51.8,63.4),(83.3,-51.7,62.5),(83.4,-44.0,72.3),(83.6,-47.0,69.6),(83.6,-43.1,72.3),(84.1,-43.6,70.9),(84.3,-42.8,70.9),(84.6,-43.9,69.6),(84.7,-
 42.9,69.5),(84.8,-47.6,63.8),(85.0,-46.9,64.2),(85.0,-44.6,67.5),(85.1,-46.8,63.0),(85.1,-45.6,65.9),(85.1,-44.0,67.0),(85.2,-45.2,65.0)])
_w=np.clip((50-RING[:,0])/9.2,0,1)**1.5;RING[:,0]-=.9*_w;RING[:,1]-=.3*_w   # inner end: the owner's glass fills the opening, the base mesh stops short
_f=RBFInterpolator(SURF[:,[0,2]],SURF[:,1],smoothing=.5,kernel='thin_plate_spline')
def lens_y(x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));return _f(np.c_[x.ravel(),z.ravel()]).reshape(x.shape)
def lens(x,z,d=0.):
    """point on the outside of the glass, d cm behind it (straight back)"""
    return np.stack([np.asarray(x,float),lens_y(x,z)+d,np.asarray(z,float)],-1)
def _back():
    """rear edge of the glass rim: straight in from the outline, against the glass's level normal"""
    e=.3;x,z=RING[:,0],RING[:,2];s=(lens_y(np.minimum(x+e,84.5),z)-lens_y(np.minimum(x,84.2)-e,z))/(2*e);s=np.clip(s,.25,2.2)
    n=np.stack([-s,np.ones_like(s),0*s],1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    for _ in range(6):n=(np.roll(n,1,0)+2*n+np.roll(n,-1,0))/4
    return RING+n*2.8+np.c_[0*x,0*x,(z-67.8)*.07]
REAR=_back()
HIGH=np.array((45.7,-70.7,66.7));HIGH_R=3.65         # main beam: centre and radius of the reflector's rim
LOW=np.array((58.8,-66.2,67.1))                      # dipped beam: rim plane on the burner axis
LOW_X=(50.3,66.3);LOW_Z=(62.9,71.2);LOW_R=5.4        # rim: sides, bottom and top, round bulge above and below the burner
SLOPE=.24                                            # the rims lie back towards the outside: y per x
BURNER=-64.7;BURNER_BASE=-58.6                       # tip of the burner's shield, collar in the reflector
HIGH_TIP=-68.3
IND_AXIS=np.array((69.2,-50.8,67.1));IND_FRONT=np.array((74.6,-60.6,67.1))   # indicator: holder seat, middle of the opening
def rim_y(x,z,c=LOW):return c[1]+SLOPE*(np.asarray(x,float)-c[0])
CAP_LOW=np.array((58.8,-54.,67.1));CAP_HIGH=np.array((45.7,-60.5,66.7));CAP_R=5.0
MOTOR=np.array((52.2,-56.6,62.9))   # seen at 51.6, 63.3; moved within the error so the main beam cap comes off past it
KNOB=np.array((39.7,-67.4,63.4));ADJUSTER=np.array((67.,-57.1,73.5))
KEYHOLE=np.array((66.3,-53.8,67.8));SOCKET=np.array((65.3,-54.,63.8))
BOSS_UP=np.array((76.5,-42.7,71.));BOSS_LO=np.array((75.7,-44.5,63.3))
EAR_END=np.array((37.1,-72.9,63.6));EAR_IN=np.array((44.,-70.,58.9));EAR_MID=np.array((60.,-65.9,59.3))
NUT_OUT=np.array((63.4,-57.2,75.));NUT_IN=np.array((45.3,-66.4,74.2));NUT_LOW=np.array((77.8,-47.5,59.6))
CLIP_TOP=54.;CLIP_BOT=60.3                           # x of the two spring clips on the long sides; the third is at the outer end
def thick(V,F,t):
    """Open sheet made t thick along its own normals (away from the side the faces show), edges closed."""
    V=np.asarray(V,float);N=np.zeros_like(V);E={}
    for f in F:
        n=sum(np.cross(V[f[i]]-V[f[0]],V[f[i+1]]-V[f[0]]) for i in range(1,len(f)-1));n=n/(np.linalg.norm(n)+1e-12)
        for a,b in zip(f,f[1:]+f[:1]):N[a]+=n;E[(a,b)]=1
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;k=len(V);G=[tuple(f) for f in F]+[tuple(i+k for i in f[::-1]) for f in F]
    G+=[(b,a,a+k,b+k) for a,b in E if (b,a) not in E];return np.r_[V,V-N*t],G
def weld(V,F,nd=3):
    """Same points merged, collapsed faces dropped; the faces keep their side."""
    V=np.asarray(V,float);_,i,j=np.unique(V.round(nd),axis=0,return_index=True,return_inverse=True);j=j.ravel();G=[]
    for f in F:
        g=[int(j[q]) for q in f];g=[a for a,b in zip(g,g[1:]+g[:1]) if a!=b]
        if len(set(g))>2:G.append(tuple(g))
    return V[i],G
def seal(o,small=8):
    """repair what a boolean or triangulation leaves: drop stray faces and strips, fill slits (edges with one)"""
    import bmesh
    b=bmesh.new();b.from_mesh(o.data);many={e for e in b.edges if len(e.link_faces)!=2}
    if many:                                                                  # patches of faces between those edges; the tiny ones are stray
        left=set(b.faces);bad=[]
        while left:
            st=[left.pop()];g=list(st)
            while st:
                for e in st.pop().edges:
                    if e not in many:
                        for f in e.link_faces:
                            if f in left:left.remove(f);st.append(f);g.append(f)
            if len(g)<=small:bad+=g
        bmesh.ops.delete(b,geom=bad,context='FACES')
    e=[x for x in b.edges if len(x.link_faces)==1]
    if e:
        r=bmesh.ops.edgeloop_fill(b,edges=e,mat_nr=0,use_smooth=False);bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
        if b.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(b,faces=b.faces[:])
    b.to_mesh(o.data);b.free();return o
