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
from mathutils import Vector,Matrix,Euler
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
import kit,lib
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,loft,rr,hexbolt,allen,fix,many,unit,X,Y,Z

def _place_lib(name,mat,rename=None):
    """Build a library part at origin, bake transform mat (translation in BU = cm/10) into mesh data, and optionally rename."""
    objs=lib.build(name)
    C=kit.coll()
    for o in objs:
        o.data.transform(mat)
        o.data.update()
        o.matrix_world=Matrix.Identity(4)
        if C not in o.users_collection:
            C.objects.link(o)
        if rename:
            nn=rename(o.name)
            if nn!=o.name:
                old=bpy.data.objects.get(nn)
                if old:bpy.data.objects.remove(old,do_unlink=True)
                o.name=nn
    return objs

REPLACES=('engine_head','high_pressure_fuel_pump')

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
    # Cast alu rear-left cam-drive housing bridging cylinder_head rear face (y 0..1.2) to vacuum_pump coupling (y 7.2, z 63.5)
    vp_ad=unary_union([
        Point(7.2,63.5).buffer(3.2,quad_segs=18),
        Polygon([(0.0,63.0),(3.8,61.0),(6.0,66.2),(1.5,68.8),(0.0,68.6)]),
    ]).buffer(.35).buffer(-.35)
    put('vacuum_pump_adapter',[prism(vp_ad,(4.7,0,0),Y,Z,2.1,.16)],AL,ang=36)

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
    # injector boss pedestals, front clamp ear bosses & cast pocket dividers along rear trough (photo 135721)
    for x in CYL_X:
        cc_parts.append(cyl(1.85,0,.38,(x,INJ_Y,z1+1.1),Z,24,.10))
        cc_parts.append(cyl(.72,0,2.0,(x-.43,-4.58,z1+.8),Z,16,.08))
    # cast divider webs between injector pockets
    for x in(-27.2,-18.6,-10.0,-1.4):
        cc_parts.append(prism(rr(.55,2.4,.2,(x,-2.8)),(0,0,z1+1.1),X,Y,.90,.15))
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

_INJ_PORTS=[]

