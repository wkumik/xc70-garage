"""Engine bay extras: serpentine accessory belt, pulleys (power steering pump + spoked pulley, idler/tensioner,
A/C compressor pulley, crankshaft pulley), and turbo/exhaust & bulkhead heat shields.
(Cover lettering now lives in engine_cover.py so it conforms to the sculpted cover.)
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. Transverse engine, pulleys on the right (-x).

SOURCES
 Owner's photos engine/IMG_20261228_*.jpg (phone, 2026-12-28):
  135623, 135631 (engine cover VOLVO / COMMON RAIL DIESEL lettering & right-front belt view),
  135633, 135652, 135654, 135721 (dimpled turbo/exhaust heat shield behind head & foil bulkhead insulation),
  135727 (close-up of serpentine accessory belt, large spoked power steering pulley, smooth steel idler,
          alternator & A/C compressor pulleys).
SEEN IN THE PHOTOS
 - Serpentine 6-rib belt on the right face of the engine (x ~-35.2) running over the large spoked black power steering
   pulley (top-right, high in front of timing_belt_cover), smooth bright-steel idler/tensioner pulley, alternator
   pulley (engine.py), ribbed A/C compressor pulley (lower-front) and lower crankshaft balancer pulley.
 - Dimpled brushed-aluminium heat shield curving behind the rear of the cylinder head / exhaust side (135654, 135721),
   plus corrugated silver foil heat insulation mat on the scuttle wall tucked under strut_brace (135633, 135652, 135721).
 - Raised satin-charcoal VOLVO and COMMON RAIL DIESEL lettering across the top face of engine_cover (135623, 135631),
   named engine_cover_* so hide=engine_cover hides them together with the cover.
ESTIMATES
 EVERY size and position below is estimated from photos against engine.py neighbours (alternator (-26,-35,52),
 timing_belt_cover x -41.5..-37, ecm_box x -56.5..-37.5, engine_cover x -42..16 y -32..4 top z 81..73,
 scuttle_wall y 20, strut_brace y 9..12 z 83). Crankshaft and A/C pulley diameters/centres, idler arm shape,
 lower extent of turbo heat shield and lettering thickness/font are estimates.
ROUND 3: boldened VOLVO lettering stroke weight, trimmed bulkhead_heat_shield x1 to +2 (stopping before upper torque
 mount like 135652/135654), raised turbo_heat_shield shoulder to z 72.4 so it peeks behind injectors, added cast ribs
 on power_steering_pump housing and stepped hub flange on pulleys."""
import numpy as np,bpy
from mathutils import Matrix,Vector
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
import kit,lib
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,hexbolt,fix,unit,frame,X,Y,Z

REPLACES=('power_steering_pulley','power_steering_pump','power_steering_pump_pulley','power_steering_pump_bracket')

M=kit.MAT.setdefault
M('alu_cast',((.36,.36,.345),.25,.55,1))
M('alu_dirty',((.16,.155,.145),.2,.7,1))
M('heat_shield',((.46,.45,.43),.72,.42,1))
M('foil_shield',((.42,.41,.39),.78,.36,1))
M('belt_rubber',((.015,.015,.017),0,.82,1))
M('cover_volvo',((.14,.145,.15),.48,.30,1))
M('cover_sub',((.11,.115,.12),.28,.40,1))
M('cover_black',((.028,.028,.03),0,.62,1))
M('bolt',((.30,.27,.21),.8,.45,1))
M('brake_tank',((.72,.71,.64),0,.38,1))
M('dot4_ring',((.52,.56,.14),0,.55,1))
M('rubber',((.025,.025,.027),0,.68,1))
M('steel_pipe',((.32,.32,.31),.88,.32,1))

AL,AD,HS,FS,BR,CV,CS,CB,BO,BT,DR,RB,SP='alu_cast','alu_dirty','heat_shield','foil_shield','belt_rubber','cover_volvo','cover_sub','cover_black','bolt','brake_tank','dot4_ring','rubber','steel_pipe'

