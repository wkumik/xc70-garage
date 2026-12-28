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
from shapely.geometry import Polygon,Point
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,hexbolt,fix,unit,X,Y,Z

REPLACES=()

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

AL,AD,HS,FS,BR,CV,CS,CB,BO='alu_cast','alu_dirty','heat_shield','foil_shield','belt_rubber','cover_volvo','cover_sub','cover_black','bolt'

# ---- positions (cm, estimates matched to engine.py & 135727) ----
BELT_X=-35.4                   # serpentine belt mid-plane (aligns with alternator pulley x -37.5..-34)
PS_PULLEY=(-31.2,61.0,5.9)     # (y, z, radius): large spoked black PS pump pulley (photo 135727)
IDLER_PULLEY=(-37.8,56.6,2.75) # smooth bright steel idler/tensioner pulley
ALT_PULLEY=(-35.0,52.0,3.0)    # matches engine.py alternator (-26,-35,52), r 3.0
AC_PULLEY=(-42.8,47.8,4.9)     # lower-front A/C compressor clutch pulley
CRANK_PULLEY=(-22.8,46.2,6.3)  # lower crankshaft harmonic balancer pulley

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
    bx=BELT_X;w=1.05            # belt half-width (total 2.1 cm, 6-rib serpentine)
    # 1. Power steering pump body (high at front-right of engine, holds the big spoked pulley, 135727)
    py,pz,pr=PS_PULLEY
    put('power_steering_pump',[
        cyl(4.1,0,9.2,(-34.0,py,pz),X,24,.35),
        prism(rr(4.4,2.4,.5,(-29.5,py)),(0,0,pz+2.5),X,Y,2.8,.25),
        cyl(1.4,0,3.0,(-30.8,py+2.0,pz+3.8),Z,16,.15),
    ],AL,ang=36)

    # 2. Power steering spoked pulley (largest visible pulley in 135631, 135652, 135727)
    ps_parts=[
        ring(pr,pr-.85,-w-.22,w+.22,(bx,py,pz),X,40,.12)+(0,),
        ring(pr+.28,pr-.4,-w-.26,-w-.02,(bx,py,pz),X,40,.06)+(0,),
        ring(pr+.28,pr-.4,w+.02,w+.26,(bx,py,pz),X,40,.06)+(0,),
        cyl(1.75,-w-.35,w+.2,(bx,py,pz),X,24,.15)+(1,),
    ]
    for a in np.radians(np.arange(6)*60):
        u=np.array((0.,np.cos(a),np.sin(a)));v=np.array((0.,-np.sin(a),np.cos(a)))
        ps_parts.append(prism(rr((pr-1.75)/2,.46,.12,(1.35+(pr-1.75)/2,0)),(bx-.42,py,pz),u,v,.85,.08)+(0,))
    put('power_steering_pulley',ps_parts,[CB,'steel'])

    # 3. Smooth bright steel idler / tensioner pulley + tensioner arm (photo 135727)
    iy,iz,ir=IDLER_PULLEY
    put('accessory_belt_idler_pulley',[
        cyl(ir,-w-.15,w+.15,(bx,iy,iz),X,32,.12)+(0,),
        cyl(1.05,-w-.45,-w-.1,(bx,iy,iz),X,16,.1)+(1,),
        prism(rr(1.2,3.2,.4,(iy+2.2,iz-1.8)),(bx+1.4,0,0),Y,Z,1.6,.2)+(2,),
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
    def arc(yc,zc,r,a0,a1,n=10):
        A=np.radians(np.linspace(a0,a1,n))
        return [(yc+r*np.cos(a),zc+r*np.sin(a)) for a in A]
    pts=(
        arc(py,pz,pr+.22,20,130,10)
        +arc(iy,iz,ir+.22,125,180,6)
        +arc(ay,az,ar+.22,115,255,10)
        +arc(cy,cz,cr+.22,250,375,10)
    )
    P_out=Polygon(pts).buffer(.24,join_style=1)
    P_in=Polygon(pts).buffer(-.22,join_style=1)
    belt_poly=P_out.difference(P_in)
    put('accessory_belt',[prism(belt_poly,(bx-w,0,0),Y,Z,2*w,.06)],BR,ang=38)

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

def build():
    pulleys_and_belt();heat_shields()
