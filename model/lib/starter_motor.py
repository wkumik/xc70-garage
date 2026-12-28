"""Starter motor, Bosch 0 001 109 264 / Volvo 30724473 (D5 2.4): motor can, drive-end housing with mounting flange,
solenoid, pinion and the battery terminal nut.
Coordinates cm: x left, y rear, z up. Origin: on the pinion axis at the mounting flange face (bolts to the bell housing).
Axis along x: nose and pinion toward -x, motor toward +x. The solenoid is drawn straight up (+z); the roll angle as
fitted in the car is not known and is set at placement.

SOURCES
 A breaker's ad, one starter from a 2.4D (looked at only, nothing copied): olx-parts/engine/oto6151304105
 01 side (solenoid up, nose left), 02 the other side, 03 front (flange face, nose), 04 pinion through the nose window,
 05 rear (end cap, terminals), 06 stamped numbers (07-12 repeat 01-06).
SEEN IN THE PHOTOS
 black motor can with stamped slots, rear cap with a diamond bearing plate (2 cross-head screws), centre boss and
 2 through-bolts; rubber lead bush on top and a sleeved lead to the lower solenoid stud; cast drive-end housing with
 ribs, three-cornered flange (2 holes and 1 dowel pin), domed nose open underneath; solenoid with black end cap,
 battery stud with flanged nut, motor stud with nut, small trigger stud; 2 screws on the front of the solenoid seat.
ESTIMATES
 EVERY size. Scale: flanged M8 nut on the battery stud (18 mm flange) in photos 01/02, giving a motor can of 7.6 cm
 and about 47 px/cm in photo 01; flange outline and holes from photo 03 at 68 px/cm (matched to the flange height in
 photo 01). Pinion: 10 teeth counted from one oblique close-up (04), outside 3.0 cm; its rest position along x.
 Hole bores 1.0 cm, pin 1.1 cm. Depth of the pockets in the flange face and all casting thicknesses.
LEFT OUT  lettering and numbers (stamped and painted), the clutch and lever behind the pinion, anything inside the
 housing, casting texture, the exact shape of the casting webs hidden between the solenoid and the motor."""
import numpy as np,bpy
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,hexa,solid,X,Y,Z

NAME='starter_motor'
SPEC='engine/starter_motor'
ORIGIN='pinion axis at the mounting flange face'

M=kit.MAT.setdefault
M('starter_alu',((.17,.165,.155),.55,.55,1));M('starter_black',((.017,.017,.018),.35,.36,1))
M('starter_zinc',((.11,.098,.072),.7,.48,1));M('starter_steel',((.27,.26,.25),.9,.34,1))
M('starter_bake',((.012,.012,.013),0,.5,1));M('starter_sleeve',((.45,.41,.30),0,.8,1));M('starter_copper',((.04,.23,.21),.3,.6,1))
AL,BK,ZN,ST,BA,SL,CU='starter_alu','starter_black','starter_zinc','starter_steel','starter_bake','starter_sleeve','starter_copper'

R=3.8                    # motor can radius
J=6.9; END=20.75         # can: joint with the drive housing, rear face
SOL=6.95                 # solenoid axis height
H1=(5.29,-1.65); H2=(-3.31,3.82); PIN=(2.87,4.74)       # flange: holes and dowel, (y,z)
FLANGE=[(6.43,-1.76),(5.5,-3.24),(.3,-4.4),(-1.7,-4.34),(-3.0,-3.53),(-4.04,-1.76),(-4.3,-.3),(-4.3,4.26),(-3.75,4.75),
        (2.13,5.3),(2.87,5.75),(3.75,5.3),(5.37,.9),(6.3,-.6)]
BORE=2.55                # pinion pocket

def yz(P,x0,x1,bev=.12):return prism(P,(x0,0,0),Y,Z,x1-x0,bev)
def xz(P,hw,bev=.2):return prism(P,(0,hw,0),X,Z,2*hw,bev)          # side outline (x,z), across the car -hw..hw
def disc(p,r,q=12):return Point(*p).buffer(r,quad_segs=q)

def grab(o):
    """Mesh of an object as (V,F) in cm; the object is removed."""
    me=o.data;V=np.array([tuple(v.co) for v in me.vertices])*10;F=[tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o);bpy.data.meshes.remove(me);return V,F

