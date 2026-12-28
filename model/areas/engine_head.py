"""Engine under the cover (D5244T 5-cyl common rail diesel): cylinder head, integrated cam cover / intake manifold,
oil filler neck, 5 injectors with clamps & leak-off hose, common rail with 5 steel HP fuel pipes, glow plugs & wiring,
injector wiring harness, breather hose, intake snout/elbow, cover mounting studs, dipstick handle and oil filter cap.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. Transverse engine, timing belt on the right (-x).

SOURCES
 Owner's photos engine/IMG_20261228_*.jpg (phone, 2026-12-28):
  135652, 135654, 135657, 135700 (overhead & front-angle views with cover off),
  135703, 135706, 135708, 135712 (left-side & oblique views),
  135721 (rear-right close-up: timing cover, oil cap, injectors 1-5, clamps, leak-off hose, breather pipe, ball stud),
  135727 (front-right close-up: front cam cover, ball stud, oil filter cap, hoses).
  135631 (cover on: oil cap recess and red dipstick peeking at front edge).
SEEN IN THE PHOTOS
 - Integrated cast alu cam cover + intake plenum with raised VOLVO lettering on the middle-left deck, scalloped bolt
   ears along the front flange and a square cast boss on the right-middle deck (135654, 135657, 135712, 135721).
 - Oil filler neck cast at the right end (-x) next to timing_belt_cover, rising into oil_filler_cap.
 - 5 common-rail injectors in a row along the rear trough, tilted ~22 deg rearward, with forked clamps + Torx bolts,
   long rear 2-pin Bosch plugs with green lock clips, front HP unions and a braided black leak-off hose across their tops.
 - Forged steel common rail tucked along the front face of the head ahead of the intake flange, with pressure sensor
   (right end), regulator (left end) and 5 equal-length bent 6 mm steel HP fuel pipes arching over the plenum.
 - Integrated cast alu intake snout blending out of the front-left of the plenum, clamped to a thick curved black rubber
   elbow leading front-left into a cast alu EGR/mixer pipe (clear of air_intake_hose).
 - 5 glow plugs tucked under the rail along the front face of the head with angled rubber boots and a transverse wiring loom.
 - Sweeping corrugated injector wiring harness across the plenum branching to all 5 injectors; curved shiny black
   PCV/breather pipe crossing fore-to-aft between cyl 1 & 2; 3 rubber-tipped cover mounting ball studs;
   bright red oil dipstick pull ring and black hex-top oil filter cap in front of the head.
ESTIMATES
 EVERY size and position below is estimated from the photos against engine.py neighbours (timing_belt_cover x -41.5..-37,
 engine_block x -41..7 y -26..2 z 38..71, oil_filler_cap (-33,-12,z 76.64), engine_cover top z 73..81).
 Cylinder pitch set to 8.6 cm (published Volvo 5-cyl bore pitch is 9.1 cm; trimmed ~5% so 5 cylinders fit cleanly between
 timing_belt_cover and engine_block left end). Glow plug exact length/angle, rail sensor/regulator profiles, underside of
 cylinder head (z 65..71) and exact bolt counts (7 front intake bolts, 6 rear cam cover bolts) are estimates.
LEFT OUT: turbo/exhaust manifold at the rear, high-pressure Bosch CP3 fuel pump & vacuum pump on the left end of the cam,
 fine zip-ties and minor vacuum hoses.
ROUND 3: blended intake snout flush with plenum front wall (no protruding rear cap), removed blocky pipe clips
 obscuring VOLVO lettering, routed fuel_pipe_cyl_4 cleanly around snout, routed injector harness branches cleanly to
 rear tails of Bosch plugs, renamed per-cylinder objects *_cyl_1..5 per Claude's note.
PART #2: added upper_torque_mount() (engine_torque_mount_upper, engine_torque_bushing_upper, engine_torque_mount_bolt)
 connecting rear-left of cylinder_head/cam_cover to strut_brace while clearing engine_cover.
PART #3: added high_pressure_fuel_pump() (high_pressure_fuel_pump, hp_fuel_feed_pipe) — Bosch CP3S3 pump bolted
 to the left (+X) end of cylinder_head plus 6 mm steel HP feed pipe sweeping to fuel_rail."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,loft,rr,hexbolt,allen,fix,many,unit,X,Y,Z

REPLACES=('engine_head',)

M=kit.MAT.setdefault
M('alu_head',((.46,.45,.43),.35,.48,1))
M('alu_cast',((.36,.36,.345),.25,.55,1))
M('alu_dirty',((.16,.155,.145),.2,.7,1))
M('steel_pipe',((.54,.52,.48),.85,.30,1))
M('inj_rust',((.22,.12,.07),.45,.62,1))
M('inj_cap',((.065,.085,.072),0,.52,1))
M('clip_green',((.08,.36,.24),0,.45,1))
M('hose_gloss',((.018,.018,.020),0,.40,1))
M('rubber',((.02,.02,.021),0,.75,1))
M('cover_black',((.028,.028,.03),0,.62,1))
M('bolt',((.30,.27,.21),.8,.45,1))
M('brass',((.55,.42,.15),.85,.38,1))
M('dipstick_red',((.65,.025,.025),0,.35,1))
M('cp3_iron',((.045,.046,.050),.55,.52,1))
M('valve_white',((.78,.77,.74),0,.45,1))

AH,AL,AD,SP,IR,IC,CG='alu_head','alu_cast','alu_dirty','steel_pipe','inj_rust','inj_cap','clip_green'
HG,RB,CB,BO,BR,DR,CI,VW='hose_gloss','rubber','cover_black','bolt','brass','dipstick_red','cp3_iron','valve_white'

# ---- positions (cm, all estimates matched to engine.py neighbours) ----
CYL_X=(-31.5,-22.9,-14.3,-5.7,2.9)   # 5 cylinders right-to-left, 8.6 cm pitch
HEAD_X=(-36.8,6.8)                    # transverse span (meets timing_belt_cover at -37)
HEAD_Y=(-24.2,1.2)                    # fore-aft span of cylinder head casting
HEAD_Z=(65.0,71.2)                    # base inside engine_block, top clears block's z 71.0
OIL_NECK=(-33.0,-12.0)                # matches oil_filler_cap in engine.py
INJ_Y=-2.6                            # row of 5 injectors along rear trough
INJ_TILT=np.radians(22.)              # tilted rearward (+y) from +z
RAIL_Y=-22.6                          # common rail tucked along front face of head
RAIL_Z=71.7                           # rail centre height
GLOW_Y=-24.0                          # glow plugs tucked under/ahead of rail
SNOUT_X=-6.8                          # cast intake snout centre x (front-left-of-centre)

def _plenum_z(y):
    """Top z of the raised intake plenum deck (slopes gently forward)."""
    return np.interp(y,(-19.5,-5.8),(73.2,74.7))

def _text_mesh_sloped(txt,cx,cy,h,thick=.20,rot_deg=0.):
    """Raised cast lettering sitting cleanly on top of the sloped intake plenum deck."""
    C=kit.coll()
    u=bpy.data.curves.new('eh_txt','FONT');u.body=txt;u.align_x='CENTER';u.align_y='CENTER';u.resolution_u=2
    o=bpy.data.objects.new('eh_txt',u);C.objects.link(o);bpy.context.view_layer.update()
    me=o.to_mesh();P=np.array([v.co for v in me.vertices]);Fs=[tuple(f.vertices) for f in me.polygons]
    o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
    if len(P)==0 or not Fs:return []
    sc=h/max(P[:,1].max()-P[:,1].min(),1e-3);xy=P[:,:2]*sc
    a=np.radians(rot_deg);R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);xy=xy@R.T
    xy[:,0]+=cx;xy[:,1]+=cy;n=len(xy)
    z_base=_plenum_z(xy[:,1])-.06
    V=[(p[0],p[1],zb) for p,zb in zip(xy,z_base)]+[(p[0],p[1],zb+thick) for p,zb in zip(xy,z_base)]
    E={(f[i],f[(i+1)%len(f)]) for f in Fs for i in range(len(f))}
    F=[tuple(f[::-1]) for f in Fs]+[tuple(i+n for i in f) for f in Fs]
    F+=[(a_,b_,b_+n,a_+n) for a_,b_ in E if (b_,a_) not in E]
    return [fix(V,F)]

def head_and_cam_cover():
    x0,x1=HEAD_X;y0,y1=HEAD_Y;z0,z1=HEAD_Z
    # 1. Cylinder head casting (z 65.0..71.2) with stepped perimeter & cast runner ribs
    hp=rr((x1-x0)/2,(y1-y0)/2,1.6,((x0+x1)/2,(y0+y1)/2))
    parts=[prism(hp,(0,0,z0),X,Y,z1-z0,.35)]
    for x in CYL_X:
        parts.append(prism(rr(2.3,1.2,.4,(x,y0-.3)),(0,0,z0+2.0),X,Y,3.6,.18))
    put('cylinder_head',parts,AL,ang=38)

    # 2. Integrated cam cover base plate with scalloped bolt ears along front & rear flanges
    f_bx=np.linspace(-34.6,4.8,7);r_bx=np.linspace(-35.2,5.2,6)
    base_p=rr((x1-x0)/2,10.8,1.5,((x0+x1)/2,-10.3))
    ears=[Point(x,-21.2).buffer(1.15,quad_segs=6) for x in f_bx]+[Point(x,.3).buffer(1.1,quad_segs=6) for x in r_bx]
    base_p=unary_union([base_p]+ears).buffer(.4).buffer(-.4)
    rear_lip=unary_union([rr((x1-x0)/2,.85,.4,((x0+x1)/2,.2))]+[Point(x,.3).buffer(1.05,quad_segs=6) for x in r_bx]).buffer(.3).buffer(-.3)
    cc_parts=[
        prism(base_p,(0,0,z1-.1),X,Y,1.45,.26),
        prism(rear_lip,(0,0,z1+1.1),X,Y,1.15,.22),
    ]
    # injector boss pedestals & cast pocket dividers along rear trough (photo 135721)
    for x in CYL_X:
        cc_parts.append(cyl(1.85,0,1.25,(x,INJ_Y,z1+1.1),Z,24,.15))
    # cast divider webs between injector pockets
    for x in(-27.2,-18.6,-10.0,-1.4):
        cc_parts.append(prism(rr(.55,2.4,.2,(x,-2.8)),(0,0,z1+1.1),X,Y,1.2,.15))
    # left-end cam housing bulge (around x 4..7, y -16..-4)
    cc_parts.append(prism(rr(2.2,6.2,1.2,(5.0,-10.0)),(0,0,z1+1.0),X,Y,2.4,.35))
    put('cam_cover',cc_parts,AH,ang=38)

    # 3. Sculpted integrated intake manifold plenum deck (sloped gently down toward front)
    # Contoured silhouette matching 135654/135657: narrows slightly near oil neck, swells around intake snout
    pl_main=Polygon([
        (-29.0,-17.8),(-19.5,-18.8),(-11.2,-19.8),(-3.2,-19.8),(5.8,-18.2),
        (6.0,-6.2),(-15.0,-5.8),(-28.8,-6.2)
    ]).buffer(-1.6).buffer(1.6)
    pl_right=rr(4.2,4.4,1.6,(-32.2,-11.8))      # raised pad around the oil filler neck
    pl_poly=unary_union([pl_main,pl_right]).buffer(.8).buffer(-.8)
    def slope_plenum(V):
        V=V.copy()
        t=np.clip((V[:,2]-72.4)/2.3,0,1)
        top_z=_plenum_z(V[:,1])
        V[:,2]=72.4+t*(top_z-72.4)
        return V
    im_parts=[prism(shapely.segmentize(pl_poly,2.2),(0,0,72.4),X,Y,2.3,.48,2.2)]
    # 5 cast intake runner swellings along the front slope of the plenum
    for x in CYL_X:
        if x>-28.:
            im_parts.append(prism(rr(2.2,2.1,.85,(x,-19.5)),(0,0,71.4),X,Y,1.95,.32))
    # Cast stiffening ribs on the top deck & distinctive square cast lug near cyl 1-2 (photo 135721)
    put('intake_manifold',im_parts,AH,ang=38,mod=slope_plenum)

    # Raised cast VOLVO lettering + cast square lug on top of the sloped deck (outside slope_plenum!)
    deck_details=_text_mesh_sloped('VOLVO',-.6,-11.2,2.3,.24,rot_deg=0.)
    # Square cast boss seen between oil cap and breather pipe in 135721
    bz=float(_plenum_z(-8.5))
    deck_details.append(prism(rr(1.05,1.05,.22,(-26.8,-8.5)),(0,0,bz-.3),X,Y,1.25,.14))
    # Cast front-right breather fitting boss on front edge of plenum
    deck_details.append(cyl(.95,0,1.6,(-24.2,-20.2,71.8),Z,16,.12))
    put('intake_manifold_cast_marks',deck_details,AH,ang=32)

    # Front flange bolts (7 bolts) and rear cam cover bolts (6 bolts)
    f_bolts=[hexbolt((x,-21.2,z1+1.33),Z,1.0,1.4,.8,.32) for x in f_bx]
    r_bolts=[hexbolt((x,.3,z1+2.22),Z,1.0,1.4,.8,.32) for x in r_bx]
    many('cam_cover_bolt',f_bolts+r_bolts,BO)

def oil_filler():
    # Oil filler neck rising from right end of cam cover to meet engine.py's oil_filler_cap (base z 76.64)
    ox,oy=OIL_NECK
    neck=rev([
        (4.15,72.0),(4.15,73.1),(3.7,73.7),(3.35,74.1),(3.35,76.3),(3.62,76.45),(3.62,76.72),(2.8,76.72)
    ],(ox,oy,0),Z,36)
    gus=prism(rr(1.8,3.2,.7,(ox-.4,oy+2.2)),(0,0,72.2),X,Y,2.2,.35)
    put('oil_filler_neck',[neck,gus],AH,ang=36)

def intake_snout_and_elbow():
    # Cast aluminium intake snout emerging smoothly from the front wall of the plenum (photos 135654, 135657, 135700)
    sx=SNOUT_X
    # Lofted transition from flattened oval inside plenum front (top 73.2 = flush with deck) to round hose snout
    sn_loft=loft([
        (-18.6,sx-.2,71.7,3.3,1.5,1.4),
        (-20.2,sx+.1,71.5,3.0,1.9,1.8),
        (-22.4,sx+.7,71.1,2.75,2.35,2.3),
        (-24.8,sx+1.6,70.5,2.75,2.65,2.6),
    ],36)
    sn_parts=[
        sn_loft,
        ring(3.05,2.6,-.4,.4,(sx+1.6,-24.6,70.5),unit((.38,-.91,-.22)),28,.12),
    ]
    put('intake_manifold_snout',sn_parts,AH,ang=40)

    # Thick curved black rubber charge-air elbow hose sweeping forward-left toward EGR/mixer pipe
    # Strictly below engine_cover top (73.8..74.5 at y -25..-29)
    P_el=spline([(sx+1.6,-24.6,70.5),(sx+4.0,-27.8,69.8),(sx+8.6,-29.2,69.2),(sx+13.8,-28.6,68.8)],8)
    put('intake_charge_elbow',[sweep(P_el,2.8,24)],HG,ang=40)
    put('intake_elbow_clamps',[
        ring(3.06,2.8,-.48,.48,(sx+1.9,-25.1,70.4),unit((.42,-.89,-.18)),28,.08),
        ring(3.06,2.8,-.48,.48,(sx+13.2,-28.7,68.8),unit((.98,.15,-.08)),28,.08),
    ],'steel')

    # Cast aluminium EGR/mixer pipe kept forward of air_intake_hose (y -28.6..-25.2, clear of y -21..-12!)
    P_eg=spline([(sx+13.6,-28.6,68.8),(sx+18.0,-27.8,68.5),(sx+21.4,-26.4,67.6),(sx+22.8,-25.2,65.5)],6)
    eg_parts=[
        sweep(P_eg,2.75,22),
        prism(rr(2.0,1.5,.45,(sx+17.6,-27.4)),(0,0,65.6),X,Y,4.2,.22),
    ]
    put('egr_mixer_pipe',eg_parts,AL,ang=38)

def injectors():
    # 5 Bosch common-rail solenoid injectors along rear trough, tilted 22 deg rearward (+y)
    d=unit((0.,np.sin(INJ_TILT),np.cos(INJ_TILT)))
    u_fwd=unit((0.,-np.cos(INJ_TILT),np.sin(INJ_TILT)))
    leak_pts=[]
    for i,x in enumerate(CYL_X):
        base=np.array((x,INJ_Y,HEAD_Z[1]+1.1))
        lower=rev([(.95,-1.0),(.95,.8),(1.25,.95),(1.25,2.4),(1.05,2.6),(1.05,3.2)],base,d,24)+(0,)
        collar=rev([(1.32,2.4),(1.32,3.5),(1.18,3.65)],base,d,16)+(1,)
        sol=rev([(1.15,3.5),(1.22,3.7),(1.22,5.2),(1.05,5.45),(.55,5.5)],base,d,24)+(2,)
        # Long rearward-pointing 2-pin Bosch electrical connector plug + green lock clip (photo 135721)
        plug_dir=unit((-.25,np.cos(INJ_TILT),-np.sin(INJ_TILT)))
        plug_u=unit(np.cross(d,plug_dir))
        plug_c=base+d*4.5+plug_dir*.85
        plug=prism(rr(.70,.82,.20),plug_c,plug_u,d,2.55,.10)+(3,)
        clip=prism(rr(.48,.22,.06),plug_c+d*.86+plug_dir*1.4,plug_u,plug_dir,.32,.04)+(4,)
        # Front-facing HP fuel inlet boss & hex union nut
        hp_c=base+d*3.15+u_fwd*.95
        hp_nip=rev([(.52,0),(.52,1.05),(.68,1.1),(.68,1.7),(.42,1.75)],hp_c,u_fwd,6)+(1,)
        # Top leak-off T-fitting
        top_p=base+d*5.55
        t_fit=cyl(.32,-.95,.95,top_p,X,12,.04)+(1,)
        put(f'injector_cyl_{i+1}',[lower,collar,sol,plug,clip,hp_nip,t_fit],[IR,SP,IC,CB,CG])
        leak_pts.append(top_p+d*.15)

        # Forged steel hold-down fork clamp + Torx bolt beside each injector (photo 135721)
        fc=base+d*1.35+X*1.35
        fork=prism(rr(1.55,.85,.35),fc,X,Y,.65,.12)
        put(f'injector_clamp_cyl_{i+1}',[fork],AD)
        put(f'injector_clamp_bolt_cyl_{i+1}',allen(base+d*1.85+X*2.45,d,.46,1.6,.55,.26,.35),BO)

    # Continuous braided black leak-off (return) hose across all 5 injector tops
    lp=[np.array((-34.5,INJ_Y+2.2,73.5)),np.array((-33.2,INJ_Y+2.0,75.7))]+leak_pts+[np.array((5.2,INJ_Y+2.4,75.7)),np.array((6.8,INJ_Y+1.5,73.2))]
    put('injector_leak_off_hose',[sweep(spline(lp,6),.25,10)],RB)

def fuel_rail_and_pipes():
    # Forged steel common rail tucked along front face of cylinder head (x -33.2..5.2, y -22.6, z 71.7)
    rx0,rx1=-33.2,5.2;ry,rz=RAIL_Y,RAIL_Z
    rail_parts=[
        cyl(1.28,rx0,rx1,(0,ry,rz),X,28,.22)+(0,),
        prism(rr(1.3,1.5,.4,(-27.0,ry+1.1)),(0,0,rz-1.4),X,Y,2.5,.2)+(0,),
        prism(rr(1.3,1.5,.4,(-1.5,ry+1.1)),(0,0,rz-1.4),X,Y,2.5,.2)+(0,),
    ]
    for x in CYL_X:
        rail_parts.append(rev([(.82,.85),(.82,1.55),(.66,1.6),(.66,2.05)],(x,ry,rz),Z,6)+(0,))
    put('fuel_rail',rail_parts,[SP])

    put('fuel_rail_pressure_sensor',[
        rev([(1.0,0),(1.0,1.4),(1.15,1.5),(1.15,2.2),(.85,2.3)],(rx0,ry,rz),-X,6)+(0,),
        rev([(.85,2.2),(.85,4.1),(.75,4.3)],(rx0,ry,rz),-X,16)+(1,),
    ],[BR,CB])
    put('fuel_rail_regulator',[
        rev([(1.15,0),(1.15,1.3),(.95,1.4)],(rx1,ry,rz),X,16)+(0,),
        rev([(1.35,1.3),(1.35,3.8),(1.2,4.0)],(rx1,ry,rz),X,20)+(1,),
    ],[SP,CB])

    # 5 bent bright-steel 6 mm high-pressure fuel pipes with authentic S-curves (photos 135654, 135657, 135721)
    d=unit((0.,np.sin(INJ_TILT),np.cos(INJ_TILT)))
    u_fwd=unit((0.,-np.cos(INJ_TILT),np.sin(INJ_TILT)))
    # Custom waypoints over the plenum so pipes hug the casting and wrap around oil neck & snout
    routes=[
        # Cyl 1: sweeps neatly inboard of oil filler neck then back behind it to injector 1 (photo 135721)
        [(-31.5,ry+.5,rz+2.3),(-29.2,-18.0,74.0),(-28.4,-11.2,74.8),(-29.6,-6.2,75.1)],
        # Cyl 2: dogleg S-curve across right-middle plenum
        [(-22.9,ry+.5,rz+2.3),(-21.2,-17.8,74.1),(-20.4,-12.0,74.9),(-22.4,-6.4,75.2)],
        # Cyl 3: curves smoothly right of intake snout
        [(-14.3,ry+.5,rz+2.3),(-13.2,-17.8,74.1),(-15.2,-12.2,74.9),(-14.5,-6.4,75.2)],
        # Cyl 4: arches neatly around left side of intake snout (zero collision with snout!)
        [(-5.7,ry+.4,rz+2.5),(-2.2,-19.8,74.2),(-3.2,-13.0,74.8),(-5.5,-6.4,75.2)],
        # Cyl 5: sweeps across left end of plenum
        [(2.9,ry+.5,rz+2.3),(4.4,-17.8,74.0),(4.2,-11.2,74.9),(3.1,-6.4,75.2)],
    ]
    for i,(x,mid) in enumerate(zip(CYL_X,routes)):
        p_rail=np.array((x,ry,rz+1.75))
        p_inj=np.array((x,INJ_Y,HEAD_Z[1]+1.1))+d*3.15+u_fwd*2.35
        pts=[p_rail]+[np.array(p) for p in mid]+[p_inj]
        put(f'fuel_pipe_cyl_{i+1}',[sweep(spline(pts,7),.30,10)],SP)

def glow_plugs_and_wiring():
    # 5 glow plugs tucked along front face of cylinder head under fuel rail, angled forward-up
    gd=unit((0.,-.55,.835))
    boot_tops=[]
    for i,x in enumerate(CYL_X):
        gp=np.array((x,GLOW_Y,70.2))
        parts=[
            rev([(.42,-1.2),(.42,.4),(.62,.45),(.62,1.15),(.35,1.2)],gp,gd,6)+(0,),
            rev([(.56,1.1),(.56,2.65),(.42,2.8)],gp,gd,14)+(1,),
        ]
        put(f'glow_plug_cyl_{i+1}',parts,[SP,RB])
        boot_tops.append(gp+gd*2.75)
    # Transverse thin black glow-plug wiring rail + short curved leads into each boot
    wire_parts=[sweep(spline([(-33.0,-25.8,71.8),(-15.0,-25.9,71.8),(6.5,-25.6,71.8)],6),.36,10)]
    for bt in boot_tops:
        wire_parts.append(sweep(spline([bt,(bt[0],-25.5,72.1),(bt[0]+.5,-25.8,71.8)],4),.22,8))
    put('glow_plug_harness',wire_parts,CB)

def harness_and_top_details():
    # 1. Curved black injector wiring harness sweeping diagonally across plenum (photos 135654, 135657, 135721)
    d=unit((0.,np.sin(INJ_TILT),np.cos(INJ_TILT)))
    u_fwd=unit((0.,-np.cos(INJ_TILT),np.sin(INJ_TILT)))
    # Enters from front-left loom near (6,-16) -> arcs over plenum -> runs along rear-middle to cyl 1
    main_p=spline([
        (7.5,-16.8,72.8),(5.5,-12.5,74.8),(0.5,-8.6,75.2),(-10.5,-7.6,75.3),(-21.5,-7.2,75.3),(-31.6,-6.2,75.1)
    ],7)
    h_parts=[sweep(main_p,.80,12)]
    # Molded harness trough clip over the central bundle (seen clearly in 135654 & 135657)
    h_parts.append(prism(rr(7.5,1.15,.38,(-13.0,-7.5)),(0,0,74.5),X,Y,1.25,.22))
    # Corrugated branches sweeping neatly around the right side of each injector into the rear tail of its Bosch plug
    branch_starts=((-31.5,-6.2,75.1),(-22.5,-7.2,75.3),(-14.2,-7.5,75.3),(-5.5,-8.1,75.3),(2.8,-9.8,75.1))
    for x,bs in zip(CYL_X,branch_starts):
        plug_dir=unit((-.25,np.cos(INJ_TILT),-np.sin(INJ_TILT)))
        plug_tail=np.array((x,INJ_Y,HEAD_Z[1]+1.1))+d*4.5+plug_dir*3.3
        br=spline([bs,(x-1.8,-4.6,75.5),(x-2.0,-1.0,75.8),(plug_tail[0]-.4,plug_tail[1]+.6,plug_tail[2]),plug_tail],6)
        h_parts.append(sweep(br,.34,10))
    put('injector_harness',h_parts,CB)

    # 2. Shiny curved black PCV / crankcase breather pipe (photos 135654, 135721)
    # Connects cleanly to the cast front fitting at (-24.2,-20.2,72.6), runs fore-to-aft between cyl 1 & 2,
    # and arches neatly behind injector 2 down toward the rear of the engine
    bp=spline([
        (-24.2,-20.2,72.6),(-24.2,-18.0,74.3),(-25.2,-13.0,75.2),(-26.4,-6.8,75.5),
        (-26.8,-1.8,76.0),(-27.2,1.2,74.2),(-27.8,2.6,70.5)
    ],8)
    put('crankcase_breather_hose',[sweep(bp,.82,16)],HG)

    # 3. 3 rubber-tipped engine cover mounting ball studs (photos 135721, 135727, 135657)
    studs=((-35.2,-1.2,72.6),(-27.5,-20.5,72.5),(4.8,-19.2,72.6))
    for i,s in enumerate(studs):
        st=[
            rev([(.65,0),(.65,.45),(.32,.5),(.32,1.55)],s,Z,14)+(0,),
            rev([(.32,1.5),(.68,1.75),(.72,2.05),(.58,2.32),(.2,2.42)],s,Z,16)+(1,),
        ]
        put(f'cover_mount_stud_{i+1}',st,[SP,RB])

    # 4. Oil filter housing cap (black cylindrical screw-on cap with hex boss, photos 135654, 135657, 135727)
    fc=(-15.5,-29.2,62.5)
    put('oil_filter_housing_cap',[
        rev([(3.8,0),(3.8,4.6),(3.5,5.1),(2.0,5.2)],fc,Z,32),
        prism(hx.hexa(3.6),(fc[0],fc[1],fc[2]+5.1),X,Y,1.25,.15),
    ],CB)

    # 5. Oil dipstick tube & bright red pull ring peeking cleanly in front of intake elbow (135631, 135654, 135657)
    dp=(-6.2,-31.8,68.2)
    put('oil_dipstick',[
        sweep(spline([(-6.4,-25.5,55.0),(-6.3,-29.2,62.0),(dp[0],dp[1],dp[2]-.4)],5),.55,12)+(0,),
        cyl(.78,-.6,.7,dp,Z,16,.12)+(1,),
        ring(1.55,.95,-.35,.35,(dp[0],dp[1],dp[2]+1.9),Y,24,.12)+(1,),
    ],[AD,DR])

def upper_torque_mount():
    """Upper engine torque mount: ribbed cast alu bracket from rear-left head to bushing eye + steel U-saddle under strut_brace."""
    by,bz=7.5,75.8
    # Cast aluminium bracket foot bolted to rear-left cylinder_head / cam_cover (below engine_cover skirt)
    foot=prism(rr(3.3,1.5,.45,(7.9,1.3)),(0,0,69.2),X,Y,4.2,.20)
    pad1=cyl(1.0,0,.5,(5.5,1.5,73.1),Z,18,.08)
    pad2=cyl(1.0,0,.5,(8.4,2.0,73.1),Z,18,.08)
    # Sloped lower arm web + 4 vertical stiffening ribs rising behind engine_cover to the bushing eye
    arm=prism(Polygon([(0.4,69.5),(3.2,69.5),(8.6,73.0),(8.2,74.6),(3.0,73.4),(0.4,73.2)]),(7.65,0,0),Y,Z,3.70,.18)
    rib_p=Polygon([(2.0,71.0),(6.9,73.2),(6.9,78.3),(5.0,76.5),(2.0,73.2)])
    ribs=[prism(rib_p,(rx,0,0),Y,Z,.55,.08) for rx in(7.65,8.68,9.72,10.75)]
    # Rounded-square cast bushing eye (axis X) clearing strut_brace (z >= 78.8) & engine_cover (y <= 2.4)
    eye_p=rr(2.9,2.9,1.4,(by,bz)).difference(Point(by,bz).buffer(2.22,quad_segs=18))
    eye=prism(eye_p,(7.65,0,0),Y,Z,3.70,.16)
    # Dark steel U-saddle hugging strut_brace (at x=9.5, bar centre ~ y 10.82, z 80.80) with side cheeks to bushing
    collar_p=rr(2.38,2.38,.48,(10.82,80.80)).difference(rr(1.92,1.92,.40,(10.82,80.80)))
    collar=prism(collar_p,(6.6,0,0),Y,Z,5.8,.10)
    bridge=prism(rr(3.2,.5,.18,(9.6,78.7)),(6.6,0,0),Y,Z,5.8,.10)
    cheek_p=unary_union([Point(by,bz).buffer(2.05,quad_segs=16),Polygon([(5.8,76.2),(9.2,75.8),(11.6,78.7),(6.6,78.7)])]).buffer(.25).buffer(-.25)
    cheeks=[prism(cheek_p,(cx,0,0),Y,Z,.85,.10) for cx in(6.6,11.55)]
    # 2 mounting bolts into the cylinder head / bracket foot
    foot_bolts=[p+(2,) for b in(hexbolt((5.5,1.5,73.58),Z,1.2,2.6,.95,.42),hexbolt((8.4,2.0,73.58),Z,1.2,2.6,.95,.42)) for p in b]
    alu_parts=[p+(0,) for p in[foot,pad1,pad2,arm,*ribs,eye]]
    sad_parts=[p+(1,) for p in[collar,bridge,*cheeks]]
    put('engine_torque_mount_upper',alu_parts+sad_parts+foot_bolts,[AL,CB,BO],ang=36)

    # Molded rubber upper torque bushing (visible rubber collars outside eye) + central steel crush sleeve
    put('engine_torque_bushing_upper',[
        ring(2.26,1.55,7.46,11.54,(0,by,bz),X,36,.12)+(0,),
        ring(2.42,1.72,7.46,7.66,(0,by,bz),X,36,.06)+(0,),
        ring(2.42,1.72,11.34,11.54,(0,by,bz),X,36,.06)+(0,),
        ring(1.58,.96,7.82,11.18,(0,by,bz),X,32,.08)+(0,),
        ring(.98,.62,7.38,11.62,(0,by,bz),X,28,.06)+(1,),
    ],[RB,'steel'],ang=36)

    # Horizontal M12 cross-bolt + nut clamping bushing crush sleeve in U-saddle
    bolt=hexbolt((12.40,by,bz),X,1.8,6.65,1.35,.60)
    nut=[rev([(.60,0),(1.30,0),(1.30,-.15),(.60,-.15)],(6.60,by,bz),X,16),prism(hx.hexa(1.8),(6.45,by,bz),Z,Y,.95,.08)]
    put('engine_torque_mount_bolt',bolt+nut,BO,ang=32)

def high_pressure_fuel_pump():
    """Bosch CP3S3 high-pressure diesel fuel pump on left (+X) end of cylinder_head + 6 mm HP steel feed pipe to fuel_rail."""
    py,pz=-6.0,68.0
    # 1. Cam-drive spigot + drive tang entering cylinder_head at x 5.8..6.8
    spigot=[
        rev([(1.9,5.9),(2.35,6.0),(2.35,6.9)],(0,py,pz),X,24)+(1,),
        prism(rr(.55,1.25,.15,(py,pz)),(5.6,0,0),Y,Z,.45,.05)+(1,),
    ]
    # 2. Triangular cast aluminium mounting flange (x 6.7..8.5) bolted flush to cylinder_head
    ears=((-9.8,70.4),(-1.6,70.6),(-6.0,63.5))
    flange_2d=unary_union([
        Point(py,pz).buffer(3.2,quad_segs=18),
        *[Point(ey,ez).buffer(1.15,quad_segs=10) for ey,ez in ears],
        Point(-9.6,69.6).buffer(.75,quad_segs=8),
        Polygon([(-9.8,70.4),(-2.0,71.4),(-1.6,70.6),(-6.0,63.5)]),
    ]).buffer(.45).buffer(-.45)
    flange=prism(flange_2d,(6.7,0,0),Y,Z,1.75,.14)+(0,)
    fl_hub=cyl(2.6,8.3,8.9,(0,py,pz),X,24,.10)+(0,)
    fl_bolts=[p+(4,) for ey,ez in ears for p in hexbolt((8.45,ey,ez),X,.95,1.4,.75,.32)]
    # 3. Dark cast-iron Bosch CP3S3 3-lobe main body (x 8.45..16.2)
    barrel=rev([(2.95,8.45),(2.95,15.4),(2.55,15.9),(2.55,16.3),(1.8,16.35)],(0,py,pz),X,28)+(2,)
    lobes=[]
    for deg in(-28.,92.,-148.):
        a=np.radians(deg)
        u_r=unit((0.,np.sin(a),np.cos(a)))      # radial outward direction
        u_t=unit((0.,np.cos(a),-np.sin(a)))     # tangential in YZ plane
        hc=np.array((12.1,py,pz))+u_r*2.2
        lobes.append(prism(rr(2.75,2.25,.42),hc,X,u_t,2.55,.16)+(2,))
        # Central Torx plug disc + 4 corner cap bolts on each pumping head
        lobes.append(cyl(.95,2.45,2.68,hc,u_r,18,.08)+(1,))
        for sx in(-1.75,1.75):
            for st in(-1.35,1.35):
                lobes+=[p+(4,) for p in hexbolt(hc+u_r*2.55+X*sx+u_t*st,u_r,.42,.5,.38,.18)]
    # 4. MPROP fuel metering solenoid + 2-pin connector on top-front outboard (+X) side
    mc=(0,-4.6,70.7)
    mprop=[
        cyl(1.35,10.2,13.6,mc,X,22,.12)+(0,),
        rev([(1.52,13.5),(1.52,16.4),(1.25,16.7)],mc,X,24)+(3,),
        prism(rr(.75,.85,.18),(15.85,mc[1],mc[2]+1.0),X,Y,1.85,.10)+(3,),
    ]
    # 5. Green 2-pin fuel temperature sensor on top-rear of aluminium flange (below engine_cover skirt)
    sd=unit((0.,.22,.975))
    sc=np.array((7.7,-2.2,71.2))
    temp_sens=[
        rev([(.68,0),(.68,.55),(.48,.6)],sc,sd,6)+(4,),
        prism(rr(.62,.75,.16),sc+sd*.55,X,unit((0.,1.,-.22)),1.55,.08)+(5,),
    ]
    # 6. Two low-pressure fuel hose barbs (steel) + top-front HP outlet union (inside cover bay)
    b1_dir=unit((-.25,-.95,-.18))
    b2_dir=unit((1.,.05,.05))
    hp_dir=unit((0.,-.34,.94))
    hp_base=np.array((12.4,-8.2,71.8))
    fittings=[
        rev([(.46,0),(.46,.45),(.34,.5),(.34,1.65),(.44,1.8),(.28,2.1)],(7.7,-9.8,69.6),b1_dir,14)+(1,),
        rev([(.48,0),(.48,.5),(.36,.55),(.36,1.9),(.46,2.05),(.30,2.35)],(8.5,-3.1,71.0),b2_dir,14)+(1,),
        rev([(.76,0),(.76,.55),(.58,.6)],hp_base,hp_dir,6)+(4,),
        rev([(.48,.55),(.48,1.15),(.34,1.2)],hp_base,hp_dir,16)+(1,),
    ]
    put('high_pressure_fuel_pump',[flange,fl_hub,*spigot,*fl_bolts,barrel,*lobes,*mprop,*temp_sens,*fittings],
        [AL,SP,CI,CB,BO,CG],ang=34)

    # 7. Bent 6 mm steel HP feed pipe from CP3 HP outlet union to left end of fuel_rail (x=3.8, y=-22.1, z=72.75)
    p_start=hp_base+hp_dir*1.12
    p_end=np.array((3.8,RAIL_Y+.5,RAIL_Z+1.05))
    pts=[
        p_start,
        (11.4,-9.8,73.9),
        (9.8,-13.0,74.6),
        (8.4,-16.6,74.7),
        (6.4,-19.6,74.4),
        (4.6,-21.4,73.8),
        p_end,
    ]
    nut_pump=rev([(.58,-.15),(.58,.50),(.36,.55)],p_start,-hp_dir,6)+(1,)
    nut_rail=rev([(.48,0),(.48,.45),(.32,.50)],p_end,Z,6)+(1,)
    stub_rail=rev([(.38,-.65),(.38,.05)],p_end,Z,14)+(0,)
    put('hp_fuel_feed_pipe',[sweep(spline(pts,8),.30,12)+(0,),stub_rail,nut_pump,nut_rail],[SP,BO],ang=32)

def vacuum_pump():
    """Camshaft-driven brake vacuum pump (Ixetic Germany / Volvo OE 30731825) + brake-booster vacuum hose."""
    vy,vz=3.8,65.4
    r_drum=3.40

    # 1. Cast adapter housing bridging rear-left corner of cylinder_head/engine_block (x 5.8..7.3) to pump flange
    ad_2d=unary_union([
        Point(vy,vz).buffer(3.20,quad_segs=20),
        Polygon([(0.0,63.0),(3.8,62.2),(5.4,65.2),(2.0,68.5),(0.0,68.4)]),
    ]).buffer(.32).buffer(-.32)
    adapter=prism(ad_2d,(5.8,0,0),Y,Z,1.50,.12)+(0,)
    # Steel cam-drive coupling boss entering head/block (-X)
    drive_boss=[
        rev([(1.75,5.6),(2.20,5.8),(2.20,7.3)],(0,vy,vz),X,22)+(1,),
        prism(rr(.50,1.20,.14,(vy,vz)),(5.35,0,0),Y,Z,.45,.05)+(1,),
    ]

    # 2. Mounting flange (-X face, x 7.3..8.2) with 2 cast bolt ears + 3rd alignment boss
    ear_angles=(np.radians(28.),np.radians(-142.))
    ears_pos=[(vy+4.40*np.cos(a),vz+4.40*np.sin(a)) for a in ear_angles]
    align_pos=(vy+3.80*np.cos(np.radians(-85.)),vz+3.80*np.sin(np.radians(-85.)))
    flange_2d=unary_union([
        Point(vy,vz).buffer(3.48,quad_segs=24),
        *[Point(ey,ez).buffer(1.02,quad_segs=12) for ey,ez in ears_pos],
        Point(align_pos).buffer(.70,quad_segs=10),
    ]).buffer(.30).buffer(-.30)
    flange=prism(flange_2d,(7.3,0,0),Y,Z,.95,.10)+(0,)
    mount_bolts=[p+(3,) for ey,ez in ears_pos for p in hexbolt((8.25,ey,ez),X,.82,1.25,.65,.28)]

    # 3. Cast aluminium vane-pump drum (x 7.6..10.75) + stepped parting collar + 4 perimeter lugs
    lug_angs=np.radians((42.,136.,-138.,-48.))
    lugs_pos=[(vy+3.54*np.cos(a),vz+3.54*np.sin(a)) for a in lug_angs]
    drum=rev([(r_drum,7.6),(r_drum,10.55),(3.52,10.60),(3.52,10.82),(3.30,10.86)],(0,vy,vz),X,32)+(0,)
    cover_rim_2d=unary_union([
        Point(vy,vz).buffer(3.46,quad_segs=28),
        *[Point(ly,lz).buffer(.58,quad_segs=10) for ly,lz in lugs_pos],
    ]).buffer(.14).buffer(-.14)
    cover_plate=prism(cover_rim_2d,(10.55,0,0),Y,Z,.65,.08)+(0,)
    cover_step=cyl(3.22,11.15,11.42,(0,vy,vz),X,32,.08)+(0,)

    # 4 parallel cast stiffening ribs across the circular outer cover face (x 11.40..11.65)
    disc=Point(vy,vz).buffer(3.00,quad_segs=28)
    ribs=[]
    for rz in(-1.90,-.63,.63,1.90):
        rib_2d=box(vy-3.1,vz+rz-.16,vy+3.1,vz+rz+.16).intersection(disc)
        if not rib_2d.is_empty:
            ribs.append(prism(rib_2d,(11.38,0,0),Y,Z,.26,.05)+(0,))

    # 4 perimeter Torx/Allen cover screws
    cover_bolts=[p+(3,) for ly,lz in lugs_pos for p in allen((11.20,ly,lz),X,.50,.65,.42,.22)]

    # 4. Stepped upper-rear port/bleed boss + black domed rubber cap (matching 01.jpg / 05.jpg)
    py_b,pz_b=vy+1.35,vz+1.95
    bleed_boss=[
        rev([(.72,11.35),(.68,11.80),(.52,11.88),(.52,12.25)],(0,py_b,pz_b),X,18)+(0,),
        rev([(.50,12.15),(.54,12.25),(.54,13.05),(.42,13.32),(.18,13.42),(0.,13.44)],(0,py_b,pz_b),X,18)+(2,),
    ]

    # 5. Chunky stepped tangential brake-booster vacuum outlet spigot (rearward-outboard +Y/+X)
    spig_base=np.array((9.15,vy+2.05,vz-1.80))
    spig_dir=unit((.26,.93,.25))
    spigot=[
        rev([(1.12,-.6),(1.12,1.45),(.80,1.65),(.80,2.55),(.90,2.68),(.78,2.95),(.56,2.98)],spig_base,spig_dir,20)+(0,),
        cyl(.54,2.85,3.02,spig_base,spig_dir,16)+(4,),
    ]

    put('vacuum_pump',[
        adapter,*drive_boss,flange,*mount_bolts,drum,cover_plate,cover_step,*ribs,*cover_bolts,*bleed_boss,*spigot
    ],[AL,SP,RB,BO,CB],ang=34)

    # 6. Moulded brake-booster vacuum hose (rubber, OD 1.4 cm / r 0.70 cm) + hose clamp + inline check valve
    h_start=spig_base+spig_dir*2.05
    h_pts=[
        h_start,
        spig_base+spig_dir*3.6,
        (11.5,10.2,65.1),
        (13.2,13.2,66.6),
        (14.7,16.0,67.8),
        (15.9,18.2,68.3),
        (16.5,19.85,68.4),
    ]
    h_sp=spline(h_pts,8)
    # Clamp near pump spigot
    clamp_c=spig_base+spig_dir*2.45
    clamp=ring(.86,.72,-.32,.32,clamp_c,spig_dir,20,.04)+(1,)
    # Inline cylindrical black/white one-way check valve on the mid-run
    vi=3*8
    v_c=h_sp[vi]
    v_d=unit(h_sp[vi+1]-h_sp[vi-1])
    valve=[
        rev([(.72,-1.6),(.95,-1.45),(.95,-.1),(1.15,-.05),(1.15,.2)],v_c,v_d,22)+(2,),
        rev([(1.15,.2),(1.15,1.25),(.95,1.35),(.72,1.65)],v_c,v_d,22)+(3,),
    ]
    # Bulkhead rubber grommet & flange seated flush onto scuttle_wall (y 20.0) inboard of master cylinder
    grommet=[
        rev([(.72,-.85),(1.15,-.70),(1.15,-.15),(1.35,-.05),(1.35,.15)],(16.5,19.84,68.4),Y,22)+(0,),
    ]
    put('vacuum_pump_hose',[sweep(h_sp,.70,16)+(0,),clamp,*valve,*grommet],[RB,SP,CB,VW],ang=34)

def build():
    head_and_cam_cover();oil_filler();intake_snout_and_elbow();injectors();fuel_rail_and_pipes();glow_plugs_and_wiring();harness_and_top_details();upper_torque_mount();high_pressure_fuel_pump();vacuum_pump()
