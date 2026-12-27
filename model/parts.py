"""The XC70's parts, one function for each group. Outlines in cm, read from square-on views of the owner's own car."""
import numpy as np,shape as S
from kit import *
side=lambda o=0.:(lambda y,z:np.stack([S.side(y,z)+o,np.broadcast_to(y,np.shape(z)).astype(float),np.asarray(z,float)],-1))
# door gaps, bottom to top
GAP1=[(53.5,28),(51.9,42),(51.6,60),(52.5,75),(54,88),(55.2,94.5),(57,98)]
TOP1=[(57,98),(64,104.6),(74,111.8),(86,119.4),(100,127),(116,133.4),(132,137.6),(150,140),(171.5,141.2)]
GAP2=[(159.8,28),(159.6,45),(160.3,70),(162.3,86),(165,99),(168.2,118),(171.5,141.2)]
TOP2=[(171.5,141.2),(200,142),(225,142.4),(248,142.4)]
GAP3=[(236,28),(236.3,46),(239.5,56.5),(243.5,65),(247.5,72),(251.5,81),(253.4,91),(253.6,101),(252.2,112),(250,126),(248,142.4)]
WIN1=curve([(85.5,97.4),(120,98.6),(155,100.1)],4)+[(158,102.5)]+curve([(158,102.5),(162.5,118),(167.2,134)],4)[1:]+[(165.5,136.9)]+curve([(165.5,136.9),(150,136.3),(130,132.6),(112,126),(98,118.4),(85.5,109.3)],4)[1:]
SAIL=[(61.5,96.2),(84.6,97.3),(84.6,108.6),(74,101.5+3.2),(63,97.6)]
WIN2=[(173,101)]+curve([(173,101),(205,102),(237,104)],4)[1:]+[(241,107),(243.6,121),(242.4,137.4),(240.5,138.8)]+curve([(240.5,138.8),(210,138.8),(181,138)],4)[1:]+[(178,135.8)]
WIN3=[(265.5,109.2)]+curve([(265.5,109.2),(305,109.4),(343.5,109.6)],4)[1:]+[(346.2,112),(343.4,132),(340.5,139.6)]+curve([(340.5,139.6),(300,141.3),(257.5,140.4)],4)[1:]
def P(*a):return Polygon([p for q in a for p in q]).buffer(0)
DOOR1=P(curve(GAP1),curve(TOP1)[1:],curve(GAP2)[::-1]);DOOR2=P(curve(GAP2),curve(TOP2)[1:],curve(GAP3)[::-1])
W1,W2,W3=[rnd(Polygon(w).buffer(0),1.2) for w in(WIN1,WIN2,WIN3)]
def door_front():
    panel('door_front',side(),DOOR1.buffer(-.25),holes=[W1.buffer(1.1).union(Polygon(SAIL).buffer(.4))])
def door_rear():panel('door_rear',side(),DOOR2.buffer(-.25),holes=[W2.buffer(1.1)])
ARCH_R=curve([(234.5,43),(236,52),(240.5,61.5),(247,70),(256.5,77),(268,81.2),(280,82),(292,79.6),(302,74),(309,66),(314.5,57),(318.5,50),(321,45)])
ARCH_F=curve([(-36,57),(-33.5,62),(-29.5,68),(-22,74.3),(-11,78.8),(0,80.4),(12,79.8),(24,75.8),(33,69),(40.5,60),(46,50),(49.5,42),(51,36)])
SCREEN=[(46,99.8),(52,104),(65,112.5),(80,121),(100,130.5),(114,136),(125,140.8)]      # edge of the windscreen on the body side
LAMP=[(346.5,143.3),(350,130),(353.5,116),(355.5,105),(355.3,95),(354.8,75.5)]             # front edge of the rear lamp
def body_side():
    ys=np.arange(130,343,6.);top=[(y,float(S.edge(y)[0])) for y in ys]
    A=P(curve(SCREEN),top,curve(LAMP),[(330,73.6),(302,73.4)],[p for p in ARCH_R if p[0]<302][::-1],[(200,60),(120,60),(56,94.5)])
    A=A.difference(DOOR1.buffer(.25)).difference(DOOR2.buffer(.25))
    A=A.difference(Polygon([(50,30),(236,30),(249,90),(200,120),(60,92)]))
    A=max(A.buffer(-.3).buffer(.3).geoms,key=lambda g:g.area) if A.geom_type!='Polygon' else A
    panel('body_side',side(),A,holes=[W3.buffer(1.1)],r=.3)