# ---- positions (cm, estimates matched to engine.py & 135727) ----
BELT_X=-47.3                   # serpentine belt mid-plane: crank damper outboard of the timing belt cover (engine.ENGINE_AT, block end -40.8)
PS_POS=(-48.56,-32.9,61.85)    # lib/power_steering_pump origin (pulley groove centre x_local=1.26 -> x=-35.40)
PS_PULLEY=(PS_POS[1],PS_POS[2],6.8) # (y, z, outer R=6.8 cm; 6PK groove root r=6.27, crest r=6.56)
IDLER_PULLEY=(-41.0,56.0,2.75) # smooth bright steel idler/tensioner pulley (clears 6.8 cm PS pulley, alternator & AC)
ALT_PULLEY=(-35.0,52.0,3.0)    # matches engine.py alternator (-47.3,-35,52), r 3.0
AC_PULLEY=(-47.0,39.5,4.9)     # lower-front A/C compressor clutch pulley, below the alternator (estimate)
CRANK_PULLEY=(-3.75,40.8,6.3)  # crankshaft damper pulley, on the crank axis (engine.ENGINE_AT)

# Matches engine.py COVER=(-42.,16.,-32.,4.), COVER_TOP=(81.,73.)
def _cover_top_z(y):
    f=np.clip((4.0-np.asarray(y,float))/36.0,0.,1.)
    return 81.0-8.0*f

def _text_on_cover(txt,cx,cy,h,thick=.20,spread=1.0,bold=0.):
    """Raised lettering lying on engine_cover's sloped top face, reading left-to-right from the front (-y)."""
    C=kit.coll()
    u=bpy.data.curves.new('ex_txt','FONT');u.body=txt;u.align_x='CENTER';u.align_y='CENTER';u.resolution_u=2
    u.space_character=spread;u.offset=bold
    o=bpy.data.objects.new('ex_txt',u);C.objects.link(o);bpy.context.view_layer.update()
    me=o.to_mesh();P=np.array([v.co for v in me.vertices]);Fs=[tuple(f.vertices) for f in me.polygons]
    o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
    if len(P)==0 or not Fs:return []
    sc=h/max(P[:,1].max()-P[:,1].min(),1e-3);xy=P[:,:2]*sc
    xy[:,0]+=cx;xy[:,1]+=cy;n=len(xy)
    z0=_cover_top_z(xy[:,1])-.05
    V=[(p[0],p[1],zb) for p,zb in zip(xy,z0)]+[(p[0],p[1],zb+thick) for p,zb in zip(xy,z0)]
    E={(f[i],f[(i+1)%len(f)]) for f in Fs for i in range(len(f))}
    F=[tuple(f[::-1]) for f in Fs]+[tuple(i+n for i in f) for f in Fs]
    F+=[(a_,b_,b_+n,a_+n) for a_,b_ in E if (b_,a_) not in E]
    return [fix(V,F)]

def cover_lettering():
    # Raised satin-charcoal VOLVO and COMMON RAIL DIESEL on engine_cover (photos 135623, 135631)
    # Named engine_cover_* so hide=engine_cover hides them cleanly with the cover
    put('engine_cover_volvo_lettering',_text_on_cover('VOLVO',-12.5,-6.2,3.6,.24,1.42,.028),CV,ang=30)
    put('engine_cover_diesel_lettering',_text_on_cover('COMMON RAIL DIESEL',-12.5,-10.2,1.42,.15,1.15,.006),CS,ang=30)

