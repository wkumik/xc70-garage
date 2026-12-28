"""Power steering pump (ZF 7613 955 147, Volvo 30741122) with its pulley (Volvo 9485757) and pipe bracket.
Coordinates cm: x left, y rear, z up. ORIGIN = on the pulley axis at the pulley's front face. Pulley faces -x, body to +x.
Turned as fitted: bracket and label up, written face down, suction stub forward.

SOURCES  breaker's ad photos (not in git) olx-parts/engine/oto6151302001 (the same set is in interior/1107143893):
 01 pulley front face, 02 front face close-up, 03-04 front, grooves, stub; 05 one side (stub hidden); 06 back cover;
 07 port side, grooves, bracket; 08 label, bracket plate with two holes. Turn about the axis: owner's photo
 engine/IMG_20261228_135727 (pipe clip on top of the pulley).
SEEN IN THE PHOTOS
 pulley: 6 grooves, flanges, plastic disc with 4 round holes with collars, 20 radial ribs in fours of five, fins behind the disc, round hub cap.
 back cover: 4 Torx bolts with wide heads, threaded boss at the bottom between the lower two, joint line.
 port side: suction stub with bead, outlet port (no union fitted, only a transport plug) and a small threaded hole.
 front: threaded bosses seen through the pulley holes. Label. Bracket: plate with 2 holes, strip, rim guard, C clip.
ESTIMATES
 EVERY size. Positions were solved from photos 03, 05, 06, 07 together (perspective fit, errors of a few pixels), scaled by
 the 6PK groove pitch 0.356 (pulley width 2.5): pulley dia 13.6, stub dia 1.7, bolts about 7.3 x 6.7 apart,
 label 6.3 x 2.2 (scaled from the body width in photo 08). Fins behind the disc: 12, placed by eye from photo 06.
 Photo 05 could not be fitted well (few clear points); it was compared by eye only.
 Depths of the nose and front bosses, bracket strip path and sheet thickness, rib heights: read by eye.
 The turn about the axis (label exactly up) is from one photo of the car.
LEFT OUT  outlet union (none on this unit, so no _outlet_union object), transport plugs, lettering and label print,
 the chipped rim of this used pulley, the engine side of the front face, casting marks, the exact rounding of the cast body."""
import numpy as np,shapely
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
import kit
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,X,Y,Z

NAME='power_steering_pump'
SPEC='engine_extras/power_steering_pump'
ORIGIN="on the pulley axis at the pulley's front face"

M=kit.MAT.setdefault
M('ps_alu',((.17,.165,.15),.55,.6,1));M('ps_plastic',((.022,.022,.024),0,.5,1));M('ps_bolt',((.10,.095,.085),.75,.45,1))
M('ps_dark',((.006,.006,.006),0,.7,1));M('ps_stub',((.45,.45,.44),.85,.35,1));M('ps_label',((.55,.55,.52),.2,.4,1))
M('ps_steel',((.15,.14,.125),.8,.5,1))
# Everything below is written as (a, s, u): a = along the axis into the body, s = towards the stub, u = towards the written face.
# As fitted: x = a, y = -s, z = -u (a half turn about the axis).
def turn(V):return V*np.array([1.,-1.,-1.])
def ax(P,a0,a1,bev=.25):
    """Outline in (s,u), from a0 to a1 along the axis."""
    return prism(P,(a0,0,0),Y,Z,a1-a0,bev)
def at(a,s,u):return np.array((a,s,u),float)
def m(v,i):return (v[0],v[1],i)

# ---- pulley ----
R=6.8;W=2.5;PITCH=.356;WEB=(1.1,1.35);HOLE_R=.95;HOLE_AT=3.65;HOLES=(22,112,202,292)
def polar(r,deg):
    """(s,u) of a point given as seen from the front: angle counted anticlockwise from image right."""
    t=np.radians(deg);return (-r*np.cos(t),r*np.sin(t))