def windows():
    for n,w in(('glass_front',W1),('glass_rear',W2),('glass_side',W3)):
        panel(n,side(-.35),w,'glass',r=0,rim=.4,bev=.1)
        panel('seal_'+n[6:],side(-.12),w.buffer(1.05),'black',holes=[w.buffer(.05)],r=0,rim=1,bev=.1,step=2)
    panel('mirror_sail',side(.1),Polygon(SAIL),'plastic',r=.4,rim=1.2)
# line between bonnet and front wing, seen from above (x,y), and the same line seen from the side
BON=[(73.6,-51),(75.2,-40),(76.8,-22),(78.4,0),(79.6,14),(79.4,21)]
def on_side(p):
    zz=np.arange(60,125,.1);o=[]
    for x,y in p:o.append((y,float(np.interp(-x,-S.side(np.full(zz.shape,y),zz)+zz*1e-6,zz))))
    return o
def fender():
    a=on_side(curve(BON));top=[(-60,77.2)]+a+[(27,92.8),(31.5,96.6),(38,98.2),(46,99.6)]
    A=P(top,[(50,97.6),(56,94.6)],[(y-.5,z) for y,z in curve(GAP1)[::-1] if 42.5<z<94],[q for q in ARCH_F[::-1] if q[1]>42.5],[(-38,61.8),(-60,61.8)])
    H=Polygon([(float(S.nose(x,z)),z) for x,z in Polygon(HEAD).segmentize(1).exterior.coords if x>55]+[(-75,58),(-75,80)]).buffer(0).buffer(.45)
    panel('fender',side(),max([A.difference(H)] if A.difference(H).geom_type=='Polygon' else A.difference(H).geoms,key=lambda g:g.area),r=.25,step=2.4)
def seals():
    """Black strips behind every gap, so that nobody can look through the car."""
    L=shapely.union_all([g.boundary for g in(DOOR1,DOOR2)]).buffer(2.4).difference(shapely.union_all([w.buffer(.9) for w in(W1,W2,W3)])).intersection(shapely.box(40,29,330,142.6))
    panel('door_seals',side(-1.5),L,'black',r=0,rim=0)
    panel('bonnet_seal',top(S.bonnet_fast,-2.0),LineString(BFRONT[::4]+curve(BON)[::4]+BREAR[1:14]).buffer(3),'black',out=(0,0,20),r=0,rim=0)
    panel('tail_seal',Tm(-2.2),LineString(Ts(curve(GATE,5))).buffer(3.),'black',out=RO,r=0,rim=0)
    e=[(float(np.interp(-y,-S.tail(_tx,z),_ts)),z) for y,z in curve(LAMP)];panel('tail_lamp_seal',Tm(-2.2),LineString(e).buffer(2.5),'black',out=RO,r=0,rim=0)
def both_sides(p):return [(x,y) for x,y in p]+[(-x,y) for x,y in p[::-1] if x>0]
BFRONT=curve([(0,-80),(20,-79.2),(30,-77.6),(40,-74.2),(50,-69.4),(60,-63),(68,-56.8),(73.2,-51.5)])
BREAR=curve([(79.4,21),(77.5,26.5),(71,28),(60,22.5),(50,17.5),(40,13.8),(20,10.8),(0,10)])
top=lambda f,o=0.:(lambda x,y:np.stack([np.asarray(x,float),np.broadcast_to(y,np.shape(x)).astype(float),f(x,y)+o],-1))
def bonnet():
    panel('bonnet',top(S.bonnet_fast),both_sides(BFRONT+curve(BON)+BREAR[1:]),mirror=False,out=(0,0,20),r=.5,step=3)
RFRONT=curve([(0,103.5),(20,104.2),(38,106.6),(50,110),(57.4,114)])
def roof():
    e=[(float(S.edge(y)[1])-.2,y) for y in np.arange(120,342,6.)]
    panel('roof',top(S.roof),both_sides(RFRONT+e+curve([(55.6,343),(40,346),(20,347.6),(0,348)])),mirror=False,out=(0,200,20),r=.3,step=4,bev=.15)
_sy,_sz=np.array(curve(SCREEN)).T;_sx=S.side(_sy,_sz)
def screen_z(x,y):
    x,y=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(y,float));zc=np.interp(y,[20,34,67,90,104,120],[94.5,102.4,120.2,131.6,138.3,145.5]);xb=np.interp(y,_sy,_sx);zb=np.where(y<46,99.8+(y-46)*.62,np.interp(y,_sy,_sz))
    return zc-(zc-zb)*np.abs(x/xb)**2.3