def cross_screw(p,d,r=.42,h=.22):
    """Pan head with a cross recess, seat at p, head along d."""
    u,v,d=hx.frame(d);c=unary_union([box(-r*.6,-r*.13,r*.6,r*.13),box(-r*.13,-r*.6,r*.13,r*.6)])
    return [prism(disc((0,0),r,6).difference(c),p,u,v,h,0),prism(disc((0,0),r*.8),p,u,v,h*.45,0)]

# ---- drive-end housing ----
def housing():
    F=Polygon(FLANGE).buffer(-.5).buffer(.5,quad_segs=8)
    base=yz(F,.25,.95,.14)
    o=put('starter_tmp',[base],AL)
    # raised rim and bosses on the mounting face (x=0)
    rim=F.difference(F.buffer(-.42))
    add=[yz(rim,0,.34,.06)]+[yz(disc(p,r),0,.4,.07) for p,r in ((H1,.95),(H2,.95),(PIN,.82))]
    # round body back to the motor can
    add.append(rev([(3.55,.6),(3.66,1.1),(3.66,5.9),(3.82,6.1),(3.82,J-.12),(3.7,J+.02)],(0,0,0),X,56))
    # lever housing and solenoid seat
    add.append(xz(Polygon([(.8,2.6),(3.2,5.5),(3.25,8.0),(3.55,8.3),(5.4,8.3),(5.4,2.6)]),1.65,.3))
    add.append(rev([(2.3,5.25),(2.5,5.45),(2.5,6.6),(2.42,6.75),(2.42,7.45),(2.3,7.56)],(0,0,SOL),X,48))
    add.append(xz(Polygon([(4.9,8.0),(7.2,8.0),(7.2,9.1),(6.85,9.45),(5.3,9.45),(4.9,9.05)]),1.25,.45))                       # top boss
    add.append(xz(Polygon([(2.6,5.5),(6.5,5.5),(6.8,5.75),(6.8,5.95),(2.85,5.95)]),2.2,.12))   # ledge below the solenoid
    add.append(xz(box(5.2,2.6,J,5.2),2.1,.3))                             # neck between seat and body
    # ribs: one each side at axis height, gussets from the flange
    for s in (-1,1):
        add.append(prism(Polygon([(.7,s*3.2),(5.0,s*3.2),(5.0,s*3.75),(.7,s*4.05)]),(0,0,-.5),X,Y,.45,.1))
    add.append(prism(Polygon([(.7,2.0),(3.2,5.6),(3.2,4.0),(1.6,2.0)]),(0,-1.55,0),X,Z,.5,.1))
    for py,pz in (H1,H2):                                                 # webs from the hole bosses to the body
        a=np.arctan2(pz,py);u=np.array([0,np.cos(a),np.sin(a)]);v=np.cross(X,u);d=np.hypot(py,pz)
        add.append(prism(Polygon([(.8,3.3),(.8,d+.35),(1.5,d+.35),(4.3,3.3)]),-v*.3,X,u,.6,.12))
    for s in add:solid(o,'UNION',[s])
    cut=[cyl(BORE,-1,3.3,(0,0,0),X,48,0)]
    cut+=[cyl(.5,-1,2.2,(0,p[0],p[1]),X,24,.03) for p in (H1,H2)]
    cut+=[cyl(.68,.95,5.0,(0,p[0],p[1]),X,24,.05) for p in (H1,H2)]       # clearance behind the holes
    # shallow pockets in the mounting face
    for P in (Polygon([(3.7,-.9),(5.2,-.3),(3.9,2.4),(3.2,1.4)]),Polygon([(-3.8,-.4),(-3.8,2.6),(-3.0,1.9),(-3.0,-.2)]),
              Polygon([(-1.7,3.6),(1.5,4.0),(1.2,4.55),(-1.9,4.3)])):
        cut.append(yz(P.buffer(-.12).buffer(.12),-.5,.5,.05))
    for s in cut:solid(o,'DIFFERENCE',[s])
    return grab(o)