def pulley():
    p=[(6.28,.06),(6.36,0),(6.70,0),(R,.08),(R,.16),(6.56,.19)]
    for i in range(6):
        g=.19+i*PITCH;p+=[(6.56,g+.04),(6.27,g+.15),(6.27,g+.205),(6.56,g+.315)]
    p+=[(6.56,2.33),(R,2.36),(R,2.43),(6.72,W),(6.22,W),(6.06,2.38),(6.06,1.45),(6.14,1.36),(6.14,1.05),(6.28,.8)]
    out=[rev(p,(0,0,0),X,120,True)]
    disc=Point(0,0).buffer(6.17,quad_segs=24)
    for h in HOLES:disc=disc.difference(Point(polar(HOLE_AT,h)).buffer(HOLE_R,quad_segs=8))
    out.append(ax(disc,WEB[0],WEB[1],.04))
    for h in HOLES:
        s,u=polar(HOLE_AT,h);out.append(ring(HOLE_R+.2,HOLE_R-.02,.78,WEB[0]+.1,(0,s,u),X,32,.07))
        for off in (22,33.5,45,56.5,68):                                  # five ribs between two holes
            s0,u0=polar(1,h+off);d=at(0,s0,u0);w=np.cross(d,X);th=.14
            P=Polygon([(1.3,.3),(2.6,.48),(6.2,.72),(6.2,WEB[0]+.05),(1.3,WEB[0]+.05)])      # (radius, depth)
            out.append(prism(P,-w*th/2,d,X,th,.03))
        for off in (25,45,65):                                            # fins on the back of the disc
            s0,u0=polar(1,h+off);d=at(0,s0,u0);w=np.cross(d,X)
            P=Polygon([(2.0,WEB[1]-.05),(6.1,WEB[1]-.05),(6.1,2.2),(5.7,2.2)])
            out.append(prism(P,-w*.07,d,X,.14,.03))
        s0,u0=polar(1,h-22);                                              # short stubs at the rim
        for off in (-22,22):
            s0,u0=polar(1,h+off*.55);d=at(0,s0,u0);w=np.cross(d,X);out.append(prism(box(5.55,.75,6.2,WEB[0]+.05),-w*.06,d,X,.12,.03))
    # hub cap on the front, boss behind
    out.append(rev([(1.48,WEB[0]+.1),(1.48,.62),(1.40,.55),(1.22,.53),(1.22,.12),(1.12,.03),(.24,.03),(.16,.12),(0,.12)],(0,0,0),X,48))
    out.append(rev([(1.75,WEB[1]-.1),(1.75,1.55),(1.45,1.75),(1.45,2.3),(1.3,2.4)],(0,0,0),X,40))
    return put(NAME+'_pulley',out,'ps_plastic',ang=35,mod=turn)

# ---- pump body ----
UPPER=[(-3.7,.6),(3.7,.6)];LOWER=[(-3.2,-6.15),(3.2,-6.15)]     # (s,u) of the back cover bolts
BOSS=(0,-5.2)
def octa(hw,top,bot,c=1.0,r=.35,bw=None,cb=.55):
    bw=hw if bw is None else bw;sy=max(-3.0,bot+cb+.1)      # where the side starts to draw in
    P=Polygon([(-hw+c,top),(hw-c,top),(hw,top-c),(hw,sy),(bw,bot+cb),(bw-cb,bot),(-bw+cb,bot),(-bw,bot+cb),(-hw,sy),(-hw,top-c)])
    return P.buffer(-r).buffer(r,quad_segs=5)

def ear(s,u,r):
    """Lug that ties a bolt boss into the back cover."""
    i=Point(s*.72,u if u>-3 else u+.8).buffer(r*.85,quad_segs=8);o=Point(s,u).buffer(r,quad_segs=8)
    return unary_union([i,o]).convex_hull
def star(r):
    t=np.arange(36)/36*2*np.pi;return Polygon([((r*(1+.2*np.cos(6*a)))*np.cos(a),(r*(1+.2*np.cos(6*a)))*np.sin(a)) for a in t])

def torx(a,s,u,r):
    """Wide round head with a Torx socket, its underside at a, head towards +a."""
    c=Point(s,u).buffer(r,quad_segs=9);st=shapely.affinity.translate(star(r*.4),s,u)
    return [m(ax(c.difference(st),a,a+.45,.1),1),m(ax(st.buffer(.03),a,a+.12,0),2),
            m(ring(r*.72,r*.55,a+.4,a+.55,(0,s,u),X,28,.05),1)]

def threaded(c,d,a0,a1,ro,bore):
    """Boss along d from a0 to a1 with a blind threaded hole at a1."""
    out=[ring(ro,bore,a0,a1,c,d,32,.12),m(cyl(bore+.03,a0,a1-.7,c,d,16,.03),2)]
    for k in range(4):out.append(m(ring(bore+.02,bore-.07,a1-.62+k*.15,a1-.54+k*.15,c,d,20,.025),1))
    return out

