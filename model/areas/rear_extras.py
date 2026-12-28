"""Rear extras: diesel exhaust rear silencer, tail pipe and down-turned slash-cut tip, third brake light (CHMSL)
inside the top centre of the tailgate glass, plus post-body cleanup of tailgate lower-panel rearward shift (+1.6 cm
at bottom tapering to 0 at z 96 so roof & lamp seams stay flush) and smoothing the wavy top edge of tailgate_glass.
Must run AFTER 'body' (like bonnet.py) because it refines tailgate / tailgate_glass / tailgate_glass_border.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's.

SOURCES
 Owner's photos (exterior/):
  DSC03572, DSC03574, DSC03584, DSC03591 (left-rear lower bumper & down-turned diesel exhaust tip + silencer),
  DSC03439, DSC03443, DSC03453 (square-on & 3/4 rear: third brake light frosted strip in top arch of glass,
  tailgate flushness above bumper, smooth window top arch).
SEEN IN THE PHOTOS
 - Diesel D5 exhaust exits on the car's left (+x) tucked under the rolled bumper lower edge (x ~46.5, y ~365, z ~28.5):
   round/oval dark soot-lined steel tailpipe turning downward ~38 deg with a slash-cut end, fed from an aluminized
   horizontal rear silencer box behind the rear axle.
 - Third brake light (CHMSL): sleek ~34 x 2.4 cm frosted pale-clear horizontal LED strip inside the top-centre step-up
   arch of tailgate_glass (x -17..+17, z 140.5..142.7), backed by a matte-black interior housing behind the glass.
 - Smooth symmetric top arch on the rear window (no dip at x 0 or double bumps at x +-15).
 - Lower tailgate face (z 62..95) sits ~1.6 cm further rearward toward the bumper shelf.
ESTIMATES
 Exhaust silencer box dimensions (20 x 10 x 34 cm), inlet pipe route, hanger & heat shield, tailpipe diameter (6.4 cm OD)
 and exact turn-down angle (36 deg), third brake light interior housing depth (5.5 cm) and reflector cell ribs are estimates.
ROUND 3: tucked exhaust tailpipe & tip +1.2 cm higher (L 3.8 cm) with full-depth dark soot inner bore so tip matches
 DSC03572 & DSC03443 silhouette cleanly."""
import numpy as np,bpy,shapely
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
import kit
from areas import haldex as hx
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,fix,unit,X,Y,Z

REPLACES=(
    'exhaust_muffler_rear','exhaust_tail_pipe','exhaust_tip','exhaust_hanger_rear','exhaust_heat_shield',
    'third_brake_light_housing','third_brake_light_reflector','third_brake_light_lens',
)

M=kit.MAT.setdefault
M('exhaust_steel',((.16,.15,.14),.55,.62,1))
M('exhaust_alu',((.30,.29,.28),.65,.52,1))
M('exhaust_soot',((.010,.010,.010),0,.94,1))
M('chmsl_lens',((.84,.87,.90),.05,.14,.88))
M('chmsl_refl',((.42,.18,.18),.55,.24,1))
M('chmsl_housing',((.025,.025,.027),0,.68,1))
M('rubber',((.02,.02,.021),0,.75,1))

ES,EA,SO,CL,CR,CH,RB='exhaust_steel','exhaust_alu','exhaust_soot','chmsl_lens','chmsl_refl','chmsl_housing','rubber'

