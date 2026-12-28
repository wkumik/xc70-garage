"""High pressure diesel pump, Bosch CP3 0 445 010 111, Volvo 30756125 (D5 2.4).
Coordinates cm: x left, y rear, z up. ORIGIN = centre of the drive shaft on the mounting flange face; the shaft points -x
(to the timing belt), the body goes +x. Turn about x is taken from photo 1107148247/01 (temperature sensor at the top);
how the pump is clocked on the engine is NOT known from the photos.

SOURCES (breaker ad photos in olx-parts/engine, looked at only)
 A 1107148247/01 and /08, oto6151304181/01: flange side. B 1107148247/06, oto6151304181/03, 1107148241/01: cover side.
 C 1107148247/02, /03, /04, /05, oto6151304181/02, /04: the four sides. D oto6151304181/05, /06, /07, /08,
 1107148247/07, /09: shaft and seal, metering valve connector, temperature sensor connector, cover label.
SEEN IN THE PHOTOS
 aluminium flange and front housing: irregular flat plate with 4 larger and 2 small holes, 4 Torx screws on recessed ears,
 sensor block on top with plugged drillings in its side; pilot spigot with O-ring and shaft seal; drive tang with two flats,
 tapped hole and 2 marks under it. Black body with three pumping heads at 120 deg, a big Torx plug in each head end, round
 bosses between; black three-lobed cover with 3 Torx screws in counterbores and a laser label on one lobe.
 Metering valve parallel to the shaft with its connector standing out from the end cap; green temperature sensor with hex;
 high pressure union (hex and thread) out of the side; banjo inlet with hose stub towards the shaft end; straight return
 stub towards the cover; domed hex union on the upper corner.
ESTIMATES
 EVERY size and position. Scale: cover screw Torx star taken as 0.85 (T45), checked against the HP union thread as M14
 (1.4) and the connectors; photos then give spigot 4.8, cover about 13.5 across. Good to perhaps 15 percent.
 Depths along x (flange 0..2.4, body 2.4..7.4, cover 7.4..8.8) are read from oblique side views.
LEFT OUT  stamped and printed numbers, label text and code, the small ribs and casting marks, the bracket/cable tie that
 some ads have screwed to the pump, inside of bores, the true shape of the back of the flange plate between the ears."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from shapely import affinity
import kit
from areas import haldex as hx
from areas.haldex import put,solid,prism,rev,cyl,ring,sweep,rr,hexa,fix,X,Y,Z

NAME='fuel_pump_hp'
SPEC='engine/fuel_pump_hp'
ORIGIN='centre of the drive shaft on the mounting flange face; shaft points -x'

M=kit.MAT.setdefault
M('cp3_alu',((.36,.355,.33),.65,.5,1));M('cp3_black',((.020,.019,.018),.3,.5,1));M('cp3_screw',((.085,.082,.078),.8,.42,1))
M('cp3_steel',((.30,.29,.27),.85,.36,1));M('cp3_union',((.13,.12,.105),.75,.45,1));M('cp3_brass',((.17,.12,.075),.8,.45,1))
M('cp3_green',((.055,.17,.045),0,.5,1));M('cp3_plastic',((.013,.013,.014),0,.48,1));M('cp3_oring',((.008,.008,.008),0,.62,1))
M('cp3_seal',((.055,.022,.016),0,.55,1));M('cp3_label',((.075,.075,.08),.4,.3,1));M('cp3_gold',((.75,.48,.12),1,.3,1))

LOBES=(82.,203.,323.)                   # pumping heads, deg in the y-z plane (0 = +y, 90 = up)
SCREW_R=5.8                             # cover screws from the shaft axis
XB,XC,XE=2.4,7.4,8.8                    # black body from, cover from, cover face
VALVE=(-5.25,4.95)                      # y,z of the metering valve axis

def d_of(a):a=np.radians(a);return np.array((0.,np.cos(a),np.sin(a)))
def pt(a,r):return (r*np.cos(np.radians(a)),r*np.sin(np.radians(a)))
def closed(F):
    E={}
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):E[frozenset((a,b))]=E.get(frozenset((a,b)),0)+1
    return all(n==2 for n in E.values())

def yz(P,x0,x1,bev=.15):
    """prism along x; thins out close outline points (and at last the bevel) until the mesh is closed."""
    for b in(bev,bev*.6,0):
        for t in(.03,.07,.12):
            V,F=prism(P.simplify(t),(x0,0,0),Y,Z,x1-x0,b)
            if closed([tuple(f) for f in F]):return V,F
    raise RuntimeError(f'outline does not close {P.bounds}')
def disc(a,b,r,q=10):return Point(a,b).buffer(r,quad_segs=q)
def px(*p):return [(-(a-603)/48.,(655-b)/48.) for a,b in p]     # pixel of photo 1107148247/01 -> (y,z)

def torx(r,q=48):
    t=np.arange(q)/q*2*np.pi;R=r*(.87+.13*np.cos(6*t));return Polygon(np.c_[R*np.cos(t),R*np.sin(t)])

def take(o):
    """Finished mesh off a work object, object removed."""
    me=o.data;V=[tuple(np.array(v.co)*10) for v in me.vertices];F=[tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return V,F

def merged(shapes,cuts=(),ang=32):
    o=put('cp3_tmp',[shapes[0]],'cp3_alu',ang=ang)
    for kind,L in(('UNION',shapes[1:]),('DIFFERENCE',cuts)):
        for i,s in enumerate(L):
            v0=hx.volume(o.data);solid(o,kind,[s],ang)
            if abs(hx.volume(o.data)-v0)<1e-9:
                E={}
                for f in s[1]:
                    for a,b in zip(f,f[1:]+f[:1]):E[frozenset((a,b))]=E.get(frozenset((a,b)),0)+1
                print('NOTHING CHANGED',kind,i,np.min(s[0],0).round(2),np.max(s[0],0).round(2),'bad edges',sum(n!=2 for n in E.values()))
    return take(o)

def recess(c,d,r,depth):
    """Cutter: round hole into a face at c whose outward normal is d."""
    return cyl(r,-depth,.6,c,d,24,0)

def torx_screw(name,c,d,head=.72,star=.44,L=1.6):
    """Socket head screw: c = top of the head, d = out of the head."""
    c=np.asarray(c,float);d=np.asarray(d,float);d=d/np.linalg.norm(d);u,v,_=hx.frame(d)
    V=merged([rev([(.42,-L),(.42,-.55),(head,-.55),(head,-.42),(head*.88,-.35),(head*.86,-.05),(head*.78,0)],c,d,24)],
             [prism(torx(star),c-d*.38,u,v,.5,0)],30)
    return put(name,[V],'cp3_screw',ang=30)

# ---- aluminium front housing ----
BALLS=((.7,6.1),(1.75,5.7),(.95,4.6))  # x,z of the three sealing balls on the +y pad
FLANGE=px((283,300),(297,286),(575,286),(640,232),(722,192),(862,184),(884,205),(925,328),(968,342),(978,375),(882,462),
          (856,505),(868,585),(893,690),(882,722),(782,748),(662,868),(632,888),(602,878),(482,742),(418,724),(348,732),
          (316,708),(328,668),(428,532),(418,507),(300,502),(282,484))
BIG=[(508,375,.50),(778,495,.46),(388,548,.36),(630,842,.38)]
SMALL=[(765,388,.22),(870,488,.22)]
EARS=[(-5.1,.0),(-4.35,-2.45),(5.15,-1.4),(3.55,-3.05)]          # y,z of the four flange side screws

def housing():
    P=Polygon(FLANGE).buffer(-.22).buffer(.22)
    plate=yz(P,0,1.3,.18)
    mid=unary_union([disc(0,0,4.9,16),Polygon(px((300,298),(575,295),(722,200),(872,196),(905,320),(800,470),(640,520),(470,500),(330,470)))]
                    +[disc(a,b,1.05) for a,b in EARS]+[disc(VALVE[0],VALVE[1],1.75),disc(5.0,1.7,1.25)]).buffer(.45).buffer(-.45)
    block=Polygon([(-5.6,5.6),(-.6,5.6),(-.6,9.0),(-2.0,9.3),(-4.6,8.9),(-5.6,7.9)]).buffer(-.25).buffer(.25)
    rim=disc(0,0,5.6,18).difference(disc(0,0,4.6,18)).intersection(box(-7,-7,7,.5))
    shapes=[plate,yz(mid,1.0,XB+.1,.18),yz(block,.05,XB+.05,.22),yz(rim.union(disc(0,0,4.9,16).intersection(box(-7,-7,7,0))),1.15,1.8,.12),
            cyl(2.75,-.18,.3,(0,0,0),X,48,.08),
            cyl(1.1,0,.55,(1.25,5.6,1.75),(0,.96,.28),24),                                  # inlet banjo seat
            cyl(1.15,-1.2,.35,(1.4,4.35,7.45),(0,.55,.835),24),                            # domed union seat
            yz(Polygon([(3.4,3.1),(6.55,3.3),(6.55,7.0),(5.6,7.7),(3.4,7.7)]),.08,XB+.04,.22)]   # pad with drillings on +y
    cuts=[cyl(r,-1,4,(0,-(a-603)/48.,(655-b)/48.),X,24,0) for a,b,r in BIG]
    cuts+=[cyl(r,-1,4,(0,-(a-603)/48.,(655-b)/48.),X,14,0) for a,b,r in SMALL]
    cuts+=[recess((0,a,b),-X,1.0,-.0) if False else cyl(.95,-1,.95,(0,a,b),X,24,0) for a,b in EARS]     # screw seats, from the flange side
    cuts+=[recess((x,-5.6,z),-Y,r,.35) for x,z,r in((.75,8.05,.36),(1.55,7.1,.36),(.7,6.5,.36))]        # plugged drillings
    cuts+=[recess((x,6.55,z),Y,.36,.35) for x,z in BALLS]
    cuts+=[cyl(1.72,-2,.45,(0,0,0),X,48,0)]                                                             # room for the seal
    return merged(shapes,cuts,34)

def spigot():
    prof=[(1.68,-1.7),(1.78,-1.8),(2.28,-1.8),(2.4,-1.68),(2.4,-1.47),(2.2,-1.45),(2.2,-1.08),(2.4,-1.06),(2.4,.1),(1.68,.1)]
    return rev(prof,(0,0,0),X,64,True)

def heads():
    core=disc(0,0,4.35,20)
    arm=lambda a,w,r0,r1:affinity.rotate(box(0,-w,r1,w),a,origin=(0,0))
    return unary_union([core]+[arm(a,3.0,0,6.95) for a in LOBES]).buffer(-.35).buffer(.35).buffer(.5).buffer(-.5)

def cover_outline():
    P=[disc(0,0,3.3,20)]
    for a in LOBES:
        P.append(affinity.rotate(Polygon([(0,-3.0),(3.2,-2.0),(6.5,-1.75),(7.15,-1.2),(7.15,1.2),(6.5,1.75),(3.2,2.0),(0,3.0)]),a,origin=(0,0)))
    return unary_union(P).buffer(-.45).buffer(.45).buffer(.9).buffer(-.9)

def black():
    body=yz(heads(),XB,XC,.3)
    shapes=[body]
    for a in LOBES:
        d=d_of(a);shapes.append(cyl(1.75,5.9,7.25,(5.0,0,0),d,32,.2))                      # head end boss
    for a in (262.,22.):
        shapes.append(cyl(1.55,3.0,4.75,(4.9,0,0),d_of(a),32,.15))
    d=d_of(22.);t=np.cross(X,d)                                                          # four slanting ribs round one boss
    for sx in(-1,1):
        for st in(-1,1):
            q=LineString([(sx*.9,st*.9),(sx*2.1,st*2.1)]).buffer(.2,cap_style='flat')
            shapes.append(prism(q,d*4.65+X*4.9,X,t,.95,.07))
    shapes.append(cyl(1.3,3.0,6.6,(5.2,0,0),d_of(165.),28,.2))                             # outlet boss
    cuts=[recess((5.0,*pt(a,7.25)),d_of(a),1.18,.5) for a in LOBES]
    cuts+=[recess((4.9,*pt(a,4.75)),d_of(a),1.1,.6) for a in (262.,22.)]
    for a in LOBES:                                                                       # step of each head towards the cover
        cuts.append(prism(affinity.rotate(box(6.45,-1.6,7.6,1.6),a,origin=(0,0)),(6.6,0,0),Y,Z,1.0,0))
    B=merged(shapes,cuts,34)
    C=cover_outline()
    holes=[recess((XE,*pt(a,SCREW_R)),X,.86,.55) for a in LOBES]
    cov=merged([yz(C,XC+.02,XE,.28)],holes,34)
    gask=yz(C.buffer(.12),XC-.08,XC+.12,.03)
    plugs=[]
    for a in LOBES:                                                                       # big Torx plugs in the heads
        d=d_of(a);c=np.array((5.0,*pt(a,6.75)));u,v,_=hx.frame(d)
        plugs.append(merged([rev([(1.19,-.2),(1.19,.3),(1.05,.45)],c,d,32)],[prism(torx(.5),c+d*.05,u,v,1,0)],30))
    return B,cov,gask,plugs

def label():
    P=affinity.rotate(rr(1.75,1.15,.25,(3.05,.12)),323.,origin=(0,0))
    q=affinity.rotate(box(3.8,-.75,4.45,-.1),323.,origin=(0,0))
    return [yz(P,XE-.05,XE+.04,.02),yz(q,XE,XE+.06,0)]

# ---- unions and stubs that stay on the pump ----
def nipple(c,d,L):
    """Hose stub with a barb and an open end, from c along d."""
    return rev([(.45,0),(.45,L-1.0),(.56,L-.9),(.56,L-.75),(.43,L-.62),(.43,L-.12),(.36,L),(.24,L),(.24,L-.9),(0,L-.9)],c,d,24)

def stubs():
    S=[];T=[];U=[]
    d=np.array((0,.96,.28));d/=np.linalg.norm(d);c=np.array((1.25,5.75,1.8));e=c+d*1.0
    u,v,_=hx.frame(d)
    S.append(cyl(1.02,.35,1.7,c,d,28,.22))                                                  # banjo eye
    S.append(cyl(.55,0,.4,c,d,20,.02))
    S.append(sweep([e,e+np.array((-.55,.1,0)),e+np.array((-1.05,.3,0)),e+np.array((-1.6,.38,0))],.62,20))
    S.append(nipple(e+np.array((-1.45,.38,0)),-X,2.3))
    U.append(cyl(.92,1.68,1.86,c,d,28,.03))
    U.append(prism(hexa(1.55),c+d*1.84,u,v,.75,.12))
    # return stub towards the cover
    r=np.array((XB,-3.05,6.4))
    U.append(prism(hexa(1.4),r-X*.05,Y,Z,.65,.1));U.append(cyl(.82,0,.18,r-X*.02,X,24,.03))
    S.append(nipple(r+X*.55,X,2.9))
    # domed union on the upper corner
    d=np.array((0,.55,.835));d/=np.linalg.norm(d);c=np.array((1.4,4.35,7.45));u,v,_=hx.frame(d)
    U.append(cyl(.98,.3,.55,c,d,28,.04));U.append(prism(hexa(1.7),c+d*.52,u,v,1.15,.16));U.append(cyl(.6,1.6,1.85,c,d,24,.12))
    for x,z in BALLS:S.append(rev([(.27,0),(.25,.14),(.17,.25),(0,.3)],(x,6.18,z),Y,16))
    return S,U

def outlet_union():
    d=d_of(165.);c=np.array((5.2,0,0));u,v,_=hx.frame(d)
    P=[cyl(1.0,6.55,6.8,c,d,28,.05),prism(hexa(1.75),c+d*6.75,u,v,1.15,.14),cyl(.82,7.85,8.15,c,d,28,.08)]
    g=[(.55,8.05)]
    for i in range(6):t=8.15+i*.17;g+=[(.60,t),(.70,t+.06),(.70,t+.1),(.60,t+.16)]
    g+=[(.55,9.2),(.55,9.32),(.4,9.55),(.17,9.55),(.17,9.0),(0,9.0)]
    P.append(rev(g,c,d,28))
    return put(NAME+'_outlet_union',P,'cp3_union')

# ---- connectors ----
def socket(o,d,side,w,t,L,wall=.19):
    """Sealed connector housing from o along d; side = long axis of its oval. Returns shell and two pins."""
    d=np.asarray(d,float);d/=np.linalg.norm(d);s=np.asarray(side,float);s-=d*(s@d);s/=np.linalg.norm(s);n=np.cross(d,s);o=np.asarray(o,float)
    O=rr(w/2,t/2,min(w,t)*.36);I=rr(w/2-wall,t/2-wall,min(w,t)*.27)
    shell=merged([prism(O,o,s,n,L,.08)],[prism(I,o+d*(L*.42),s,n,L,0)],34)
    parts=[shell]
    parts+=[prism(box(a-.11,-t/2-.14,a+.11,-t/2+.08),o+d*(L-.5),s,n,.45,.04) for a in (0,)]     # latch nose
    parts+=[prism(box(w/2-.08,-.12,w/2+.16,.12),o+d*(L-.6),s,n,.4,.04),prism(box(-w/2-.16,-.12,-w/2+.08,.12),o+d*(L-.6),s,n,.4,.04)]
    pins=[prism(box(a-.07,-.04,a+.07,.04),o+d*(L*.40),s,n,L*.38,.01) for a in (-.27,.27)]
    return parts,pins

def temp_sensor():
    d=np.array((0,.34,.94));d/=np.linalg.norm(d);c=np.array((1.2,-3.6,9.05));u,v,_=hx.frame(d)
    hexp=[cyl(1.02,-.45,.15,c,d,28,.04),prism(hexa(1.8),c+d*.12,u,v,.6,.1),cyl(.78,.68,.95,c,d,28,.05)]
    green=[cyl(.72,.9,1.45,c,d,24,.08)]
    sh,pins=socket(c+d*1.35,d,(1,0,0),1.65,1.3,1.8)
    parts=[p+(0,) for p in hexp]+[p+(1,) for p in green+sh]+[p+(2,) for p in pins]
    return put(NAME+'_temp_sensor',parts,['cp3_brass','cp3_green','cp3_gold'],ang=34)

def metering_valve():
    c=np.array((0,VALVE[0],VALVE[1]))
    ear=unary_union([disc(VALVE[0],VALVE[1],1.3),disc(VALVE[0]-.9,VALVE[1]-1.25,.55)]).buffer(.5).buffer(-.5)
    metal=[yz(ear,XB+.02,XB+.55,.1),rev([(1.3,XB+.5),(1.36,XB+.62),(1.36,XB+2.45),(1.22,XB+2.55)],c,X,36)]
    black_=[rev([(1.42,XB+2.45),(1.55,XB+2.58),(1.55,XB+3.15),(1.45,XB+3.25),(1.45,XB+4.15),(1.28,XB+4.35),(1.05,XB+4.35),(1.0,XB+4.27),(0,XB+4.27)],c,X,40)]
    d=np.array((0,-.2,.98));d/=np.linalg.norm(d);o=np.array((XB+3.55,VALVE[0],VALVE[1]))+d*1.0
    black_.append(prism(rr(.62,.55,.2),o,X,np.cross(d,X),1.4,.12))                          # neck
    sh,pins=socket(o+d*1.25,d,(0,1,0),2.05,1.5,1.7,.2)                                    # oval long across the shaft
    screw=[cyl(.44,0,.16,(XB+.55,VALVE[0]-.9,VALVE[1]-1.25),X,20,.03),
           merged([cyl(.34,.1,.6,(XB+.55,VALVE[0]-.9,VALVE[1]-1.25),X,20,.06)],[prism(hexa(.3),(XB+.95,VALVE[0]-.9,VALVE[1]-1.25),Y,Z,1,0)],30)]
    parts=[p+(0,) for p in metal]+[p+(1,) for p in black_+sh]+[p+(2,) for p in screw]+[p+(3,) for p in pins]
    return put(NAME+'_metering_valve',parts,['cp3_union','cp3_plastic','cp3_screw','cp3_gold'],ang=34)

def shaft():
    a=-67.                                                                               # turn of the tang
    tang=disc(0,0,.95,14).intersection(affinity.rotate(box(-1.2,-.47,1.2,.47),a,origin=(0,0)))
    body=merged([cyl(1.12,-1.62,.3,(0,0,0),X,40,.14),cyl(1.3,-1.25,.3,(0,0,0),X,40,.05),yz(tang,-2.6,-1.55,.1)],
                [cyl(.34,-3,-2.0,(0,0,0),X,20,0),cyl(.24,-2.2,-1.75,(0,0,0),X,16,0)],30)
    return put(NAME+'_shaft',[body],'cp3_steel',ang=30)

def build():
    B,cov,gask,plugs=black();S,U=stubs()
    marks=[prism(box(a-.025,-2.32,a+.025,-1.8),(-1.812,0,0),Y,Z,.03,0) for a in (-.45,.45)]
    seal=[rev([(1.2,-1.38),(1.3,-1.5),(1.42,-1.42),(1.55,-1.52),(1.68,-1.45),(1.72,-.3),(1.2,-.3)],(0,0,0),X,48,True)]
    oring=[rev([(2.18,-1.43),(2.3,-1.45),(2.44,-1.36),(2.46,-1.26),(2.44,-1.16),(2.3,-1.09),(2.18,-1.11)],(0,0,0),X,64,True)]
    groups=[[housing(),spigot()],[B,cov],plugs,S,U,seal,oring,[gask],label(),marks]
    mats=['cp3_alu','cp3_black','cp3_screw','cp3_steel','cp3_union','cp3_seal','cp3_oring','cp3_union','cp3_label','cp3_oring']
    main=put(NAME,[p+(i,) for i,g in enumerate(groups) for p in g],mats,ang=34)
    out=[main,shaft(),metering_valve(),temp_sensor(),outlet_union()]
    for i,a in enumerate(LOBES):
        out.append(torx_screw(f'{NAME}_cover_screw_{i+1}',(XE-.06,*pt(a,SCREW_R)),X,.74,.44,1.7))
    for i,(a,b) in enumerate(EARS):
        out.append(torx_screw(f'{NAME}_flange_screw_{i+1}',(.55,a,b),-X,.68,.38,1.4))
    return out