def pulleys_and_belt():
    bx=BELT_X;w=1.02            # belt half-width (total 2.04 cm, sits cleanly inside 6PK groove band 2.14 cm)
    # 1-2. Detailed ZF power steering pump, 6PK spoked pulley & rim-guard C-clip bracket (model/lib/power_steering_pump.py)
    M_ps=Matrix.Translation(Vector(PS_POS)/10.0)
    C=kit.coll()
    for o in lib.build('power_steering_pump'):
        o.data.transform(M_ps)
        o.matrix_world=Matrix.Identity(4)
        for uc in list(o.users_collection):uc.objects.unlink(o)
        C.objects.link(o)

    py,pz,_=PS_PULLEY
    ps_wrap_r=6.66             # clears 6.56 cm groove crests (including prism bevel) with zero BVH clipping

    # 3. Smooth bright steel idler / tensioner pulley + tensioner arm (photo 135727)
    iy,iz,ir=IDLER_PULLEY
    put('accessory_belt_idler_pulley',[
        cyl(ir,-w-.15,w+.15,(bx,iy,iz),X,32,.12)+(0,),
        cyl(1.05,-w-.45,-w-.1,(bx,iy,iz),X,16,.1)+(1,),
        prism(rr(.9,1.8,.4,(iy-.6,iz-.6)),(bx+.6,0,0),Y,Z,.35,.1)+(2,),
    ],['steel',BO,AL])

    # 4. A/C compressor clutch pulley (lower-front ribbed pulley, photo 135727)
    ay,az,ar=AC_PULLEY
    put('ac_compressor_pulley',[
        ring(ar,ar-.9,-w-.25,w+.25,(bx,ay,az),X,36,.12)+(0,),
        cyl(ar-.8,-w-.1,w+.2,(bx,ay,az),X,32,.15)+(1,),
        cyl(1.55,-w-.45,-w-.05,(bx,ay,az),X,20,.12)+(1,),
        cyl(5.0,w+.5,13.5,(bx,ay,az),X,24,.4)+(2,),
    ],[CB,'steel',AD])

    # 5. Crankshaft harmonic balancer pulley (lower-rear, drives belt)
    cy,cz,cr=CRANK_PULLEY
    put('crankshaft_pulley',[
        ring(cr,cr-1.1,-w-.3,w+.3,(bx,cy,cz),X,40,.15)+(0,),
        cyl(cr-1.0,-w-.1,w+.3,(bx,cy,cz),X,36,.18)+(1,),
        cyl(1.85,-w-.55,-w-.05,(bx,cy,cz),X,6,.12)+(2,),
    ],[CB,AD,BO])

    # 6. Continuous serpentine accessory belt wrapping PS -> idler -> A/C -> crank -> PS
    def arc(yc,zc,r,a0,a1,n=12):
        A=np.radians(np.linspace(a0,a1,n))
        return [(yc+r*np.cos(a),zc+r*np.sin(a)) for a in A]
    pts=(
        arc(py,pz,ps_wrap_r+.20,33,149,18)
        +arc(iy,iz,ir+.22,149,167,8)
        +arc(ay,az,ar+.22,167,255,12)
        +arc(cy,cz,cr+.22,255,393,12)
    )
    P_out=Polygon(pts).buffer(.22,join_style=1)
    P_in=Polygon(pts).buffer(-.19,join_style=1)
    belt_poly=P_out.difference(P_in)
    put('accessory_belt',[prism(belt_poly,(bx-w,0,0),Y,Z,2*w,.05)],BR,ang=38)

def heat_shields():
    # 1. Curved dimpled aluminium turbo/exhaust heat shield behind the cylinder head (photos 135654, 135721)
    prof=[(1.8,72.4),(5.4,71.8),(8.4,69.2),(9.6,64.5),(9.0,59.0),(6.8,55.0)]
    sh_poly=Polygon(prof+[(y-.38,z-.28) for y,z in prof[::-1]]).buffer(.12).buffer(-.12)
    sh_parts=[prism(sh_poly,(-35.0,0,0),Y,Z,39.5,.14)]
    for x in(-30.5,-22.0,-13.5,-5.0,2.0):
        sh_parts.append(sweep(spline([(x,2.2,72.4),(x,5.7,71.7),(x,8.6,69.0),(x,9.8,64.3)],5),.22,8))
    put('turbo_heat_shield',sh_parts,HS,ang=38)

    # 2. Corrugated foil-faced bulkhead thermal insulation mat tucked cleanly BELOW strut_brace (z 60..81.6, x -40..+2)
    fprof=[(19.2,81.6),(18.8,77.0),(18.1,71.5),(16.8,65.5),(15.4,60.2)]
    f_poly=Polygon(fprof+[(y-.65,z) for y,z in fprof[::-1]]).buffer(.18).buffer(-.18)
    def crinkle(V):
        V=V.copy()
        t=np.clip((np.abs(V[:,0]+19.0)-14.0)/8.0,0.,1.)
        V[:,2]-=t*t*3.0
        V[:,1]-=.32*np.sin(V[:,0]*.45)*np.cos(V[:,2]*.55)
        return V
    put('bulkhead_heat_shield',[prism(f_poly,(-40.0,0,0),Y,Z,42.0,.25,2.5)],FS,ang=40,mod=crinkle)

