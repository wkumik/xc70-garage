"""Crankshaft, five connecting rods and five pistons of the D5244T, shown at crank angle engine_block.CRANK.
Coordinates cm: as engine_block, ORIGIN = on the crankshaft axis half way along the block, x toward the gearbox.

SIZES AND WHERE THEY COME FROM
 stroke 93.2, bore 81                   manual p235 (engine_block.STROKE, BORE)
 main journals 65, crank pins 50        catalogue: athousakis.gr, used crankshaft 9465781 (casting 1936) for D5244T..T8
 rear seal on the flange 98             same listing
 rod centres 147                        photo: olx 920748668/06 (five rods side by side, 81 mm pistons as scale)
                                        and 925315926/01, both within 3 mm
 pin centre to crown 48, piston 78 long photo: same two ads
 gudgeon pin 29 outside, 15 bore        photo: 920748668/06, 925315926/01
 rod cap bolts 60 apart, 2 per rod,     photo: 920748668/01, 06; cap fractured across the big end's centre (925315926/01)
  12 point heads
 crank: 6 mains, 5 throws 72 degrees    photos: olx 1088634581/01-05, 1088042840/01-16, 822194302, 875941465;
  apart, counterweights on all 10 webs,  firing order 1-2-4-5-3 (engine_block.FIRING)
  splined and threaded nose, flange
  with 8 bolt holes and a dowel
 piston: re-entrant bowl with centre    photo: 925315926/02, 1038287302/02 (crown), 920748668/04-05 (pin boss, recess),
  pip, four shallow valve pockets,       1106040610/07-08 (three rings)
  three rings, pin boss windows in the
  skirt
ESTIMATES  journal and web lengths (main 24, pin 26, web 20, from the crank photos with the pitch as scale; the pitch
 is itself an estimate), counterweight radius 66, nose lengths, beam section, crown pocket depth, ring sizes.
LEFT OUT  the drillings inside the crank (only the holes at the surface are shown), the crank sprocket and pulley
 (separate parts), bearing tangs, the oil cooling jet."""
import numpy as np
from shapely.geometry import Polygon,Point,box,MultiPoint
from shapely.ops import unary_union
from shapely import affinity
import kit
from areas.haldex import put,prism,rev,cyl,ring,frame,solid,X,Y,Z
from lib import engine_block as EB

NAME='crank_drive'
SPEC='engine/crankshaft'
ORIGIN='on the crankshaft axis, half way along the block (as engine_block)'

M=kit.MAT.setdefault
M('cd_forged',((.30,.29,.28),.9,.45,1));M('cd_journal',((.62,.61,.60),1,.12,1));M('cd_rod',((.20,.19,.18),.85,.5,1))
M('cd_piston',((.55,.53,.50),.75,.4,1));M('cd_steel',((.45,.44,.43),.95,.25,1));M('cd_shell',((.55,.50,.42),.95,.3,1))
M('cd_hole',((.012,.011,.01),.3,.7,1));M('cd_carbon',((.06,.055,.05),.2,.8,1))

R_STROKE=EB.STROKE/2                   # 4.66
RM,RP=6.5/2,5.0/2                      # main and pin journals (catalogue)
SHELL=.15                              # bearing shell (estimate)
ML,PL=2.4,2.6                          # main and pin journal lengths (estimate)
WT=(EB.PITCH-ML-PL)/2                  # web thickness, 2.0
CW=6.6                                 # counterweight radius (estimate)
MAINS=[EB.XC[0]-EB.PITCH/2+j*EB.PITCH for j in range(6)]
ROD=EB.ROD                             # 14.7
PR=EB.BORE/2-.02                       # piston radius
PH,PC=7.8,4.8                          # piston length, pin centre below the crown
RPIN=1.45                              # gudgeon pin

def C(c,r,q=16):return Point(c).buffer(r,quad_segs=q)
def angle(i):return np.radians(EB.CRANK+(EB.FIRING.index(i)*144)%360)
def pin(i):t=angle(i);return np.array((R_STROKE*np.sin(t),R_STROKE*np.cos(t)))      # (y,z) of crank pin i
def pinz(i):return EB.DECK-.03-EB.drop(i)-PC                                          # z of gudgeon pin i

def web(t):
    """one crank web in (y,z), pin side toward angle t, counterweight opposite"""
    w=MultiPoint([(np.cos(a)*3.1,R_STROKE+np.sin(a)*3.1) for a in np.linspace(0,2*np.pi,40)]+
                 [(np.cos(a)*3.7,np.sin(a)*3.7) for a in np.linspace(0,2*np.pi,40)]).convex_hull
    cw=Polygon([(0,0)]+[(CW*np.sin(a),CW*np.cos(a)) for a in np.radians(np.linspace(118,242,40))]).buffer(-.6).buffer(.6)
    return affinity.rotate(w.union(cw).buffer(.25).buffer(-.25),-np.degrees(t),origin=(0,0))

