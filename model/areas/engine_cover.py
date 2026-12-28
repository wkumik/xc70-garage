"""Detailed Volvo D5244T plastic engine cover (REPLACES 'engine_cover' from engine.py):
sculpted thin-walled shell with turned-down skirt, real circular oil-filler opening with recessed dark funnel collar,
styling creases/ribs, broad central front intake snout nose, front-right radiator-hose arch and front-left intake-elbow
cutout, underside acoustic foam pad, 3 rubber mounting grommets snapping onto engine_head's 3 cover_mount_studs, and
separate VOLVO / COMMON RAIL DIESEL lettering objects.
All objects are named 'engine_cover*' so tools/area.py hide=engine_cover hides the whole assembly cleanly.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's.

SOURCES
 Owner's photos engine/IMG_20261228_*.jpg (phone, 2026-12-28):
  135623, 135625, 135628 (overhead & front-left views of sculpted cover silhouette, creases, oil well & lettering),
  135631, 135635, 135637 (rear-right & front-right views of oil filler recess, hose arch, snout nose & thickness).
SEEN IN THE PHOTOS
 - Contoured matte-black molded plastic shell spanning x ~-41.5..+13.5, y ~-29.8..+3.2:
   * straight-ish rear edge in front of strut_brace with a slight rear-left notch,
   * front-right radiator-hose arch cutout over the thermostat/upper hose, completely covering the fuel rail & pipes,
   * broad forward-extending central nose over the intake snout (red dipstick ring peeks just ahead of it),
   * front-left cutout clearing the ribbed airbox elbow and silver EGR pipe while covering the left end of the fuel rail.
 - Sculpted top: raised central VOLVO / COMMON RAIL DIESEL plateau, swept creases flanking the plateau and oil bay,
   real circular recessed well around oil_filler_cap (-33,-12) with tubular inner collar, and domed left shoulder.
 - Lettering: ONLY 'VOLVO' and 'COMMON RAIL DIESEL' are on this 2004 Euro 3 cover (no 'D5' badge in any photo).
 - Underside: 3 rubber mounting grommets + stalks matching engine_head's cover_mount_stud_1..3, plus acoustic foam pad.
ESTIMATES
 EVERY size and contour height below is estimated from the photos against engine.py (oil_filler_cap (-33,-12,z 76.64..79.64),
 strut_brace y 9..12, fuse_box x 21..53) and engine_head.py (studs at (-35.2,-1.2), (-27.5,-20.5), (4.8,-19.2)).
 Shell wall thickness (0.7 cm), skirt depth (2.8..3.8 cm), underside foam pad outline and grommet outer profiles are estimates.
ROUND 2: extended front-right & front-left edges ~2-3 cm to fully conceal fuel_rail and fuel_pipe_cyl_5, broadened
 central snout nose to match 135625/135628, added deep tubular oil-well collar hiding the gap under oil_filler_cap,
 lowered grommet stalk tops 0.85 cm below cover surface so zero poke-through."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,rr,fix,offs,walls,tri,X,Y,Z

REPLACES=('engine_cover',)

M=kit.MAT.setdefault
M('cover_black',((.026,.026,.029),0,.58,1))
M('cover_volvo',((.13,.135,.14),.45,.28,1))
M('cover_sub',((.10,.105,.11),.25,.42,1))
M('cover_foam',((.06,.058,.055),0,.92,1))
M('rubber',((.02,.02,.021),0,.75,1))

CB,CV,CS,CF,RB='cover_black','cover_volvo','cover_sub','cover_foam','rubber'

# ---- positions (cm, estimates matched to engine.py & engine_head.py) ----
OIL_CTR=(-33.0,-12.0)          # matches oil_filler_cap in engine.py and oil_filler_neck in engine_head.py
OIL_HOLE_R=4.48                # clears oil_filler_cap (r 4.1) by 0.38 cm all around
STUDS=((-35.2,-1.2,74.6),(-27.5,-20.5,74.5),(4.8,-19.2,74.6))  # ball centres of engine_head cover_mount_stud_1..3

def _smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def _cover_surface_z(x,y):
    """Sculpted top surface height z(x,y) of the D5244T engine cover (photos 135625, 135628, 135635)."""
    x=np.asarray(x,float);y=np.asarray(y,float)
    # 1. Base forward slope: ~80.8 at rear (y=+3) down to ~74.8 at front nose (y=-29.8)
    f=np.clip((3.2-y)/33.0,0.,1.)
    z=80.6-5.8*f

    # 2. Raised central lettering plateau (x -25..+3, y -16..+2.5) with crisp swept side creases (135625, 135635)
    pl_x=_smoothstep(-27.5,-24.2,x)*(1.-_smoothstep(2.5,6.8,x))
    pl_y=_smoothstep(-17.5,-13.0,y)*(1.-_smoothstep(1.8,3.5,y))
    z+=1.20*pl_x*pl_y

    # 3. Broad sculpted central nose dome over intake snout (x -17.5..-0.5, y -30..-13)
    nose_x=_smoothstep(-19.5,-15.2,x)*(1.-_smoothstep(-2.2,1.5,x))
    nose_y=_smoothstep(-31.0,-24.5,y)*(1.-_smoothstep(-15.5,-10.5,y))
    z+=1.35*nose_x*nose_y

    # 4. Right-front recessed scoop above the radiator hose arch (x -28..-18, y -25..-14, photo 135635)
    sc_r=np.exp(-((x+23.2)/4.8)**2)*np.exp(-((y+19.5)/5.0)**2)
    z-=1.05*sc_r

    # 5. Swept styling ridge crest between oil bay and central plateau (around x -25.6, photo 135635)
    ridge_r=np.exp(-((x+25.6-.12*(y+12.))/1.5)**2)*_smoothstep(-24.0,-18.5,y)*(1.-_smoothstep(1.0,3.2,y))
    z+=.55*ridge_r

    # 6. Diagonal styling crease/rib on left shoulder sweeping from (x 2.5, y 1) to (x 10, y -17) (photo 135625)
    d_left=x-(2.5-.42*(y-1.0))
    ridge_l=np.exp(-(d_left/1.6)**2)*_smoothstep(-19.5,-14.0,y)*(1.-_smoothstep(.5,2.8,y))
    z+=.48*ridge_l

    # 7. Gentle domed left shoulder over airbox elbow / fuel rail end
    sh_l=_smoothstep(4.0,8.5,x)*(1.-_smoothstep(11.5,14.5,x))*_smoothstep(-22.5,-17.5,y)
    z+=.35*sh_l

    # 8. Gentle perimeter crown roll-off near outer edges
    z-=.70*_smoothstep(-37.5,-41.8,x)
    z-=.80*_smoothstep(9.5,13.8,x)

    # 9. Recessed circular funnel well around the oil filler opening (-33, -12) (photos 135625, 135635)
    r_oil=np.hypot(x-OIL_CTR[0],y-OIL_CTR[1])
    well=1.-_smoothstep(OIL_HOLE_R,OIL_HOLE_R+2.5,r_oil)
    z-=2.15*well
    return z

def _cover_plan():
    """Outer plan silhouette with real oil filler hole (photos 135623, 135625, 135628, 135635)."""
    outer=Polygon([
        (-41.2,2.6),      # rear-right corner (over timing belt cover top)
        (-41.5,-17.0),    # right flank beside coolant/PS tanks
        (-39.6,-25.8),    # front-right corner (covers right end of fuel rail & pressure sensor)
        (-28.8,-25.8),    # right shoulder of radiator-hose arch
        (-24.5,-23.6),    # top of front-right radiator-hose cutout arch (135628, 135635)
        (-19.8,-24.2),    # inner side of radiator-hose arch
        (-17.4,-29.2),    # right shoulder of broad central snout nose
        (-14.6,-29.8),    # front-right corner of snout nose
        (-2.2,-29.6),     # front-left corner of snout nose (red dipstick peeks just ahead)
        (0.2,-27.0),      # left shoulder of snout nose
        (1.8,-23.8),      # front-left edge covering fuel rail & cyl 5 pipe
        (8.6,-22.8),      # front-left corner comfortably enclosing ball stud 3 (4.8,-19.2)
        (13.2,-16.8),     # left flank clearing ribbed intake elbow & EGR pipe (135625)
        (13.4,-1.8),      # rear-left flank beside fuse box
        (9.2,2.2),        # rear-left tapered corner clearing upper torque mount
        (1.5,3.2),        # rear edge
        (-41.2,2.6),
    ]).buffer(-2.0).buffer(2.0)
    hole=Point(OIL_CTR).buffer(OIL_HOLE_R,quad_segs=28)
    return outer.difference(hole),outer,hole

def _shell_mesh():
    """Thin-walled sculpted plastic shell with rolled perimeter skirt & recessed oil-opening tubular collar."""
    P,outer,hole=_cover_plan()
    P_seg=shapely.segmentize(shapely.simplify(P,.03),1.7)
    uv,F_top=tri(P_seg,step=1.7)
    z_top=_cover_surface_z(uv[:,0],uv[:,1])
    dist_out=shapely.distance(shapely.points(uv[:,0],uv[:,1]),outer.exterior)
    roll=(1.-_smoothstep(0.,1.4,dist_out))*.70
    z_top=z_top-roll

    thick=.72
    V_top=np.column_stack([uv[:,0],uv[:,1],z_top])
    V_bot=np.column_stack([uv[:,0],uv[:,1],z_top-thick])
    n=len(V_top)
    V=list(map(tuple,V_top))+list(map(tuple,V_bot))
    F=[tuple(f) for f in F_top]+[tuple(n+i for i in f[::-1]) for f in F_top]

    def stitch_ring(ring_coords,is_hole):
        c=np.array(ring_coords)[:-1]
        D=((c[:,None,:]-uv[None,:,:])**2).sum(2)
        idx=D.argmin(1)
        m=len(idx)
        ar=np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1])
        ccw=ar>0
        flip=(ccw!=(not is_hole))
        if not is_hole:
            skirt_drop=np.where(c[:,1]<-23.,2.8,3.8)
            k0=len(V)
            z_edge=z_top[idx]
            V.extend([(c[i,0],c[i,1],z_edge[i]-skirt_drop[i]) for i in range(m)])
            k1=len(V)
            P_in=offs(outer,thick)
            ci=np.array([P_in.exterior.interpolate(P_in.exterior.project(Point(p))).coords[0] for p in c])
            V.extend([(ci[i,0],ci[i,1],z_edge[i]-skirt_drop[i]) for i in range(m)])
            for i in range(m):
                j=(i+1)%m
                a,b=idx[i],idx[j]
                for q in((a,b,k0+j,k0+i),(k0+i,k0+j,k1+j,k1+i),(k1+i,k1+j,n+b,n+a)):
                    F.append(q[::-1] if flip else q)
        else:
            # Deep dark tubular collar inside the oil filler opening so no bright gap shows around oil_filler_cap
            col_drop=2.2
            k0=len(V)
            z_edge=z_top[idx]
            V.extend([(c[i,0],c[i,1],z_edge[i]-col_drop) for i in range(m)])
            k1=len(V)
            # Outer face of tubular collar slightly larger radius (+0.5 cm) back up to inner skin
            rad=c-np.array(OIL_CTR);rad/=np.linalg.norm(rad,axis=1,keepdims=True)
            co=c+rad*.55
            V.extend([(co[i,0],co[i,1],z_edge[i]-col_drop) for i in range(m)])
            for i in range(m):
                j=(i+1)%m
                a,b=idx[i],idx[j]
                for q in((a,b,k0+j,k0+i),(k0+i,k0+j,k1+j,k1+i),(k1+i,k1+j,n+b,n+a)):
                    F.append(q[::-1] if flip else q)

    stitch_ring(P_seg.exterior.coords,False)
    for interior in P_seg.interiors:
        stitch_ring(interior.coords,True)
    return fix(V,F)

def _text_on_surface(txt,cx,cy,h,thick=.22,spread=1.0,bold=0.):
    """Raised lettering conforming exactly to _cover_surface_z(x,y), reading left-to-right from the front (-y)."""
    C=kit.coll()
    u=bpy.data.curves.new('ec_txt','FONT');u.body=txt;u.align_x='CENTER';u.align_y='CENTER';u.resolution_u=2
    u.space_character=spread;u.offset=bold
    o=bpy.data.objects.new('ec_txt',u);C.objects.link(o);bpy.context.view_layer.update()
    me=o.to_mesh();P=np.array([v.co for v in me.vertices]);Fs=[tuple(f.vertices) for f in me.polygons]
    o.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(u)
    if len(P)==0 or not Fs:return []
    sc=h/max(P[:,1].max()-P[:,1].min(),1e-3);xy=P[:,:2]*sc
    xy[:,0]+=cx;xy[:,1]+=cy;n=len(xy)
    z0=_cover_surface_z(xy[:,0],xy[:,1])-.06
    V=[(p[0],p[1],zb) for p,zb in zip(xy,z0)]+[(p[0],p[1],zb+thick) for p,zb in zip(xy,z0)]
    E={(f[i],f[(i+1)%len(f)]) for f in Fs for i in range(len(f))}
    F=[tuple(f[::-1]) for f in Fs]+[tuple(i+n for i in f) for f in Fs]
    F+=[(a_,b_,b_+n,a_+n) for a_,b_ in E if (b_,a_) not in E]
    return [fix(V,F)]

def build():
    # 1. Sculpted hollow plastic engine cover shell with oil opening & skirt
    put('engine_cover',[_shell_mesh()],CB,ang=42)

    # 2. Raised VOLVO and COMMON RAIL DIESEL lettering on the central plateau (photos 135625, 135628, 135635)
    put('engine_cover_volvo_lettering',_text_on_surface('VOLVO',-11.5,-5.8,3.4,.24,1.38,.028),CV,ang=30)
    put('engine_cover_diesel_lettering',_text_on_surface('COMMON RAIL DIESEL',-11.5,-9.6,1.35,.15,1.12,.005),CS,ang=30)

    # 3. 3 rubber mounting grommets + underside stalks snapping onto engine_head's 3 cover_mount_studs
    for i,(sx,sy,sz) in enumerate(STUDS):
        zt=float(_cover_surface_z(sx,sy))-.85
        grom=[
            cyl(1.35,sz+.4,max(sz+.7,zt),(sx,sy,0),Z,20,.12)+(0,),
            ring(1.65,.68,sz-.75,sz+.75,(sx,sy,0),Z,24,.18)+(1,),
        ]
        put(f'engine_cover_grommet_{i+1}',grom,[CB,RB])

    # 4. Underside acoustic foam pad tucked cleanly inside the sculpted shell (above head components)
    foam_p=Polygon([
        (-25.5,-15.5),(-2.0,-15.5),(7.5,-12.5),(7.5,-2.0),(-25.5,-2.0)
    ]).buffer(-1.5).buffer(1.5)
    def bend_foam(V):
        V=V.copy()
        zt=_cover_surface_z(V[:,0],V[:,1])-.82
        t=np.clip(V[:,2]/1.0,0.,1.)
        V[:,2]=zt-1.0+t*1.0
        return V
    put('engine_cover_foam',[prism(shapely.segmentize(foam_p,2.5),(0,0,0),X,Y,1.0,.15,2.5)],CF,ang=40,mod=bend_foam)