def brake_fluid():
    # White translucent brake/clutch fluid reservoir + black fluted DOT 4+ cap behind strut_brace (photos 135708, 135712)
    cx,cy=22.5,16.2
    bx,by=21.6,16.3
    parts=[
        # Lower & mid sculpted translucent tank (z 72.5..78.4, clears under strut_brace z>=78.9)
        prism(rr(5.2,3.3,1.1,(bx,by)),(0,0,72.5),X,Y,5.9,.35)+(0,),
        prism(rr(5.35,3.4,1.1,(bx,by)),(0,0,75.9),X,Y,.7,.18)+(0,),
        # Upper deck tucked cleanly behind strut_brace (y 13.8..19.6, z 78.0..79.5)
        prism(rr(5.0,2.9,1.0,(bx,16.7)),(0,0,78.0),X,Y,1.5,.3)+(0,),
        # Raised filler neck (z 79.3..80.8)
        cyl(2.15,79.3,80.8,(cx,cy,0),Z,28,.12)+(0,),
        # Two lower translucent feed spigots into master cylinder boss
        cyl(1.45,69.2,72.8,(19.1,cy,0),Z,20,.15)+(0,),
        cyl(1.45,69.2,72.8,(24.1,cy,0),Z,20,.15)+(0,),
        # Level sensor plug housing on inboard (-x) side (total x 15.8..26.8 = 11.0 cm)
        prism(rr(.7,1.0,.25,(16.5,16.1)),(0,0,73.3),X,Y,1.6,.12)+(1,),
        # Lower master-cylinder mounting boss & rear bulkhead flange meeting scuttle_wall (y 12.9..20.1, z 66.5..70.0)
        cyl(1.75,12.9,20.1,(bx,0,68.25),Y,24,.15)+(2,),
        prism(rr(3.4,1.75,.5,(bx,68.25)),(0,20.1,0),X,Z,.7,.12)+(2,),
        *[p+(3,) for p in hexbolt((bx-2.3,19.4,68.25),-Y,.55,.85,.35,.1)],
        *[p+(3,) for p in hexbolt((bx+2.3,19.4,68.25),-Y,.55,.85,.35,.1)],
    ]
    for rx in (18.2,20.2,24.8):
        parts.append(prism(rr(.28,.35,.1,(rx,13.15)),(0,0,73.2),X,Y,5.0,.08)+(0,))
    put('brake_fluid_reservoir',parts,[BT,CB,AD,BO],ang=36)

    # Black fluted twist cap with pale-yellow/olive DOT 4+ label ring on top (photo 135712)
    cap_parts=[
        rev([(2.46,80.8),(2.52,81.0),(2.52,82.65),(2.30,82.95),(0,82.95)],(cx,cy,0),Z,36)+(0,),
        ring(2.12,1.02,82.88,83.00,(cx,cy,0),Z,36,.03)+(1,),
        cyl(1.02,82.86,83.00,(cx,cy,0),Z,24,.03)+(0,),
    ]
    for a in np.radians(np.arange(18)*20):
        cap_parts.append(cyl(.14,81.0,82.55,(cx+2.46*np.cos(a),cy+2.46*np.sin(a),0),Z,8,.04)+(0,))
    put('brake_fluid_cap',cap_parts,[CB,DR],ang=36)

