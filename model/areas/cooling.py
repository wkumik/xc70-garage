"""Cooling pack behind the grille and under the lock carrier: A/C condenser, charge air cooler, radiator, electric fan.
Coordinates cm: x left, y rear, z up. LEFT/RIGHT = the car's. A pair's right part ends in _r.
Front to back: condenser y -69.2..-67.2, charge air cooler -67..-63.6, radiator -63..-59, fan shroud -59..-53.5.
Radiator core 64 wide x 35 tall (z 28..63), top just under the lock carrier's top plate, bottom on the bumper's lower return.

SOURCES
 Owner's photos engine/IMG_20261228_1356xx (phone, 2026-12-28): 135640 (fan shroud, fan motor and its control unit from the
 right), 135654 (upper radiator hose to the right front, charge hose and alloy pipe to the left), 135625, 135631, 135703.
SEEN IN THE PHOTOS
 one electric fan in a black shroud behind the radiator, below the fresh air duct; a finned control unit on the shroud,
 right of the fan hub; black coolant hoses. The radiator, condenser and charge air cooler themselves are NOT visible.
ESTIMATES
 EVERY size, position and count below. Order of the three coolers, the two upper brackets with 2 bolts each, 4 condenser
 bolts, 4 shroud screws, 2 upper and 2 lower rubber mounts, the drain plug, fan size and its 7 blades, which side of the
 charge cooler is hot, and the runs of both charge pipes and the lower hose.
JOINS  The upper radiator hose is engine.py 'radiator_upper_hose' (its neck and clamp are here). The cold charge pipe ends on
 engine_head.py 'egr_mixer_pipe'. The hot pipe (turbo not modelled) and the lower hose end as cut stubs with a clamp.
LEFT OUT  A/C pipes beyond their two unions, wiring, expansion tank hoses.
 No filler cap on the radiator: the D5 is filled at the expansion tank (engine.py)."""
import numpy as np
from shapely.geometry import Point,box
from shapely.ops import unary_union
import kit
from areas import haldex as hx,engine_head as eh
from areas.haldex import put,prism,rev,cyl,ring,sweep,spline,rr,hexbolt,fix,X,Y,Z
REPLACES=()
M=kit.MAT.setdefault
M('rad_core',((.05,.052,.055),.6,.5,1));M('rad_fin',((.13,.135,.14),.7,.45,1));M('alu_cast',((.36,.36,.345),.25,.55,1))
M('cooler_alu',((.27,.27,.265),.7,.45,1));M('rubber',((.02,.02,.021),0,.75,1));M('bolt',((.30,.27,.21),.8,.45,1))
M('cover_black',((.028,.028,.03),0,.62,1));M('tank',((.52,.47,.36),0,.45,1))
CB,RB,BO,AL='cover_black','rubber','bolt','cooler_alu'