def nose():
    out=[(3.45,.05),(3.3,-.45),(2.9,-.85),(2.2,-1.2),(1.5,-1.38),(1.34,-1.72),(1.0,-1.72)]
    inn=[(.95,-1.3),(1.8,-.95),(2.45,-.6),(2.8,-.2),(2.95,.3)]
    o=put('starter_tmp',[rev(out+inn+[(2.95,.6),(3.45,.6)],(0,0,0),X,56,True)],AL)
    solid(o,'UNION',[ring(1.3,.62,-1.72,-.9,(0,0,0),X,32,.08)])
    solid(o,'UNION',[cyl(.66,-1.3,-1.0,(0,0,0),X,24,.04)])                 # bearing bottom
    # the window for the ring gear: open below
    solid(o,'DIFFERENCE',[prism(Polygon([(-5,-6),(5,-6),(5,-1.9),(1.6,-1.25),(-1.6,-1.25),(-5,-1.9)]),(-2.5,0,0),Y,Z,2.75,.1)])
    solid(o,'DIFFERENCE',[cyl(.95,-2.4,-1.5,(0,0,0),X,32,.04)])
    solid(o,'DIFFERENCE',[cyl(.62,-2.4,-.8,(0,3.15,.9),X,20,.03)])        # notch in the edge of the dome
    return grab(o)

# ---- motor can ----
def can():
    prof=[(3.6,J),(R,J+.1),(R,END-.5),(R-.05,END-.22),(R-.18,END-.05),(R-.35,END),(R-.45,END-.04),(R-.5,END-.16),(0,END-.16)]
    o=put('starter_tmp',[rev(prof,(0,0,0),X,72)],BK)
    for s in (-1,1):
        cut=[prism(rr(.24,.58,.08,(9.65,.7)),(0,s*4.5,0) if s>0 else (0,s*3.68,0),X,Z,.82,0)]
        for x,z in ((10.4,-1.5),(15.65,-1.62)):
            y=np.sqrt(R*R-z*z)-.08
            for dz in (-.22,.22):
                cut.append(prism(rr(.26,.08,.05,(x,z+dz)),(0,y+.6,0) if s>0 else (0,-y,0),X,Z,.6,0))
        for c in cut:solid(o,'DIFFERENCE',[c])
    return grab(o)

def rear_end():
    P=[]
    d=Polygon([(-.55,2.55),(.55,2.55),(1.4,.55),(1.4,-.55),(.55,-2.85),(-.55,-2.85),(-1.4,-.55),(-1.4,.55)]).buffer(-.3).buffer(.3,quad_segs=8)
    P.append((*yz(d,END-.2,END+.12,.08),0))
    P.append((*rev([(1.0,END),(.95,END+.25),(.72,END+.35),(.68,END+.75),(.55,END+.9),(.25,END+.95)],(0,0,0),X,32),0))
    for z in (2.0,-2.3):P+=[(*s,1) for s in cross_screw((END+.1,0,z),X,.36,.2)]
    for a in (4,184):                                                       # through-bolts
        y,z=3.08*np.cos(np.radians(a)),3.08*np.sin(np.radians(a))
        P.append((*cyl(.6,END-.3,END-.04,(0,y,z),X,24,.05),1))
        P.append((*prism(hexa(.8),(END-.1,y,z),Y,Z,.62,.08),1))
    return P

def lead():
    """Rubber bush on the can and the sleeved lead to the motor stud of the solenoid."""
    P=[]
    a=np.radians(14);u=np.array([0,np.cos(a),np.sin(a)]);w=np.array([0,-np.sin(a),np.cos(a)])     # bush, tipped toward -y
    P.append((*prism(rr(1.2,.3,.12,(0,3.95)),(18.3,0,0),u,w,2.2,.08),2))
    P.append((*prism(rr(.6,.45,.25,(0,3.75)),(19.0,0,0),u,w,1.9,0),2))
    path=spline([(19.4,-1.0,3.9),(18.4,-.95,4.35),(17.0,-.7,4.42),(15.4,-.35,4.48),(14.9,-.2,4.55)],6)
    P.append((*sweep(path,.43,16),3))
    P.append((*sweep(spline([(15.15,-.28,4.5),(14.75,-.15,4.62),(14.45,-.02,5.05),(14.3,.05,5.6)],6),.34,12),4))
    for x in (14.95,18.0):
        y,z=(-.22,4.52) if x<16 else (-.86,4.39)
        P.append((*cyl(.47,x-.18,x+.18,(0,y,z),X,16,.06),4))
    P.append((*yz(disc((.08,5.75),.55),14.12,14.42,.06),4))
    return P