SBASE=curve([(0,33),(30,35),(50,40),(64,46.5),(70.5,52)])
def windscreen():
    k=(_sy>53)&(_sy<113);A=Polygon(both_sides(SBASE+[(x-.4,y) for x,y in zip(_sx[k],_sy[k])]+[(x,y-.3) for x,y in RFRONT[::-1]]))
    panel('windscreen',top(screen_z,-.2),A.buffer(-2.2),'windscreen',mirror=False,out=(0,90,20),r=0,rim=.5,bev=.1,step=4)
    panel('windscreen_band',top(screen_z,-.2),A,'black',holes=[A.buffer(-2.2)],mirror=False,out=(0,90,20),r=.3,rim=.6,bev=.1)
    bx,by=np.array(BREAR)[::-1].T;sx,sy=np.array(SBASE).T
    def z(x,y):
        a=np.abs(np.asarray(x,float));y=np.asarray(y,float);y0=np.interp(a,bx,by);y1=np.interp(a,np.r_[sx,76],np.r_[sy,58]);t=np.clip((y-y0)/np.maximum(y1-y0,1),0,1)
        z0=S.bonnet_fast(a,y0)-1.6;z1=screen_z(np.minimum(a,72),y1)-.6;return z0+(z1-z0)*t-1.2*np.sin(np.pi*t)
    panel('wiper_tray',top(z),both_sides([(x,y+.4) for x,y in BREAR[::-1] if x<72.5]+[(76,33),(77,44),(72,52)]+[(x,y+.3) for x,y in SBASE[::-1]]),'plastic',mirror=False,out=(0,40,20),r=0)
def warp(fn,z0,xmax=95):
    """Panels that wrap round a corner are drawn along the bumper's length s instead of x."""
    x=np.arange(0,xmax,.25);y=fn(x,z0);s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    s2x=lambda q:np.sign(q)*np.interp(np.abs(q),s,x);x2s=lambda q:np.sign(q)*np.interp(np.abs(q),x,s)
    def mp(o=0.):
        def g(u,z):
            u=np.asarray(u,float);X=s2x(u);z=np.broadcast_to(np.asarray(z,float),u.shape);Y=fn(X,z)
            if o:
                e=.3;t=np.stack([s2x(u+e)-s2x(u-e),fn(s2x(u+e),z)-fn(s2x(u-e),z)],-1);t/=np.linalg.norm(t,axis=-1,keepdims=True);sg=np.sign(z0) if False else 1
                X=X+t[...,1]*o*g.k;Y=Y-t[...,0]*o*g.k
            return np.stack([X,Y,z],-1)
        g.k=1;return g
    return mp,lambda p:[(float(x2s(a)),b) for a,b in p],x,s