def spline(r,n,h):
    pts=[]
    for k in range(n*2):
        a=np.pi*k/n;rr=r if k%2==0 else r-h
        for da in (-.32,.32):pts.append((rr*np.cos(a+da*np.pi/n),rr*np.sin(a+da*np.pi/n)))
    return Polygon(pts)

def crankshaft():
    P=[];J=[];H=[]
    for j,m in enumerate(MAINS):                                        # main journals
        J.append(cyl(RM,m-ML/2-.05,m+ML/2+.05,(0,0,0),X,40,.06))
        H.append(cyl(.35,-.02,.05,(m,RM*np.sin(.6),RM*np.cos(.6)),(0,np.sin(.6),np.cos(.6)),12,.01))   # oil feed hole
    for i,x in enumerate(EB.XC,1):
        t=angle(i);py,pz=pin(i)
        for s in (-1,1):                                                # the two webs of this throw
            a=x+s*PL/2;P.append(prism(web(t),(min(a,a+s*WT),0,0),Y,Z,WT,.25))
        J.append(cyl(RP,-PL/2-.05,PL/2+.05,(x,py,pz),X,36,.06))        # crank pin
        d=np.array((0,np.sin(t),np.cos(t)))                              # oil hole on the pin, on its top
        H.append(cyl(.3,-.02,.05,(x,py+d[1]*RP,pz+d[2]*RP),d,12,.01))
    # nose (timing belt end): seal and sprocket journal, splines, thread
    x0=MAINS[0]-ML/2
    P.append(rev([(0,x0+.05),(3.0,x0+.05),(3.0,x0-.6),(2.3,x0-.9),(2.3,x0-3.3),(1.85,x0-3.5)],(0,0,0),X,40))
    P.append(prism(spline(1.85,24,.15),(x0-7.3,0,0),Y,Z,3.9,.05))
    P.append(rev([(0,x0-7.2),(1.3,x0-7.2),(1.3,x0-9.6),(1.15,x0-9.75),(0,x0-9.75)],(0,0,0),X,32))
    P+=[ring(1.32,1.2,x0-9.5+k*.15,x0-9.44+k*.15,(0,0,0),X,32,.0) for k in range(14)]  # thread crests, read as a thread
    # tail (gearbox end): rear main to the seal face and the flywheel flange
    x1=MAINS[-1]+ML/2
    P.append(rev([(0,x1-.05),(3.6,x1-.05),(4.0,x1+.35),(4.9,x1+.55),(4.9,EB.X1+.3),(0,EB.X1+.3)][::-1],(0,0,0),X,48))
    fl=C((0,0),4.9,24).difference(unary_union([C((2.9*np.cos(a),2.9*np.sin(a)),.45,8) for a in np.radians(np.arange(8)*45+22.5)]
                                              +[C((0,0),1.6,16),C((3.9,0),.35,8)]))
    P.append(prism(fl,(EB.X1+.3,0,0),Y,Z,1.2,.08))
    P.append(cyl(.32,0,1.0,(EB.X1+1.5,3.9,0),X,12,.05))               # dowel
    o=put('crankshaft',P,'cd_forged',ang=35)
    put('crankshaft_journals',J,'cd_journal',ang=35)
    put('crankshaft_holes',H,'cd_hole',ang=35)
    # main bearing shells, upper and lower halves read as one ring
    put('main_bearings',[ring(RM+SHELL,RM+.01,m-ML/2+.1,m+ML/2-.1,(0,0,0),X,48,.02) for m in MAINS],'cd_shell',ang=35)
    return o

def star12(r1,r2):return Polygon([((r1 if k%2==0 else r2)*np.cos(np.pi*k/12),(r1 if k%2==0 else r2)*np.sin(np.pi*k/12)) for k in range(24)])

def to_world(g,P,d,n):
    """shape in (a along the rod, b across) to (y,z)"""
    return affinity.affine_transform(g,[d[0],n[0],d[1],n[1],P[0],P[1]])