def _sm(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def _arch_z(x):
    """Clean symmetric top window arch matching DSC03443 (smooth central step-up for third brake light)."""
    ax=np.abs(np.asarray(x,float))
    base=141.75-0.0014*np.maximum(0.,ax-27.)**2
    step=1.75*_sm(28.5,17.5,ax)+0.14*(1.-np.clip(ax/18.,0.,1.)**2)
    return base+step

def fix_tailgate_and_glass():
    """Post-body cleanup (idempotent):
    1. Shift lower tailgate & rear plate rearward by +1.6*sm(96, 62, z) cm (keeps roof & lamp seams flush).
    2. Smooth the wavy top edge of tailgate_glass, tailgate header opening, and rebuild tailgate_glass_border
       with a clean window cutout for the third brake light."""
    tg=bpy.data.objects.get('tailgate')
    gl=bpy.data.objects.get('tailgate_glass')
    pl=bpy.data.objects.get('plate_rear')
    if tg is None or gl is None:
        return

    # 1. Shift lower tailgate & plate_rear rearward (+Y) smoothly (idempotent via custom prop)
    if not tg.get('_rear_extras_shifted'):
        for o in (tg,pl):
            if o is None:continue
            me=o.data
            for v in me.vertices:
                y=v.co.y*10.;z=v.co.z*10.
                if y>350. and z<97.:
                    dy=1.6*_sm(96.,62.,z)
                    v.co.y=(y+dy)/10.
            me.update()
        tg['_rear_extras_shifted']=1

    # 2. Smooth wavy top edge of tailgate_glass & painted tailgate header lip (idempotent via custom prop)
    if not gl.get('_rear_extras_smoothed'):
        me=gl.data
        for v in me.vertices:
            x,y,z=v.co.x*10.,v.co.y*10.,v.co.z*10.
            if abs(x)<52. and z>139.2:
                zt=float(_arch_z(x))
                # Pull top-edge vertices (within 2.6 cm of the arch) smoothly onto the clean arch curve
                if z>zt-2.6 and z<zt+1.5:
                    w=_sm(zt-2.6,zt-0.5,z)
                    v.co.z=(z*(1.-w)+zt*w)/10.
        me.update()
        gl['_rear_extras_smoothed']=1

        # Smooth painted tailgate lower lip right along the top of the rear window (leaves roof top z>144.6 untouched)
        tme=tg.data
        for v in tme.vertices:
            x,y,z=v.co.x*10.,v.co.y*10.,v.co.z*10.
            if abs(x)<52. and y>351.0 and 140.0<z<144.55:
                zt=float(_arch_z(x))+.18
                if abs(z-zt)<1.8:
                    w=1.-_sm(.15,1.8,abs(z-zt))
                    v.co.z=(z*(1.-w*.92)+zt*(w*.92))/10.
        tme.update()

    # 3. Rebuild tailgate_glass_border cleanly from the smoothed glass, with a crisp cutout for the third brake light
    V=np.array([v.co for v in gl.data.vertices])*10.
    A=unary_union([Polygon(V[list(q.vertices)][:,[0,2]]).buffer(.01) for q in gl.data.polygons])
    A=max(getattr(A,'geoms',[A]),key=lambda q:q.area)
    A=Polygon(A.exterior).simplify(.05).buffer(-.25)
    a=LinearNDInterpolator(V[:,[0,2]],V[:,1]);b=NearestNDInterpolator(V[:,[0,2]],V[:,1])
    def mp(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float);y=a(x,z);y=np.where(np.isnan(y),b(x,z),y)
        return np.stack([x,y-.22,z],-1)
    chmsl_cut=rr(16.6,1.02,.52,(0.,141.8))
    inner_win=A.buffer(-8.5).buffer(4.)
    kit.panel('tailgate_glass_border',mp,A,'black',holes=[inner_win,chmsl_cut],mirror=False,out=(0,200,100),r=0,rim=0,bev=.01,step=3)

def third_brake_light():
    """High-mounted centre stop lamp (CHMSL) at top centre of tailgate glass (DSC03443)."""
    gl=bpy.data.objects.get('tailgate_glass')
    if gl is not None:
        V=np.array([v.co for v in gl.data.vertices])*10.
        a=LinearNDInterpolator(V[:,[0,2]],V[:,1]);b=NearestNDInterpolator(V[:,[0,2]],V[:,1])
        def gy(x,z):
            x,z=np.asarray(x,float),np.asarray(z,float);y=a(x,z);return np.where(np.isnan(y),b(x,z),y)
    else:
        def gy(x,z):
            return 354.5-0.0012*np.asarray(x,float)**2-0.17*(np.asarray(z,float)-141.8)

    # Frosted pale clear-white LED strip (33.0 x 2.0 cm, rounded ends r 0.5) inside top arch (DSC03443)
    lp=rr(16.5,1.0,.5,(0.,141.8))
    def bend_y(off):
        def mod(V):
            V=V.copy();y0=gy(V[:,0],V[:,2]);V[:,1]=y0+off+V[:,1];return V
        return mod
    put('third_brake_light_lens',[prism(shapely.segmentize(lp,1.5),(0,0,0),X,Z,.22,.05,1.5)],CL,ang=35,mod=bend_y(.16))
    # Internal LED reflector strip immediately behind the lens with 10 cell dividers
    rp=rr(15.9,.76,.35,(0.,141.8))
    r_parts=[prism(shapely.segmentize(rp,1.5),(0,0,0),X,Z,.35,.05,1.5)]
    for x in np.linspace(-13.0,13.0,10):
        r_parts.append(prism(rr(.12,.72,.05,(x,141.8)),(0,.02,0),X,Z,.32,.02))
    put('third_brake_light_reflector',r_parts,CR,ang=30,mod=bend_y(-.18))
    # Molded matte-black interior CHMSL housing behind the glass inside the cabin (depth ~5.4 cm)
    hp=rr(18.8,1.95,.8,(0.,141.6))
    put('third_brake_light_housing',[prism(shapely.segmentize(hp,2.0),(0,0,0),X,Z,5.4,.45,2.0)],CH,ang=38,mod=bend_y(-.45))

def exhaust():
    """Diesel D5 rear silencer, tailpipe and down-turned slash-cut tip tucked under left rear bumper (DSC03572, DSC03584)."""
    ex=58.0  # car's left (+x), right below outer-left bumper curve (between wheel and cover, matching DSC03572/3584)

    # 1. Horizontal oval rear silencer tucked high behind left rear wheel/bumper (x 45..65, y 314..348, z 31.0..41.2)
    muf_p=rr(9.8,5.0,3.2,(55.0,36.1))
    m_parts=[
        prism(muf_p,(0,348.0,0),X,Z,34.0,.8,3.0),
        prism(rr(10.1,5.3,3.4,(55.0,36.1)),(0,348.3,0),X,Z,.65,.15),
        prism(rr(10.1,5.3,3.4,(55.0,36.1)),(0,314.5,0),X,Z,.65,.15),
        # inlet pipe curving inboard forward around rear subframe
        sweep(spline([(51.0,314.5,35.8),(45.0,305.0,35.5),(35.0,298.0,34.8),(24.0,294.0,33.0)],6),2.8,18),
    ]
    put('exhaust_muffler_rear',m_parts,EA,ang=38)

    # 2. Aluminized heat shield tucked cleanly above the rear silencer
    sh_p=rr(12.0,19.0,2.2,(54.5,331.0))
    put('exhaust_heat_shield',[prism(sh_p,(0,0,42.5),X,Y,.25,.05)],EA,ang=35)

    # 3. Rear rubber exhaust hanger & steel rod
    put('exhaust_hanger_rear',[
        sweep(spline([(64.2,340.0,36.5),(66.2,340.0,39.5),(66.2,340.0,43.0)],5),.45,10)+(0,),
        prism(rr(1.5,1.1,.4,(66.2,340.0)),(0,0,42.2),X,Y,3.0,.2)+(1,),
    ],[ES,RB])

    # 4. Tailpipe exiting rear of silencer and curving smoothly downward (~35 deg) tightly under the bumper lower roll
    tp_pts=spline([(ex,347.5,36.2),(ex,353.5,36.2),(ex,357.8,35.6),(ex,360.8,34.2)],7)
    put('exhaust_tail_pipe',[sweep(tp_pts,3.05,24)],ES,ang=40)

    # 5. Hollow down-turned diesel exhaust tip (OD 6.4 cm, ID 5.9 cm, dark soot inner wall, tucked closely under bumper)
    tip_c=np.array((ex,360.5,34.3))
    tip_d=unit((0.,np.cos(np.radians(34.)),-np.sin(np.radians(34.))))
    ro,ri=3.18,2.90
    L=3.8
    n=36;u=X;v=unit(np.cross(tip_d,u));t=np.arange(n)/n*2*np.pi
    def sl(ang):return L+0.55*np.sin(ang)
    V=[];F=[];mi=[]
    for r,f_len in((ro,lambda a:0.),(ro,sl),(ri,sl),(ri,lambda a:.4)):
        for a in t:
            V.append(tip_c+tip_d*f_len(a)+r*(np.cos(a)*u+np.sin(a)*v))
    for k in range(3):
        for j in range(n):
            jn=(j+1)%n;F.append((k*n+j,k*n+jn,(k+1)*n+jn,(k+1)*n+j));mi.append(1 if k==2 else 0)
    for j in range(n):
        jn=(j+1)%n;F.append((3*n+j,3*n+jn,jn,j));mi.append(1)
    # Build outer steel + inner soot liner cleanly
    outer_V,outer_F=fix(V,[f for f,m in zip(F,mi) if m==0])
    inner_V,inner_F=fix(V,[f for f,m in zip(F,mi) if m==1])
    bore=cyl(ri-.04,0.3,1.2,tip_c,tip_d,24,.05)
    put('exhaust_tip',[(outer_V,outer_F,0),(inner_V,inner_F,1),bore+(1,)],[ES,SO],ang=40)

def build():
    fix_tailgate_and_glass();third_brake_light();exhaust()