def body():
    parts=[(*housing(),0),(*nose(),0),(*can(),1)]
    V,F=cyl(.55,-.82,.6,(0,*PIN),X,28,.14);parts.append((V,F,2))           # dowel pin
    for y in (-1.45,1.55):                                                  # screws on the front of the solenoid seat
        parts+=[(*s,2) for s in hx.allen((3.25,y,5.55 if y>0 else 5.3),-X,.42,.5,.22,.2,.34)]
        parts.append((*cyl(.58,3.1,3.7,(0,y,5.55 if y>0 else 5.3),X,24,.08),0))
    rest=rear_end();rest=[(V,F,{0:0,1:2}[m]) for V,F,m in rest]
    ld=lead();ld=[(V,F,{2:3,3:4,4:5}[m]) for V,F,m in ld]
    return put(NAME,parts+rest+ld,[AL,BK,ST,BA,SL,CU])

# ---- solenoid ----
def solenoid():
    c=(0,0,SOL);P=[]
    P.append((*rev([(2.2,7.5),(2.42,7.65),(2.42,8.0),(2.36,8.06),(2.36,8.14),(2.42,8.2),(2.42,12.05),(2.34,12.2),(2.34,12.45),(2.05,12.5)],c,X,56),0))
    P.append((*rev([(2.12,12.3),(2.2,12.45),(2.2,12.62),(2.08,12.72),(2.02,13.55),(1.85,13.85),(1.6,13.92)],c,X,48),1))
    # terminal seats on the end cap
    P.append((*yz(unary_union([disc((0,8.05),.72),disc((0,5.78),.72),LineString([(0,8.05),(0,5.78)]).buffer(.42)]),13.7,14.18,.1),1))
    P.append((*yz(rr(.42,.55,.15,(1.25,6.5)),13.7,14.3,.08),1))
    P.append((*prism(rr(1.15,.17,.1,(0,7.0)),(13.7,0,0),Y,Z,.75,.06),1))
    # battery stud (the nut is its own object)
    prof=[(.4,13.9)]
    for x in np.arange(14.3,15.3,.125):prof+=[(.4,x),(.33,x+.06),(.4,x+.11)]
    P.append((*rev(prof+[(.34,15.45)],(0,0,8.05),X,20),2))
    # motor stud with its nut
    P.append((*prism(hexa(1.1),(14.38,.08,5.75),Y,Z,.45,.07),2))
    prof=[(.32,14.0)]
    for x in np.arange(14.85,15.6,.11):prof+=[(.32,x),(.26,x+.055),(.32,x+.095)]
    P.append((*rev(prof+[(.26,15.75)],(0,.08,5.75),X,16),2))
    # trigger stud
    P.append((*rev([(.42,14.1),(.42,14.5),(.24,14.55),(.24,15.0),(.18,15.1)],(0,1.25,6.48),X,16),2))
    return put(NAME+'_solenoid',P,[ZN,BA,ST])

def terminal_nut():
    p=(0,0,8.05);o=put(NAME+'_terminal_nut',[rev([(.42,14.6),(.82,14.62),(.9,14.7),(.9,14.8),(.74,14.88)],p,X,32),
                                               prism(hexa(1.3),(14.84,0,8.05),Y,Z,.72,.09)],ST)
    solid(o,'DIFFERENCE',[cyl(.34,15.25,16,p,X,20,0)])
    return o

# ---- pinion ----
def gear(n=10,ro=1.5,rf=1.08):
    pts=[]
    for i in range(n):
        a=2*np.pi*i/n;s=2*np.pi/n
        for f,r in ((-.34,rf),(-.19,ro-.1),(-.12,ro),(.12,ro),(.19,ro-.1),(.34,rf),(.5,rf-.02)):pts.append((r*np.cos(a+f*s),r*np.sin(a+f*s)))
    return Polygon(pts)

def pinion():
    g=gear();o=put(NAME+'_pinion',[prism(g,(.45,0,0),Y,Z,1.85,.1)],ST,ang=30)
    solid(o,'INTERSECT',[rev([(1.2,.4),(1.52,.75),(1.52,2.4)],(0,0,0),X,60)])       # chamfered lead-in on the teeth
    for s in (rev([(.9,.3),(.9,.5),(.8,.55)],(0,0,0),X,32),cyl(.66,-1.05,.6,(0,0,0),X,32,.06),
              cyl(.88,-.86,-.55,(0,0,0),X,32,.07),cyl(1.9,2.25,3.35,(0,0,0),X,40,.2)):
        solid(o,'UNION',[s])
    return o

def build():
    return [body(),solenoid(),pinion(),terminal_nut()]