def rods():
    for i,x in enumerate(EB.XC,1):
        P=pin(i);Q=np.array((0,pinz(i)));L=np.linalg.norm(Q-P);d=(Q-P)/L;n=np.array((d[1],-d[0]))
        RB=RP+SHELL+.02                                                  # big end bore
        big=C((0,0),RB+.8,24).union(box(.0,-3.7,1.7,3.7).buffer(.25)).union(box(-1.6,-3.7,0,3.7).buffer(.25))
        big=big.difference(C((0,0),RB,32))
        up,cap=big.intersection(box(0,-6,6,6)),big.intersection(box(-6,-6,0,6))
        beam=Polygon([(2.0,-1.7),(L-1.4,-.85),(L-1.4,.85),(2.0,1.7)]).union(up.convex_hull.intersection(box(1.5,-3,4,3))).buffer(.6).buffer(-.6)
        beam=beam.difference(C((0,0),RB+.05,32)).difference(C((L,0),RPIN,24))
        pocket=Polygon([(4.4,-1.05),(L-2.6,-.45),(L-2.6,.45),(4.4,1.05)]).buffer(.3)
        small=C((L,0),RPIN+.45,24).difference(C((L,0),RPIN,24))
        w=lambda g:to_world(g,P,d,n)
        o=put(f'conrod_{i}',[prism(w(up.union(beam).buffer(.01)),(x-1.15,0,0),Y,Z,2.3,.12),prism(w(small),(x-1.05,0,0),Y,Z,2.1,.1)],'cd_rod',ang=35)
        solid(o,'DIFFERENCE',[prism(w(pocket),(x+s*.4+(s<0)*-1,0,0),Y,Z,1.0,0) for s in (-1,1)])   # I-beam: a pocket each side, 0.8 web left
        put(f'conrod_{i}_cap',[prism(w(cap),(x-1.15,0,0),Y,Z,2.3,.12)],'cd_rod',ang=35)
        put(f'conrod_{i}_bearing',[ring(RB,RP+.01,-1.05,1.05,(x,P[0],P[1]),X,40,.02)],'cd_shell',ang=35)
        B=[]
        for b in (-3.0,3.0):                                             # cap bolts, heads under the cap
            c=np.array((x,*(P+n*b-d*1.85)));dd=np.array((0,*(-d)));u,v,_=frame(dd)
            B+=[prism(star12(.58,.5),c,u,v,.55,.06),cyl(.42,-3.4,.02,c,dd,14,.03)]
        put(f'conrod_{i}_bolts',B,'cd_steel',ang=35)

def pistons():
    for i,x in enumerate(EB.XC,1):
        top=EB.DECK-.03-EB.drop(i);pz=top-PC;R=PR
        prof=[(0,-.05),(.55,-.3),(1.4,-1.4),(2.1,-1.6),(2.45,-1.25),(2.3,-.4),(2.45,0),(R-.15,0),(R,-.15)]
        z=-.15
        for dd,wd in [(.75,.2),(.55,.2),(.55,.3)]:                       # three ring grooves
            z-=dd;prof+=[(R,z),(R-.3,z),(R-.3,z-wd),(R,z-wd)];z-=wd
        prof+=[(R,-PH+.2),(R-.15,-PH),(R-.5,-PH),(R-.5,-3.1),(0,-3.1)]    # skirt, hollow up to under the crown
        o=put(f'piston_{i}',[rev(prof[::-1],(x,0,top),Z,64)],'cd_piston',ang=40)
        # pin bosses inside, then the pin bore, the skirt windows over the bosses and the valve pockets
        solid(o,'UNION',[ring(2.25,1.0,1.1,R-.35,(x,0,pz),(s,0,0),40,.1) for s in (-1,1)])
        win=[prism(box(-2.5,-PH-1,2.5,-3.0).buffer(-.5).buffer(.5),(x+s*(R-.38)+(s<0)*(-1.0),0,top),Y,Z,1.0,.1) for s in (-1,1)]
        solid(o,'DIFFERENCE',[cyl(RPIN,-R-1,R+1,(x,0,pz),X,40,0)]+win+
              [cyl(1.3,-.1,1,(x+.95*sx,1.65*sy,top-.12),Z,32,0) for sx in (-1,1) for sy in (-1,1)])
        put(f'piston_{i}_rings',[ring(R+.005,R-.28,top+zz,top+zz+.18,(x,0,0),Z,64,.02) for zz in (-1.08,-1.81,-2.62)],'cd_steel',ang=40)
        put(f'piston_{i}_pin',[ring(RPIN-.01,.75,-R+.55,R-.55,(x,0,pz),X,32,.06)],'cd_steel',ang=35)
        put(f'piston_{i}_clips',[ring(RPIN+.06,RPIN-.2,s*(R-.5)-.05,s*(R-.5)+.05,(x,0,pz),X,32,.0) for s in (-1,1)],'cd_steel',ang=35)

def build():
    crankshaft();rods();pistons()