def injectors():
    # 5 detailed Bosch 0445110078 injectors from lib/injector.py along rear trough, tilted 22 deg rearward (+y)
    _INJ_PORTS.clear()
    R=Euler((-INJ_TILT,0.,0.),'XYZ').to_matrix().to_4x4()
    d_inj=np.array(R.to_3x3()@Vector((0.,0.,1.)))
    u_hp_loc=np.array((0.,-np.cos(np.radians(35.)),np.sin(np.radians(35.))))
    p_hp_loc=np.array((0.,0.,12.65))+4.56*u_hp_loc
    r_cap_loc=np.array((np.cos(np.radians(20.)),np.sin(np.radians(20.)),0.))
    p_cap_loc=r_cap_loc*2.75+np.array((0.,0.,16.58))
    e_ear=np.array((np.cos(np.radians(80.)),np.sin(np.radians(80.)),0.))
    leak_pts=[]
    t_fittings=[]
    for i,x in enumerate(CYL_X):
        p0=Vector((x,INJ_Y,72.3))/10-(R@Vector((0.,0.,11.5/10)))
        mat=Matrix.Translation(p0)@R
        def ren(n,idx=i+1):
            if n=='injector':return f'injector_cyl_{idx}'
            if n=='injector_clamp':return f'injector_clamp_cyl_{idx}'
            if n=='injector_connector_cap':return f'injector_connector_cap_cyl_{idx}'
            return f'{n}_cyl_{idx}'
        _place_lib('injector',mat,ren)
        hp_w=np.array((mat@Vector(p_hp_loc/10))*10)
        hp_d=np.array(mat.to_3x3()@Vector(u_hp_loc))
        top_w=np.array((mat@Vector((0.,0.,17.88/10)))*10)
        cap_w=np.array((mat@Vector(p_cap_loc/10))*10)
        cap_d=np.array(mat.to_3x3()@Vector(r_cap_loc))
        _INJ_PORTS.append({'hp':hp_w,'hp_d':hp_d,'top':top_w,'cap':cap_w,'cap_d':cap_d})
        # Two M6 clamp bolts seated cleanly into both clamp ear holes
        b_parts=[]
        for s in(-1.,1.):
            bp_w=np.array((mat@Vector((e_ear*s*2.45+np.array((0.,0.,12.20)))/10))*10)
            b_parts+=allen(bp_w,d_inj,.30,1.45,.50,.22,.28)
        put(f'injector_clamp_bolt_cyl_{i+1}',b_parts,BO)
        # Leak-off T-cap sitting on the real top leak-off port
        t_fittings.append(cyl(.34,-.75,.75,top_w,X,12,.04)+(1,))
        leak_pts.append(top_w+d_inj*.10)

    # Continuous braided black leak-off (return) hose across all 5 real top leak-off ports
    lp=[np.array((-34.5,INJ_Y+2.4,73.5)),np.array((-33.2,INJ_Y+2.2,76.4))]+leak_pts+[np.array((6.8,0.2,76.8)),np.array((8.2,0.5,73.6))]
    put('injector_leak_off_hose',[sweep(spline(lp,6),.25,10)+(0,),*t_fittings],[RB,CB])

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

    # 5 bent bright-steel 6 mm high-pressure fuel pipes connected directly to each injector's REAL HP union tip
    routes=[
        [(-31.5,ry+.5,rz+2.3),(-26.5,-18.0,73.8),(-25.8,-11.2,74.5),(-27.8,-6.2,75.2)],
        [(-22.9,ry+.5,rz+2.3),(-21.2,-17.8,74.1),(-20.4,-12.0,74.9),(-22.4,-6.8,75.8)],
        [(-14.3,ry+.5,rz+2.3),(-13.2,-17.8,74.1),(-15.2,-12.2,74.9),(-14.5,-6.8,75.8)],
        [(-5.7,ry+.4,rz+2.5),(-2.2,-22.2,74.6),(-0.8,-19.0,75.0),(-2.2,-13.0,74.9),(-5.5,-6.8,75.8)],
        [(2.9,ry+.5,rz+2.3),(4.4,-17.8,74.0),(4.2,-11.2,74.9),(3.1,-6.8,75.8)],
    ]
    for i,(x,mid) in enumerate(zip(CYL_X,routes)):
        p_rail=np.array((x,ry,rz+1.75))
        p_inj=_INJ_PORTS[i]['hp']
        hp_d=_INJ_PORTS[i]['hp_d']
        pts=[p_rail]+[np.array(p) for p in mid]+[p_inj+hp_d*.45,p_inj]
        nut=rev([(.68,-0.85),(.68,-0.15),(.52,-0.10),(.52,0.10)],p_inj,hp_d,6)+(1,)
        put(f'fuel_pipe_cyl_{i+1}',[sweep(spline(pts,7),.30,10)+(0,),nut],[SP,BO])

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
    main_p=spline([
        (7.5,-14.6,74.0),(5.5,-12.2,74.8),(0.5,-8.6,75.0),(-10.5,-7.6,75.0),(-21.5,-7.2,74.9),(-31.6,-6.2,74.9)
    ],7)
    h_parts=[sweep(main_p,.80,12)+(0,)]
    h_parts.append(prism(rr(7.5,1.15,.38,(-13.0,-7.5)),(0,0,74.2),X,Y,1.25,.22)+(0,))
    # Corrugated branches + 2-pin Bosch plug boots connecting directly to each injector's REAL connector cap
    branch_starts=((-31.5,-6.2,74.9),(-22.5,-7.2,74.9),(-14.2,-7.5,75.0),(-5.5,-8.1,75.0),(2.8,-9.8,75.0))
    for i,(x,bs) in enumerate(zip(CYL_X,branch_starts)):
        cap_w=_INJ_PORTS[i]['cap']
        cap_d=_INJ_PORTS[i]['cap_d']
        plug_tail=cap_w+cap_d*1.15
        cu=unit(np.cross(Z,cap_d))
        cv=unit(np.cross(cap_d,cu))
        h_parts.append(prism(rr(.78,.62,.16),cap_w-cap_d*.15,cu,cv,1.35,.08)+(0,))
        h_parts.append(prism(rr(.48,.18,.04),cap_w+cap_d*.45+cv*.62,cu,cap_d,.30,.03)+(1,))
        br=spline([bs,(x+.5,-5.2,75.2),(cap_w[0]+1.0,-2.0,76.4),plug_tail+cap_d*.9,plug_tail],6)
        h_parts.append(sweep(br,.30,10)+(0,))
    put('injector_harness',h_parts,[CB,CG])

    # 2. Shiny curved black PCV / crankcase breather pipe (photos 135654, 135721)
    bp=spline([
        (-24.2,-20.2,72.6),(-24.2,-18.0,74.5),(-25.0,-13.0,75.6),(-25.8,-7.2,76.8),
        (-26.0,-1.8,76.4),(-26.2,1.2,74.2),(-26.8,2.6,70.5)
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
    # Cast aluminium bracket foot bolted to rear-left cylinder_head / cam_cover (clearing fuel_pump_hp, vacuum_pump & turbo_heat_shield)
    foot=prism(rr(2.6,1.3,.45,(7.2,3.1)),(0,0,71.2),X,Y,2.2,.20)
    pad1=cyl(1.0,0,.5,(5.8,2.8,73.1),Z,18,.08)
    pad2=cyl(1.0,0,.5,(8.4,3.1,73.1),Z,18,.08)
    # Sloped lower arm web + 4 vertical stiffening ribs rising behind engine_cover to the bushing eye
    arm=prism(Polygon([(1.8,71.2),(4.2,71.2),(8.6,73.0),(8.2,74.6),(3.6,73.4),(1.8,73.2)]),(7.65,0,0),Y,Z,3.70,.18)
    rib_p=Polygon([(2.2,71.4),(6.9,73.2),(6.9,78.3),(5.0,76.5),(2.2,73.2)])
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
    foot_bolts=[p+(2,) for b in(hexbolt((5.8,2.8,73.58),Z,1.2,2.6,.95,.42),hexbolt((8.4,3.1,73.58),Z,1.2,2.6,.95,.42)) for p in b]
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
    """Detailed Bosch CP3S3 HP diesel pump (lib/fuel_pump_hp.py) mounted on left (+X) end of cylinder_head + 6 mm HP steel feed pipe."""
    mat=Matrix.Translation((6.8/10,-5.0/10,64.0/10))
    _place_lib('fuel_pump_hp',mat)

    # Real transformed world position & direction of fuel_pump_hp_outlet_union threaded tip
    d_loc=np.array((0.,np.cos(np.radians(165.)),np.sin(np.radians(165.))))
    p_loc=np.array((5.2,0.,0.))+9.55*d_loc
    p_start=np.array((mat@Vector(p_loc/10))*10)
    d_out=np.array(mat.to_3x3()@Vector(d_loc))

    # 6 mm steel HP feed pipe sweeping behind/over air_intake_hose into left end of fuel_rail
    p_end=np.array((3.8,RAIL_Y+.5,RAIL_Z+1.05))
    pts=[
        p_start,
        p_start+d_out*1.2,
        (11.4,-14.6,72.2),
        (9.2,-15.2,75.2),
        (6.6,-18.8,75.4),
        (4.6,-21.4,74.2),
        p_end,
    ]
    nut_pump=rev([(.72,-.85),(.72,-.10),(.55,-.05),(.55,.15)],p_start,d_out,6)+(1,)
    nut_rail=rev([(.48,0),(.48,.45),(.32,.50)],p_end,Z,6)+(1,)
    stub_rail=rev([(.38,-.65),(.38,.05)],p_end,Z,14)+(0,)
    put('hp_fuel_feed_pipe',[sweep(spline(pts,8),.30,12)+(0,),stub_rail,nut_pump,nut_rail],[SP,BO],ang=32)

def vacuum_pump():
    """Detailed Ixetic brake vacuum pump (lib/vacuum_pump.py, Volvo 30731825) + brake-booster vacuum hose."""
    rot=Euler((np.radians(-75.),0.,np.radians(180.)),'XYZ').to_matrix().to_4x4()
    mat=Matrix.Translation((6.8/10,7.2/10,63.5/10))@rot
    _place_lib('vacuum_pump',mat)

    # Real transformed world tip & direction of vacuum_pump_outlet
    od=np.array((.57,-.82))
    o1=np.array((4.9,-2.0))+od*3.4
    o2=o1+od*2.7
    p_loc=np.array((-3.1,-o2[0],o2[1]))
    d_loc=np.array((0.,-od[0],od[1]))
    p_tip=np.array((mat@Vector(p_loc/10))*10)
    d_tip=np.array(mat.to_3x3()@Vector(d_loc))

    # Moulded brake-booster vacuum hose (r 0.70 cm) + stainless clamp + inline check valve to scuttle_wall
    h_start=p_tip-d_tip*.75
    h_pts=[
        h_start,
        p_tip+d_tip*1.4,
        (11.6,17.8,70.2),
        (13.0,19.0,70.5),
        (13.5,19.85,70.6),
    ]
    h_sp=spline(h_pts,8)
    clamp=ring(.86,.72,-.32,.32,p_tip-d_tip*.35,d_tip,20,.04)+(1,)
    vi=2*8+4
    v_c=h_sp[vi]
    v_d=unit(h_sp[vi+1]-h_sp[vi-1])
    valve=[
        rev([(.72,-1.4),(.95,-1.25),(.95,-.1),(1.15,-.05),(1.15,.2)],v_c,v_d,22)+(2,),
        rev([(1.15,.2),(1.15,1.15),(.95,1.25),(.72,1.45)],v_c,v_d,22)+(3,),
    ]
    grommet=[rev([(.72,-.85),(1.15,-.70),(1.15,-.15),(1.35,-.05),(1.35,.15)],(13.5,19.84,70.6),Y,22)+(0,)]
    put('vacuum_pump_hose',[sweep(h_sp,.70,16)+(0,),clamp,*valve,*grommet],[RB,SP,CB,VW],ang=34)

def build():
    head_and_cam_cover();oil_filler();intake_snout_and_elbow();injectors();fuel_rail_and_pipes();glow_plugs_and_wiring();harness_and_top_details();upper_torque_mount();high_pressure_fuel_pump();vacuum_pump()