Bm,Bs,_bx1,_bs1=warp(S.bump,48);Nm,Ns,_,_=warp(S.nose,67,90)
FO=(0,-20,50)
def sym(p):return p+[(-a,b) for a,b in p[::-1] if a>0]
def disc(c,r,n=32):return Polygon([(c[0]+r*np.cos(t),c[1]+r*np.sin(t)) for t in np.arange(n)/n*2*np.pi])
FOG=[(50.8,39.8),(62.5,39.8),(62.8,33),(60,28.6),(55,28),(51.6,31.5)]
GRILLE=[(0,72.3),(20,72.1),(33.3,71.3),(33.6,69.5),(30,58.6),(28,57.2),(15,56.7),(0,56.6)]
HEAD=[(43.4,62)]+curve([(43.4,62),(46.5,69),(50.4,75)],4)[1:]+curve([(50.4,75),(58,76.2),(68,76.4),(78,75.4),(83.2,73.2),(85,69.5),(84,65),(80.5,62),(70,61),(58,61),(43.4,62)],4)[1:-1]
def front():
    zz=np.linspace(25.5,57.6,12);edge=[]
    for z in zz:
        if z>57:z=57.6
        ya=-np.sqrt(max(39.6**2-(z-32)**2,0));edge.append((float(np.interp(ya,S.bump(_bx1,z),_bs1)),z))
    A=Polygon(sym([(0,25.5),(40,25.5)]+edge+[(edge[-1][0],61.4)]+Bs([(84.5,61.4),(82.5,60),(80.5,57.6)])+[(0,57.6)]))
    intake=Polygon(sym(Bs([(0,28.6),(29,28.6),(31.5,30.5),(31,38.2),(0,38.4)])));fog=Polygon(Bs(FOG));fog=fog.union(Polygon([(-a,b) for a,b in Bs(FOG)]))
    panel('bumper_front',Bm(),A,'plastic',holes=[rnd(intake,1),rnd(fog,1.5)],mirror=False,out=FO,r=.5,step=3)
    panel('bumper_intake',Bm(-4),intake.buffer(2),'black',mirror=False,out=FO,r=0,rim=0)
    for i,z in enumerate((30.6,33,35.4)):panel(f'bumper_intake_bar{i}',Bm(-2),Polygon(sym(Bs([(0,z-.5),(31.5,z-.5),(31.5,z+.5)])+[(0,z+.5)])),'plastic',mirror=False,out=FO,r=0,bev=.1,rim=2)
    panel('fog_lamp_back',Bm(-4),Polygon(Bs(FOG)).buffer(1.5),'black',out=FO,r=0,rim=0)
    panel('fog_lamp',Bm(-1.6),disc(Bs([(56.8,34.6)])[0],5.2),'clear',out=FO,r=0,rim=2,step=2)
    g=Polygon(sym(Ns(GRILLE)));mask=Polygon(sym(Ns([(0,57.4),(42.6,57.4),(43,61.8),(45.9,69),(49.4,75.2),(47,76.3),(41,77),(30,77.3),(0,77.6)])))
    panel('grille_surround',Nm(),mask,'plastic',holes=[rnd(g,1.6)],mirror=False,out=FO,r=.8,step=2.5)
    x=np.linspace(41.5,89.6,50);a=np.stack([x,S.bump(x,57.6),np.full(50,57.5)],-1);b=np.stack([x,S.nose(x,61)+.8,np.full(50,60.6)],-1);k=(b[:,1]<-29)&(x<83.5)
    m=(a+b)/2;m[:,2]+=.6;grid('bumper_top_step',np.stack([a,m,b])[:,k],'plastic',mirror=True,flip=False)
def grille():
    g=rnd(Polygon(sym(Ns(GRILLE))),1.6)
    panel('grille_frame',Nm(.5),g.buffer(.1),'chrome',holes=[g.buffer(-1.3)],mirror=False,out=FO,r=0,step=2,seg=1)
    panel('grille_back',Nm(-4),g,'black',mirror=False,out=FO,r=0,rim=0)
    i=g.buffer(-1);bars=[LineString([Ns([(-40,z)])[0],Ns([(40,z)])[0]]).buffer(.45,cap_style=2) for z in(60.6,64.3,68.2)]+[LineString([(s,50),(s,80)]).buffer(.4,cap_style=2) for x in(3.1,9.3,15.5,21.7,27.9) for s in(x,-x)]
    panel('grille_bars',Nm(-.6),shapely.union_all(bars).intersection(i.buffer(.5)),'chrome',mirror=False,out=FO,r=0,bev=.1,rim=2.2,step=2)
    panel('grille_diagonal',Nm(.4),LineString([(-17.5,56.9),(15,72)]).buffer(1.05,cap_style=2).intersection(g),'chrome',mirror=False,out=FO,r=0,bev=.25,step=2)
    panel('emblem_ring',Nm(1),disc((-1,65),3.6),'chrome',holes=[disc((-1,65),2.7)],mirror=False,out=FO,r=0,step=1)
    panel('emblem',Nm(.7),disc((-1,65),2.8),'blue',mirror=False,out=FO,r=0,step=1)
def headlamps():
    h=rnd(Polygon(Ns(HEAD)),.6)
    panel('headlamp',Nm(-2.6),h,'lens',out=FO,r=0,rim=2,step=3)
    for n,c,r in(('high',(51,67.6),4.9),('low',(63,68.6),6.4)):
        c=Ns([c])[0];panel('headlamp_'+n+'_reflector',Nm(-1.8),disc(c,r).intersection(h.buffer(-.7)),'chrome',out=FO,r=0,rim=1,step=2)
        panel('headlamp_'+n+'_bulb',Nm(-1.3),disc(c,r*.36),'white',out=FO,r=0,rim=.6,step=1)
    t=h.buffer(-.8).intersection(Polygon([(Ns([(74.5,0)])[0][0],50),(200,50),(200,90),(Ns([(75.5,0)])[0][0],90)]))
    panel('turn_signal_front',Nm(-1.8),t,'clear',out=FO,r=.8,rim=1,step=2)
    t=t.buffer(-1.6);panel('turn_signal_bulb',Nm(-1.5),t.intersection(disc(Ns([(79.5,69.5)])[0],2.6)),'amber',out=FO,r=0,rim=.4,step=1)
    panel('headlamp_cover',Nm(),h.buffer(-.1),'cover',out=FO,r=0,rim=1.5,step=2.5)