def body():
    out=[]
    # nose round the shaft and the front face
    out.append(rev([(1.0,2.2),(1.2,2.3),(1.5,2.35),(1.5,3.0),(2.0,3.1),(2.0,4.0)],(0,0,0),X,48))
    out.append(ax(rr(2.0,2.0,.5,(0,-.2)),3.2,4.1,.15))
    # front housing
    out.append(ax(octa(4.05,2.45,-5.5,1.1,bw=3.95),3.8,8.62,.28))
    # ledge across the written face, at the joint
    out.append(ax(rr(3.2,.28,.2,(0,2.38)),7.9,8.62,.1))
    # joint line, then the back cover (upper part deeper than the lower)
    out.append(m(ax(octa(3.9,2.3,-5.35,1.1,bw=3.8),8.55,8.85,0),0))
    out.append(ax(octa(4.05,2.45,-5.5,1.1,bw=3.95),8.78,9.55,.2))
    out.append(ax(octa(3.95,2.35,-3.1,1.0),9.3,10.9,.32))
    for s,u in UPPER:out.append(ax(ear(s,u,1.22),8.82,10.6,.25))
    for s,u in LOWER:out.append(ax(ear(s,u,1.0),8.82,9.52,.18))
    out.append(rev([(3.35,9.4),(3.3,9.75),(3.0,10.0),(0,10.05)],(0,0,-2.2),X,56))
    for s,u in UPPER:
        out.append(cyl(1.2,7.7,11.7,(0,s,u),X,32,.35));out+=torx(11.65,s,u,1.05)
    for s,u in LOWER:
        out.append(cyl(.98,7.6,9.6,(0,s,u),X,28,.3));out+=torx(9.55,s,u,.88)
    out+=threaded((0,*BOSS),X,8.8,11.75,1.22,.42)
    # front: threaded bosses seen through the pulley holes, lower lugs
    for s,u in ((-2.1,-3.3),(-2.5,.9)):out+=threaded((0,s,u),-X,-4.3,-2.9,.85,.36)
    for s in (-1,1):out.append(cyl(.8,3.4,5.6,(0,s*3.25,-4.9),X,24,.18))
    # port side (+s): pad, stub seat, outlet port with no union, small threaded hole
    out.append(prism(Polygon([(4.5,-4.0),(7.6,-4.0),(9.6,0),(9.6,2.1),(6.4,2.1),(4.5,-.6)]).buffer(-.3).buffer(.3),(0,4.55,0),X,Z,.65,.18))
    out.append(cyl(1.45,3.8,4.9,(9.0,0,1.25),Y,36,.15))
    out.append(ring(1.3,.82,3.8,4.9,(6.1,0,-2.75),Y,36,.14));out.append(m(cyl(.85,3.9,4.25,(6.1,0,-2.75),Y,28,.04),2))
    out+=threaded((5.35,0,-1.3),Y,3.9,4.75,.55,.26)
    # suction stub
    out.append(m(ring(1.12,.62,4.8,5.55,(8.9,0,1.3),Y,36,.14),0))
    out.append(m(rev([(.62,5.3),(.82,5.3),(.82,7.05),(.97,7.2),(.97,7.35),(.85,7.45),(.85,7.62),(.74,7.72),(.62,7.66)],(8.9,0,1.3),Y,36,True),3))
    out.append(m(cyl(.66,5.2,5.6,(8.9,0,1.3),Y,24,.03),2))
    # label on the face away from the writing (top, as fitted)
    out.append(m(prism(rr(1.1,3.15,.18,(6.15,0)),(0,0,-5.56),X,Y,.12,.02),4))
    return put(NAME,out,['ps_alu','ps_bolt','ps_dark','ps_stub','ps_label'],ang=35,mod=turn)

# ---- bracket: plate under the label face, strip to the pulley rim, rim guard, pipe clip ----
def strip(path,s,width,th):
    """Flat bar: centre line path in (a,u), width along s, thickness th."""
    L=shapely.LineString(path).buffer(th/2,cap_style='flat',join_style='round',quad_segs=6)
    return prism(L,(0,s+width/2,0),X,Z,width,min(.07,th/3))

def arc_band(r0,r1,t0,t1,a0,a1):
    """Band round the pulley axis; angles as seen from the front."""
    t=np.linspace(t0,t1,40)
    P=Polygon([polar(r1,d) for d in t]+[polar(r0,d) for d in t[::-1]]);return ax(P,a0,a1,.06)

def bracket():
    out=[]
    # plate with two holes, against the front of the label face
    P=Polygon([(3.0,-4.9),(5.0,-4.9),(5.0,-1.2),(4.5,.9),(2.2,.9),(1.9,.4),(1.9,-.7),(3.0,-1.3)]).buffer(-.3).buffer(.3)   # (a,s)
    for s in (-.3,1.2):P=P.difference(Point(2.55 if s<.5 else 2.75,s*-1).buffer(.34,quad_segs=8))
    P=shapely.affinity.scale(P,1,-1,origin=(0,0))                        # s positive towards the stub
    out.append(prism(P,(0,0,-5.82),X,Y,.32,.07))
    # strip: from the plate down to the rim guard
    out.append(strip([(4.4,-5.66),(3.4,-5.7),(2.9,-6.2),(1.9,-8.3),(1.4,-8.75),(.6,-8.7),(.25,-8.2),(.25,-6.6)],3.5,1.5,.3))
    # guard round the rim
    out.append(arc_band(7.35,7.65,205,283,-.15,.95))
    out.append(arc_band(7.35,7.65,200,234,-.9,1.35))
    # pipe clip: C shape seen from the side
    c=np.array((-2.35,-9.95));t=np.radians(np.linspace(40,-205,36));C=[tuple(c+1.6*np.array((np.cos(a),np.sin(a)))) for a in t]
    tail=[(-4.0,-8.95),(-4.5,-8.8),(-4.75,-8.45)]
    path=[(.3,-7.7),(-.45,-8.35)]+C+tail
    out.append(strip(path,3.5,1.8,.28))
    return put(NAME+'_bracket',out,'ps_steel',ang=35,mod=turn)

def build():return [body(),pulley(),bracket()]