def block(x0,x1,y0,y1,z0,z1):
    """plain closed box, 12 triangles: for tubes and fins"""
    V=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    return fix(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def slab(x0,x1,y0,y1,z0,z1,r=.8,bev=.3):
    """rounded in the front view, from y0 (front) to y1 (rear)"""
    return prism(rr((x1-x0)/2,(z1-z0)/2,r,((x0+x1)/2,(z0+z1)/2)),(0,y1,0),X,Z,y1-y0,bev)

def core(name,w,y0,y1,z0,z1,pitch,fin,extra=()):
    """flat tubes across and fins upright on both faces of a thin dark sheet, framed top and bottom"""
    a=[block(-w,w,y0+.5,y1-.5,z0,z1),block(-w,w,y0,y1,z0,z0+.9),block(-w,w,y0,y1,z1-.9,z1)]
    b=[]
    for z in np.arange(z0+1.6,z1-1.2,pitch):b+=[block(-w,w,y0+.15,y0+.55,z,z+.3),block(-w,w,y1-.55,y1-.15,z,z+.3)]
    for x in np.arange(-w+1,w-.5,fin):b+=[block(x,x+.16,y0+.3,y0+.6,z0+.6,z1-.6),block(x,x+.16,y1-.6,y1-.3,z0+.6,z1-.6)]
    put(name,[(*p,0) for p in a+list(extra)]+[(*p,1) for p in b],['rad_core','rad_fin'])

def clamp(name,P,r,at):
    """hose clamp with its screw housing, at point number 'at' of the path"""
    T=np.gradient(P,axis=0)[at];T=T/np.linalg.norm(T);p=P[at];u=hx.unit(np.cross(T,X));u=u if u[2]>0 else -u
    put(name,[ring(r+.4,r-.1,-.6,.6,p,T,20,.1),cyl(.55,-.7,.7,p+u*(r+.55),np.cross(T,u),8,.1)],'steel')

def radiator():
    core('radiator_core',32.,-63.,-59.,28.,63.,1.15,1.6,[cyl(.9,0,2.4,(s*20.,-61,62.8),Z,12,.2) for s in(1,-1)])
    for s,n in((1,'radiator_tank'),(-1,'radiator_tank_r')):
        x0,x1=sorted((s*31.8,s*37.5))
        ribs=[block(x0+.5,x1-.5,-59.1,-58.7,z,z+.6) for z in(33.,40.,47.,54.,61.)]
        put(n,[slab(x0,x1,-63.4,-59.,27.6,64.6,1.6,.5),cyl(.9,0,1.6,(s*34.6,-61,28.),-Z,12,.2)]+ribs,CB)
    d=(0,1,0);c=(-34.6,-59.2,30.)
    put('radiator_drain_plug',[cyl(1.3,0,.7,c,d,16,.15),cyl(.8,.6,1.7,c,d,8,.1),block(-35.9,-33.3,-57.8,-57.2,29.7,30.3)],'tank')
    # rubber mounts: upper on two pegs on the core's top rail (bracket above), lower resting on the bumper's lower return
    put('radiator_mount_upper',[ring(2.,.85,63.,65.7,(20.,-61,0),Z,20,.35)],RB,True)
    put('radiator_mount_lower',[ring(2.,.85,25.8,27.7,(34.6,-61,0),Z,20,.35)],RB,True)
    # brackets from the pegs forward to the back of the lock carrier's front web (y -70)
    for s,suf in((1,''),(-1,'_r')):
        x=s*20.
        put('radiator_bracket'+suf,[slab(x-3.2,x+3.2,-69.95,-69.2,60.6,66.6,.7,.25),
                                    block(x-2.2,x+2.2,-69.4,-60.,65.6,66.5),cyl(2.4,65.6,66.7,(x,-61,0),Z,20,.2)],CB)
        for i,dx in enumerate((-1.7,1.7)):
            put(f'radiator_bracket_bolt_{i+1}{suf}',hexbolt((x+s*dx,-69.2,63.2),Y,1.,1.3,.8,.35),BO)

def condenser():
    core('ac_condenser',29.5,-69.2,-67.2,29.,61.,1.0,1.9)
    o=[]
    for s in(1,-1):
        o+=[cyl(1.35,28.4,61.6,(s*30.6,-68.2,0),Z,14,.3)]
        for z in(33.,54.):                                    # tabs out to the charge air cooler's tanks
            o+=[block(*sorted((s*31.4,s*36.6)),-67.9,-66.9,z-1.1,z+1.1)]
    for z in(50.,40.):o+=[cyl(1.2,0,2.6,(30.6,-67.6,z),Y,12,.2),cyl(.75,2.2,3.4,(30.6,-67.6,z),Y,8,.1)]     # the two pipe unions, left header
    put('ac_condenser_headers',o,AL)
    for z,w in((33.,'lower'),(54.,'upper')):
        for s,suf in((1,''),(-1,'_r')):put(f'condenser_bolt_{w}{suf}',hexbolt((s*34.6,-67.9,z),-Y,1.,1.3,.8,.35),BO)

def charge_cooler():
    core('charge_air_cooler',32.4,-66.8,-63.6,28.4,58.,1.5,1.45)
    for s,n,z in((1,'charge_air_cooler_tank',44.),(-1,'charge_air_cooler_tank_r',34.)):
        x0,x1=sorted((s*32.2,s*44.))
        put(n,[slab(x0,x1,-67.,-63.6,28.,58.4,2.4,.7),cyl(3.,0,4.,(s*40.8,-63.9,z),Y,20,.3)],AL)
    # cold side: from the left tank back and up to the lower end of engine_head.py's egr_mixer_pipe
    sx=eh.SNOUT_X;E=np.array((sx+22.8,-25.2,65.5));d=hx.unit((.4,.2,-2.6))
    P=spline([(40.8,-60.5,44),(40.8,-54,44),(36,-47,45),(27,-39,46.5),(19,-30,52),E+d*6.,E+d*.6],6)
    put('charge_pipe_cold',[sweep(P,3.1,18)],CB)
    put('charge_pipe_cold_hose',[sweep(P[:9],3.45,18),sweep(P[-6:],3.45,18)],RB)
    clamp('charge_pipe_cold_clamp_1',P,3.45,3);clamp('charge_pipe_cold_clamp_2',P,3.45,len(P)-3)
    # hot side: from the right tank back and under the engine toward the turbo, cut off there
    P=spline([(-40.8,-60.5,34),(-40.8,-54,33),(-36,-47,30.5),(-27,-40,30),(-19,-33,30.5)],6)
    put('charge_pipe_hot',[sweep(P,3.,18)],CB)
    put('charge_pipe_hot_hose',[sweep(P[:8],3.45,18)],RB)
    clamp('charge_pipe_hot_clamp_1',P,3.45,3);clamp('charge_pipe_hot_clamp_2',P,3.,len(P)-2)

def hoses():
    # upper: the hose itself is engine.py's; here the neck on the right tank and its clamp
    put('radiator_upper_hose_neck',[cyl(2.9,-.4,3.6,(-35.3,-59.,57.),Y,20,.2)],CB)
    clamp('radiator_upper_hose_clamp',np.array([(-35.3,-58.,57.),(-35.3,-57.,57.),(-35.3,-56.,57.)]),3.8,1)
    P=spline([(34.6,-58.6,34),(34.6,-55,34),(31,-50.5,34),(24,-47.5,34),(17,-46,34)],6);a=P[0]
    put('radiator_lower_hose_neck',[cyl(2.,-.4,3.,(a[0],-59.,a[2]),Y,18,.2)],CB)
    put('radiator_lower_hose',[sweep(P,2.5,16)],RB)
    clamp('radiator_lower_hose_clamp_1',P,2.5,3);clamp('radiator_lower_hose_clamp_2',P,2.5,len(P)-2)

def fan():
    cx,cz=0.,46.
    # shroud: back plate with the round opening, walls forward to the radiator, a collar round the fan and stiffening ribs
    out=rr(30.2,18.4,2.,(0,46.2));hole=Point(cx,cz).buffer(16.2,quad_segs=18)
    o=[prism(out.difference(hole),(0,-55.3,0),X,Z,.7,.2),prism(out.difference(out.buffer(-.8)),(0,-55.9,0),X,Z,3.05,.2),
       ring(17.,16.2,-58.6,-54.2,(cx,0,cz),Y,56,.25)]
    for x in(-28.,-23.,-19.,19.,23.,28.):o.append(block(x-.3,x+.3,-55.4,-54.6,28.4,64.))
    for z in(36.,56.):o+=[block(-30,-17,-55.4,-54.7,z-.3,z+.3),block(17,30,-55.4,-54.7,z-.3,z+.3)]
    for a in np.radians((18,90,162,234,306)):                # arms that carry the motor
        u=np.array((np.cos(a),0,np.sin(a)));o.append(sweep([np.array((cx,-54.4,cz))+u*r for r in np.linspace(3.8,16.6,5)],.7,8))
    for s in(1,-1):
        for z in(37.,49.):o.append(block(*sorted((s*29.8,s*34.6)),-59.,-58.,z-1.3,z+1.3))     # ears on the radiator tanks
    put('fan_shroud',o,CB,ang=40)
    for s,suf in((1,''),(-1,'_r')):
        for z,w in((49.,'upper'),(37.,'lower')):put(f'fan_shroud_screw_{w}{suf}',hexbolt((s*33.6,-58.,z),Y,.9,1.2,.7,.3),BO)
    # fan: hub and 7 swept blades
    o=[rev([(4.8,0),(4.8,2.),(4.2,2.6),(1.6,2.9)],(cx,-58.3,cz),Y,32)]
    for k in range(7):
        r=np.linspace(4.4,15.3,7);a=k*2*np.pi/7+.35*((r-4.4)/10.9)**2;h=np.interp(r,(4.4,15.3),(.36,.52))   # half angle
        V=[];n=len(r)
        for dy in(-.18,.18):
            for side,yy in((-1,-57.6),(0,-57.),(1,-56.4)):
                q=a+side*h*.72;V+=list(np.stack([cx+r*np.cos(q),np.full(n,yy+dy),cz+r*np.sin(q)],1))
        F=[]
        for i in range(n-1):
            for j in(0,1):
                p=j*n+i;F+=[(p,p+1,p+n+1,p+n),(p+3*n,p+4*n,p+4*n+1,p+3*n+1)]
            F+=[(i,i+3*n,i+3*n+1,i+1),(2*n+i,2*n+i+1,5*n+i+1,5*n+i)]
        for j in(0,1):
            for i in(0,n-1):f=(j*n+i,(j+1)*n+i,(j+4)*n+i,(j+3)*n+i);F.append(f if i==0 else f[::-1])
        o.append(fix(V,F))
    put('cooling_fan',o,CB,ang=45)
    put('cooling_fan_motor',[rev([(3.9,0),(4.3,.4),(4.3,3.6),(3.6,4.2),(1.4,4.4),(1.4,5.),(0,5.)],(cx,-55.6,cz),Y,32),
                             ring(4.7,4.,-54.8,-54.,(cx,0,cz),Y,32,.15)],'alu_cast')
    # control unit on the shroud, right of the hub
    put('fan_control_module',[slab(-29.5,-20.5,-54.8,-52.6,31.,41.,1.,.35)]+[block(x,x+.45,-52.8,-51.8,32.,40.) for x in np.arange(-28.7,-21.,1.4)],'alu_cast')
    put('fan_control_module_plug',[slab(-27.,-22.5,-54.6,-52.4,40.7,43.5,.5,.25)],CB)

def build():
    radiator();condenser();charge_cooler();hoses();fan()
