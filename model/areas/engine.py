"""Engine bay, first version: bay structure and what is seen with the engine cover on.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. The engine is transverse, timing belt at the right.

SOURCES
 Owner's photos engine/IMG_20261228_1356xx (phone, 2026-12-28): 135623 and 135631 front views with the cover on,
 135633 right corner close, 135652/135654 cover off, 135706/135708 side views.
SEEN IN THE PHOTOS
 right (from the strut tower forward): strut tower, coolant expansion tank (green cap), power steering reservoir (black cap),
 engine control unit box with the Volvo belt exchange sticker and a yellow belt warning (named by Gemini; was taken for the belt cover),
 upright timing belt cover next to the head, washer filler (blue cap) at the front corner. Black strut-to-strut bar behind the engine.
 left: strut tower, fuse box (lid with two stickers), air filter box in front of it, flow meter and a ribbed hose going inboard.
 middle: engine cover "VOLVO COMMON RAIL DIESEL" with the oil filler cap at its right end, charge air hose at the front,
 black lock carrier across the front with yellow stickers and the bonnet latch.
ESTIMATES
 EVERY size and position below. Measured only: the neighbours (wheel well wall x 61.2, bonnet underside, cowl, headlamps, grille).
 No tape in the photos; sizes read off by eye against the strut tops and the headlamps.
LEFT OUT (next rounds): what is under the cover (head, injectors, rail), belts and pulleys, turbo, heat shield, wiring, labels' text,
 lettering on the cover, bonnet hinges and stay.
ROUND 3 (Gemini's list, board #30): ECM box outboard, timing cover shorter, upper hose to radiator, brace lower.
 ROUND 2 (with Gemini's review, 2026-12-28): air box against the inner wing, one low cover sloping forward, slim fuse box,
 intake duct high behind the lock carrier, narrow sloping inner-wing rail, bigger strut towers."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,loft,rr,hexbolt,fix,many,X,Y,Z
REPLACES=()
M=kit.MAT.setdefault
M('alu_cast',((.36,.36,.345),.25,.55,1));M('alu_dirty',((.16,.155,.145),.2,.7,1));M('rubber',((.02,.02,.021),0,.75,1));M('bolt',((.30,.27,.21),.8,.45,1))
M('cover_black',((.028,.028,.03),0,.62,1));M('tank',((.52,.47,.36),0,.45,1));M('cap_green',((.03,.30,.25),0,.45,1))
M('cap_blue',((.03,.12,.55),0,.4,1));M('sticker_yellow',((.85,.65,.02),0,.5,1));M('sticker_white',((.75,.75,.72),0,.5,1))
PA,PL,CB,RB,AL='paint','plastic','cover_black','rubber','alu_cast'
# ---- positions (cm, all estimates) ----
STRUT=(56.,10.,80.)          # strut top centre (left; right mirrored)
APRON_Z=72.8                 # ledge on top of the inner wing, level with the wheel well top
SCUTTLE_Y=20.                # front face of the wall under the cowl
LC_Z=69.5                    # top of the lock carrier
ENG=(-17.,-12.)              # engine centre x, y (offset to the right, gearbox on the left)
ENGINE_AT=(-14.3,-3.75,40.8) # crank axis under cylinder 3: x and y of the injectors (photos 135652, 135654, 135721),
                             # deck (crank + 24.2) at the head's base z 65; estimate until a tape on the car
COVER=(-42.,16.,-32.,4.)     # engine cover x0,x1,y0,y1 in plan
COVER_TOP=(81.,73.)          # its top at the rear and at the front edge (slopes down forward)
FUSE=(37.,-9.)               # fuse box centre
AIRBOX=(38.,-33.)            # air filter box centre

def lofx(S,m=44):
    """loft along x: S (x, centre y, centre z, half depth, half height, corner radius)"""
    V,F=loft([(x,cy,cz,a,b,r) for x,cy,cz,a,b,r in S],m);V=np.asarray(V);return fix(V[:,[1,0,2]],F)

def structure():
    # strut towers, painted, with the top plate, 3 nuts and the centre nut under a cap
    x,y,z=STRUT
    put('strut_tower',[rev([(17,-22),(15.5,-10),(13,-3),(11.8,-.6),(11.4,0),(3.2,0),(3.2,-.25),(11.3,-.25),(11.6,-.7),(12.75,-3.1),(15.25,-10.05),(16.75,-22)],(x,y,z),Z,56,True)],PA,True)
    put('strut_top_cap',[rev([(0,2.2),(1.6,2.2),(2.9,2.1),(3.4,1.6),(3.4,0),(3.2,0),(3.2,1.5),(2.7,1.9),(0,1.95)],(x,y,z),Z,24)],RB,True)
    put('strut_top_nut',[rev([(1.1,1.8),(1.1,3.2),(.8,3.5)],(x,y,z),Z,6)],hx.BO,True)
    for i,a in enumerate(np.radians((30,150,270))):put(f'strut_tower_nut_{i+1}',hexbolt((x+5.6*np.cos(a),y+5.6*np.sin(a),z),Z,1.3,1.8,1.05,.45),hx.BO,True)
    # ledge on top of the inner wing, from the lock carrier back to the scuttle, with a short wall down on the bay side
    # narrow rail, sloping down from beside the strut tower to the lock carrier's arm
    led=Polygon([(57.5,-50.5),(64,-50.5),(66.5,-20),(66.5,SCUTTLE_Y+1),(57.5,SCUTTLE_Y+1)]).difference(Point(x,y).buffer(11.6))
    led=max(getattr(led,'geoms',[led]),key=lambda g:g.area)     # the bit behind the tower is hidden under the cowl
    top=lambda q:np.interp(q,(-50.5,-2),(LC_Z,77.5))
    def bend(V):V=V.copy();k=V[:,2]>60;V[k,2]+=top(V[k,1])-APRON_Z;return V
    put('inner_wing',[prism(shapely.segmentize(led,4),(0,0,APRON_Z-.8),X,Y,.8,.2,4),prism(shapely.segmentize(box(-50.5,52,-1.5,APRON_Z),4),(57.5,0,0),Y,Z,.8,.2,4)],PA,True,mod=bend)
    # wall under the cowl, from strut to strut, and a rubber seal along the cowl's front edge
    put('scuttle_wall',[prism(box(-57.5,58,57.5,93.6),(0,SCUTTLE_Y+1,0),X,Z,1.,.2)],CB)
    # strut-to-strut bar with the engine's upper torque mount under it (Gemini, photos 135631, 135633, 135708, 135721)
    A=np.array((-45.,9.,80.5));C=np.array((45.,12.,81.));d=hx.unit(C-A);L=np.linalg.norm(C-A);up=hx.unit(np.cross(np.cross(d,Z),d))
    put('strut_brace',[prism(rr(2,2,.6),A,hx.unit(np.cross(up,d)),up,L,.3)],CB)
    for s_,P0 in((1,A),(-1,C)):
        put('strut_brace_bracket_r' if s_>0 else 'strut_brace_bracket',[prism(rr(3,3.5,.8,(P0[0]-s_*1.5,P0[1])),(0,0,77.5),X,Y,4,.4)],AL)
    put('scuttle_seal',[sweep(np.array([(s,11.9,93.2) for s in np.linspace(-72,72,25)]),.7,10)],RB)

def lock_carrier():
    """black plastic across the front, between the headlamps (NOT RIGHT YET: photo 135631 shows it carrying on over the lamps to the inner wings; that part is missing here)"""
    P=Polygon([(-35.5,-81),(35.5,-81),(37,-73),(40,-70),(-40,-70),(-37,-73)]).buffer(1.5).buffer(-1.5)
    for n in [k+s for k in('headlamp','headlamp_frame','headlamp_cover','headlamp_housing','headlamp_housing_ribs') for s in('','_r')]:     # ends beside the lamps, not in them
        o=bpy.data.objects.get(n)
        if o:
            V=np.array([o.matrix_world@v.co for v in o.data.vertices])*10;V=V[V[:,2]<LC_Z+1.5]
            if len(V)>2:P=P.difference(shapely.MultiPoint(V[:,:2].tolist()).convex_hull.buffer(.8))
    P=max(getattr(P,'geoms',[P]),key=lambda g:g.area)
    lc=put('lock_carrier',[prism(P,(0,0,LC_Z-2.),X,Y,2.,.4,4),prism(box(-36.5,LC_Z-12,36.5,LC_Z-1),(0,-70,0),X,Z,1.6,.3)],CB)
    put('bonnet_latch',[prism(rr(3.5,2.5,.6),(0,-76,LC_Z),X,Y,3.2,.3),cyl(.6,0,4.5,(0,-76,LC_Z+3),Z,12,.1)],'steel')
    for i,(cx,cy,w,h) in enumerate(((-24,-76,10,3.2),(24,-76,8,3.2))):
        put(f'lock_carrier_sticker_{i+1}',[prism(rr(w/2,h/2,.3,(cx,cy)),(0,0,LC_Z),X,Y,.06,0)],'sticker_yellow')

def engine():
    ex,ey=ENG
    put('engine_head',[prism(rr(23,12,2,(ex,ey-1)),(0,0,65),X,Y,6,.5)],AL)     # placeholder until engine_head.py
    x0,x1,y0,y1=COVER;rt,ft=COVER_TOP
    P=box(x0,y0,x1,y1).difference(box(x1-7,y0-1,x1+1,y0+12)).buffer(-4).buffer(4)       # front-left corner cut back for the intake hose
    def shell(V):                        # flat slab bent so the top slopes down toward the front, thinner at the front
        V=V.copy();f=np.clip((y1-V[:,1])/(y1-y0),0,1);t=9-2*f;V[:,2]=(rt-9)-(rt-ft-2)*f+V[:,2]/9*t;return V
    put('engine_cover',[prism(shapely.segmentize(P,3),(0,0,0),X,Y,9,2.2,3)],CB,ang=40,mod=shell)
    cz=lambda q:float(shell(np.array([[0,q,9.]]))[0,2])
    c=(-33.,-12.,cz(-12)-.8)
    put('oil_filler_cap',[rev([(4.1,0),(4.1,1.4),(3.8,1.9),(1,2)],c,Z,40)]+[prism(box(-3.2,-.5,3.2,.5),(c[0],c[1],c[2]+1.9),X,Y,1.1,.15)],PL)
    put('gearbox',[rev([(15.5,0),(16.5,1.5),(15,9),(11.5,17),(10,27)],(ENGINE_AT[0]+26.5,ENGINE_AT[1],ENGINE_AT[2]),X,40)],AL)   # bell face on the block's flange, on the crank axis

def right_side():
    # coolant expansion tank and its cap
    put('coolant_expansion_tank',[prism(rr(7,7,3.5,(-54,-6)),(0,0,68),X,Y,11,1.2)],'tank')     # inner side -47, clear of the timing belt cover (estimate)
    g=Point(0,0).buffer(4.4,quad_segs=10).union(box(-.9,-4.6,.9,4.6)).union(box(-4.6,-.9,4.6,.9))
    put('coolant_cap',[prism(g,(-47,-7,79),X,Y,2.4,.35)],'cap_green')
    # power steering reservoir
    put('power_steering_reservoir',[prism(rr(5,3.4,2.4,(-53,-18.5)),(0,0,67),X,Y,8.5,.8)],CB)
    put('power_steering_cap',[cyl(2.9,0,2.4,(-51,-18.5,75.5),Z,28,.3)],CB)
    # engine control unit box at the front right corner; Volvo's belt exchange sticker and the belt warning are on its lid
    P=rr(4.15,11,2.2,(-53.35,-38)).difference(box(-60,-60,-51.8,-43.3)).buffer(-.7).buffer(1.2).buffer(-.5)     # notch at the outer front corner for the washer filler (photos 135631, 135633; its size is an estimate)
    put('ecm_box',[prism(P,(0,0,50),X,Y,23.5,.8)],CB)     # -57.5..-49.2: between the inner wing and the belt drive, as in photo 135631; narrower than it looks there (estimate)
    put('ecm_box_sticker',[prism(rr(3,4.5,.3,(-53.35,-33)),(0,0,73.5),X,Y,.06,0)],'sticker_white')
    put('ecm_box_warning',[prism(rr(3.2,1.8,.3,(-53.35,-40.2)),(0,0,73.5),X,Y,.06,0)],'sticker_yellow')
    # upper timing belt cover, standing at the right end of the engine between the box and the head (photo 135727)
    P=Polygon([(0,0),(21,0),(21,23.5),(17,29.5),(4,29.5),(0,25.5)]).buffer(-2).buffer(2)
    put('timing_belt_cover',[prism(P,(ENGINE_AT[0]-26.5-5.6,-22,46),Y,Z,4.5,.6)],CB)   # 1.1 cm off the block's timing face for the sprockets
    # washer fluid filler: in the ECM box's notch, against the inner wing, behind the headlamp (photos 135631, 135633; position within about 2 cm, estimate)
    d=hx.unit((-.6,-.5,21.5));c=np.array((-55.2,-47.,50.))
    put('washer_filler_neck',[cyl(1.7,0,21.6,c,d,24,.2)],'tank')
    q=(-55.8,-47.5);lid=Point(q).buffer(2.8,32).union(shapely.MultiPoint([(q[0]+2.,q[1]-1.),(q[0]+.6,q[1]-.6)]).buffer(1.4).convex_hull).buffer(.5).buffer(-.5)   # pull tab towards the middle of the car
    put('washer_filler_cap',[prism(lid,(0,0,71.2),X,Y,1.5,.3,3),rev([(2.5,0),(2.4,.25),(1.8,.45),(.05,.5)],(*q,72.65),Z,32)],'cap_blue')

def left_side():
    fx,fy=FUSE
    put('fuse_box',[prism(rr(16,6.5,2,(fx,fy)),(0,0,64),X,Y,11,.6)],CB)
    put('fuse_box_lid',[prism(rr(16.6,7.1,2.4,(fx,fy)),(0,0,75),X,Y,2.6,.7)],CB)
    put('fuse_box_sticker',[prism(rr(3.5,2.2,.2,(fx+7,fy+1)),(0,0,77.6),X,Y,.06,0)],'sticker_white')
    put('fuse_box_sticker_2',[prism(rr(3.2,2.2,.2,(fx-5,fy-1)),(0,0,77.6),X,Y,.06,0)],'sticker_white')
    ax,ay=AIRBOX
    put('air_filter_box',[prism(rr(13,15,3,(ax,ay)),(0,0,52),X,Y,14,.6)],CB)
    put('air_filter_lid',[prism(rr(13.6,15.6,3.4,(ax,ay)),(0,0,66),X,Y,7.5,1.)],CB)
    put('air_filter_lid_stickers',[prism(rr(3.2,1.6,.2,(ax+4,ay-8+4.5*i)),(0,0,73.5),X,Y,.06,0) for i in range(4)],'sticker_white')
    put('air_flow_meter',[cyl(4,-6,0,(ax-13,ay+12,70),X,32,.3),prism(rr(1.6,2.2,.3),(ax-16,ay+12,73.6),X,Y,2.4,.2)],PL)
    P=spline([(ax-19,ay+12,70),(12,ay+12,70),(6,-18,69),(2,-12,67)],6);put('air_intake_hose',[sweep(P,4.2,20)],RB)
    # fresh air duct behind the lock carrier into the front of the air box, bellows in the middle
    P=spline([(-15,-49,64),(0,-49,64),(14,-49,63.5),(24,-50,63),(ax-8,ay-14,63)],8);put('air_intake_duct',[sweep(P,4.,20),ring(4.7,3.4,-.4,1.8,P[0],P[1]-P[0],28,.3)],RB)     # cooling.py round: front end moved back to y -49, lip closes the mouth
    T=np.gradient(P,axis=0);k=[i for i in range(len(P)) if 6<P[i,0]<17][::2]
    put('air_intake_duct_bellows',[ring(4.6,3.9,-.5,.5,P[i],T[i],28,.2) for i in k],RB)
    # cooling.py round: was 'charge_air_hose'; it is the upper radiator hose, now ends on cooling's neck on the right tank; duct front moved back over the fan shroud
    P=spline([(-27,-25,67),(-27,-36,66.5),(-28,-45,64),(-33,-50,59.5),(-35.3,-54,57),(-35.3,-58.2,57)],6);put('radiator_upper_hose',[sweep(P,3.8,20)],RB)

def parts():
    """Parts from model/lib, placed in the car. Positions are estimates until photos of the engine's front and underside."""
    import lib
    # starter: on the bell housing at the engine's front, under the intake manifold, pinion into the gearbox (+x), solenoid up
    lib.place('starter_motor',(12.2,-31,45),rz=180)                    # moved with the gearbox's bell face
    # alternator: where the old placeholder sat, pulley in the belt plane (engine_extras BELT_X -35.4), bracket foot down
    lib.place('alternator',(-46.7,-35,52))     # housing 0.4 cm behind the belt-plane pulleys
    # the engine itself: block, lower crankcase, crank, rods, pistons (model/lib), on the crank axis ENGINE_AT
    for n in ('engine_block','lower_crankcase','crank_drive'):lib.place(n,ENGINE_AT)

def build():
    structure();lock_carrier();engine();right_side();left_side();parts()