def power_steering_hoses():
    px,py,pz=PS_POS
    clip_c=(px-2.35,py-3.50,pz+9.95)   # (-39.01, -36.40, 71.80): centre of bracket C-clip (r_in=1.46 cm)
    stub_tip=(px+8.90,py-7.72,pz-1.30) # (-27.76, -40.62, 60.55): suction stub tip on pump
    out_pt=(px+6.10,py-4.90,pz+2.75)   # (-30.56, -37.80, 64.60): outlet port face on pump
    DX=px-(-36.66)                     # the pump moved out with the belt plane when the real engine went in; hoses follow
    sh=lambda P,w=1.:(P[0]+DX*w,P[1],P[2])

    # 1. Power steering suction hose (Volvo OE 30645081, OD 2.2 cm / r 1.1 cm, photo 135727)
    # Exits power_steering_reservoir (-Y), passes between ecm_box and timing_belt_cover, straight through real C-clip,
    # drops cleanly ahead of the pulley & below radiator_upper_hose, and sweeps onto the real suction stub tip.
    suction_pts=[
        (-50.0,-22.15,69.0),
        (-49.9,-23.6,69.0),
        (-48.3,-25.4,69.6),
        sh((-41.4,-28.4,70.7),.5),
        sh((-39.4,-31.8,71.6),.8),
        (clip_c[0],clip_c[1]+1.8,clip_c[2]),
        clip_c,
        (clip_c[0],clip_c[1]-1.8,clip_c[2]),
        sh((-38.4,-41.4,69.8),1),
        sh((-36.4,-43.4,65.8),1),
        sh((-33.5,-44.0,60.6),1),
        sh((-29.5,-43.6,59.5),1),
        (stub_tip[0],stub_tip[1]-1.8,stub_tip[2]-.15),
        (stub_tip[0],stub_tip[1]-.08,stub_tip[2]),
    ]
    suction_sp=spline(suction_pts,8)
    put('power_steering_suction_hose',[
        sweep(suction_sp,1.1,20)+(0,),
        ring(1.16,1.03,stub_tip[1]-.10,stub_tip[1]+1.95,(stub_tip[0],0,stub_tip[2]),Y,24,.03)+(0,),
        ring(1.16,.95,-22.25,-21.92,(-50.0,0,69.0),Y,24,.02)+(0,),
        ring(1.26,1.13,-23.2,-22.5,(-50.0,0,69.0),Y,24,.04)+(1,),
        ring(1.28,1.16,stub_tip[1]+.60,stub_tip[1]+1.30,(stub_tip[0],0,stub_tip[2]),Y,24,.03)+(1,),
    ],[RB,SP],ang=36)

    # 2. Cast aluminium front lifting eye lug (alu_cast) cleanly behind power_steering_pump_bracket (photo 135727)
    # Pocket: x -34.1..-32.1 (clears timing_belt_cover x<=-37 & radiator_upper_hose x>=-30.8),
    #         y -28.4..-26.15 (clears pump, bracket, engine_block y>=-26.0), z<=70.6 (clears engine_cover)
    ear=Point(-27.4,69.2).buffer(1.25,quad_segs=16)
    web=Polygon([(-28.1,65.8),(-26.16,65.8),(-26.16,69.2),(-28.1,69.2)])
    foot=Polygon([(-28.2,64.9),(-26.16,64.9),(-26.16,66.6),(-28.2,66.6)])
    lug=unary_union([ear,web,foot]).buffer(.10,join_style=1).buffer(-.10,join_style=1)
    lug=lug.difference(Point(-27.4,69.2).buffer(.72,quad_segs=16))
    eye_parts=[
        prism(lug,(-34.1,0,0),Y,Z,2.0,.05)+(0,),
        *[p+(1,) for p in hexbolt((-33.1,-28.22,65.75),-Y,.85,.4,.52,.22)],
    ]
    put('engine_lifting_eye_front',eye_parts,[AL,BO],ang=36)

    # 3. High-pressure steel power steering pipe (OD 1.0 cm / r 0.50 cm, photos 135727, 135657)
    # Exits real outlet port face on power_steering_pump with hex union nut, passes cleanly under suction stub &
    # radiator_upper_hose, rubber damper bracket anchored cleanly against engine_block (y=-26.0).
    press_pts=[
        (out_pt[0],out_pt[1]-1.25,out_pt[2]),
        (out_pt[0],out_pt[1]-2.4,out_pt[2]-1.6),
        sh((-30.8,-41.0,60.0),1),
        sh((-29.2,-40.6,58.2),0.9),
        sh((-24.8,-39.4,58.8),0.6),
        (-20.2,-37.4,60.3),
        (-16.0,-35.8,60.8),
        (-13.2,-34.4,58.6),
        (-11.4,-32.2,53.0),
        (-10.8,-30.5,48.5),
    ]
    damper_d=unit((1.,.22,0.))
    crimp_pts=spline(press_pts[6:8],6)
    put('power_steering_pressure_pipe',[
        sweep(spline(press_pts,8),.50,14)+(0,),
        cyl(.68,out_pt[1]-1.30,out_pt[1]-.06,(out_pt[0],0,out_pt[2]),Y,14,.04)+(0,),
        *[p+(2,) for p in hexbolt((out_pt[0],out_pt[1]-.10,out_pt[2]),-Y,1.55,.2,.85,.4)],
        cyl(.82,-1.25,1.25,(-20.2,-37.4,60.3),damper_d,16,.08)+(1,),
        prism(rr(.45,5.6,.2,(-20.2,-31.8)),(0,0,60.1),X,Y,.4,.05)+(0,),
        *[p+(2,) for p in hexbolt((-20.2,-27.0,60.55),Z,.85,.35,.55,.25)],
        sweep(crimp_pts,.72,14)+(1,),
        cyl(.82,-.45,.45,crimp_pts[0],unit(crimp_pts[1]-crimp_pts[0]),16,.04)+(0,),
        cyl(.82,-.45,.45,crimp_pts[-1],unit(crimp_pts[-1]-crimp_pts[-2]),16,.04)+(0,),
    ],[SP,RB,BO],ang=36)

def build():
    pulleys_and_belt();heat_shields();brake_fluid();power_steering_hoses()