def plate(name,x,y,z,s):
    m=lambda a,b:np.stack([np.asarray(a,float),np.full(np.shape(a),y),np.asarray(b,float)],-1)
    panel(name+'_holder',lambda a,b:m(a,b)+[0,-.5*s,0],shapely.box(x-26.8,z-6.4,x+26.8,z+6.2),'black',mirror=False,out=(0,150,z),rim=1.5)
    panel(name,m,shapely.box(x-26,z-5.7,x+26,z+5.7),'white',mirror=False,out=(0,150,z),rim=.4,bev=.1)
Rm,Rs,_rx,_rs=warp(S.rbump,50);Tm0,Ts,_tx,_ts=warp(S.tail,85,84)
RO=(0,300,60)
def _dent(x,z):
    f=lambda a,b:1/(1+np.exp(-np.clip((a-b)/.7,-40,40)));return f(34,np.abs(x))*f(z,76.5)*f(94,z)
def Tm(o=0.,dent=False):
    g=Tm0(-o)
    def h(u,z):
        q=g(u,z)
        if dent:q[...,1]-=2.6*_dent(q[...,0],q[...,2])
        return q
    return h
GATE=[(59.8,62.8),(63,66),(64.7,74),(64.2,88),(62.8,99),(61.6,106),(58,120),(54,131),(50.6,140.5),(49,143.6)]
def rear():
    e=[]
    for z in np.linspace(30.5,73.4,14):
        ya=276.5+np.sqrt(max(39.6**2-(z-32)**2,0)) if z<66 else 304.;e.append((float(np.interp(-ya,-S.rbump(_rx,z),_rs)),z))
    A=Polygon(sym([(0,30.5),(55,30.5)]+e+Rs([(82,75.3),(68.5,75.2),(66,73),(64.2,66),(61.5,62)])+[(0,62)]))
    panel('bumper_rear',Rm(),A,'plastic',mirror=False,out=RO,r=.6,step=2.5,rim=5,bev=.5)
    panel('bumper_rear_step_panel',Rm(-.45) if False else Rm(.0),Polygon(sym(Rs([(0,42.5),(41,42.5),(44,46),(44,55),(42.5,56.6),(0,56.6)]))),'plastic',mirror=False,out=RO,r=1.5,off=.5,rim=1)
    x=np.linspace(-63,63,60);a=np.stack([x,S.rbump(x,62)-.2,np.full(60,61.8)],-1);b=np.stack([x,S.tail(x,62)-1.5,np.full(60,62.2)],-1);grid('bumper_rear_top',np.stack([a,b]),'plastic')
def tailgate():
    g=curve(GATE,5);A=Polygon(sym(Ts([(0,62.8)]+g)+[(0,146.2)]));w=rnd(Polygon(sym(Ts([(0,99.3)]+[(x-1.3,z) for x,z in g if 99.3<z<139.8])+[(0,141.2)])),1)
    panel('tailgate',Tm(0,True),A,holes=[w.buffer(.3)],mirror=False,out=RO,r=.4,step=2.2)
    panel('glass_tailgate',Tm(-.3),w,'glass',mirror=False,out=RO,r=0,rim=.6,bev=.1,step=4)
def taillamps():
    f=[]
    for y,z in curve(LAMP,6):f.append((float(np.interp(-(y+.45),-S.tail(_tx,z),_ts)),z))
    i=[(x+.5,z) for x,z in curve(GATE,5) if z>75.3];A=Polygon(Ts(i)+f+[]).buffer(0)
    lo=shapely.box(0,70,200,82.4);hi=Polygon(Ts([(40,117.5),(62.6,117.5),(60.2,127.5),(40,127.5)]))
    panel('tail_lamp',Tm(),A.difference(lo).difference(hi.buffer(0)),'red',out=RO,r=.3,step=2,bev=.15,rim=2.5)
    panel('tail_lamp_reverse',Tm(),A.intersection(lo),'clear',out=RO,r=.3,step=2,bev=.15,rim=2.5)
    panel('tail_lamp_turn',Tm(),A.intersection(hi),'clear',out=RO,r=.3,step=2,bev=.15,rim=2.5)
