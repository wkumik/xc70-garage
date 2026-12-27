"""Outer shape of the car as smooth functions, cm, x left, y rear, z up, origin middle of front axle on the ground.
side(y,z)->x   front(x,z)->y (bumper level)   nose(x,z)->y   rearb(x,z)->y (bumper)   tail(x,z)->y   top(x,y)->z"""
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator,RegularGridInterpolator
from scipy.ndimage import gaussian_filter,gaussian_filter1d
SEC={ # station y: (z,x) from the sill to the roof edge
-60:[(27,74),(33,80),(48,83.5),(60,80),(68,76),(73,73),(76,69),(78,63),(79.5,57),(81,50),(82,40)],
-45:[(25,79),(33,85.5),(48,88),(62,85.5),(73,83),(77,80),(79,74),(81,69),(83,63),(85,55),(87,42)],
-20:[(25,80),(34,87),(50,90),(66,89.5),(76,88),(79,84),(82,79),(85,74),(88,67),(90.5,57),(92,42)],
0:[(25,80),(35,87),(50,89.5),(68,90),(79,88),(83.5,82),(87.5,78),(91,73),(93.5,67),(95.5,57),(97,42)],
30:[(25,79.5),(35,87),(50,88.5),(70,89),(82,87.5),(88,83),(92.5,79.5),(96,75.5),(98.5,69),(100.3,58),(101.3,42)],
55:[(25,79),(35,87),(50,88.5),(72,89),(85,88),(91,84),(95,80.5),(101,77.5),(105,73.5),(107,67),(109,60)],
90:[(25,78),(36,87),(48,89),(72,89.3),(87,88),(93,84.5),(97,80.5),(106,77),(114,73),(122,68),(129,60)],
125:[(25,77.5),(36,87),(48,89),(72,89.3),(88,88),(94,84.5),(98,81),(110,76.5),(122,71),(132,64.5),(141,56)],
165:[(25,78),(36,86.5),(48,88.5),(72,89.3),(88.5,88.3),(95,84.5),(99.5,81),(112,77),(125,71.5),(135,65.5),(144,56.5)],
205:[(25,78.3),(36,86.5),(48,88.5),(72,89.6),(89.5,88.6),(95.5,85.3),(100.5,81),(112.5,77),(125.5,71.5),(135.5,65.5),(144.7,56.3)],
245:[(25,78.5),(36,86.5),(48,88.5),(72,90),(90,89),(96,86),(101.5,81),(113,77),(126,71.5),(136,65.5),(145,56)],
290:[(27,78),(37,86),(50,88.5),(72,89.5),(90,88),(96,85),(102,80),(113,76),(126,70.5),(136,64.5),(145,55.5)],
335:[(31,75),(40,83),(52,86),(72,86),(91,84.5),(97,82),(103,77),(113,73),(125,68.5),(135,63.5),(144,56.5)],
360:[(34,66),(41,78),(52,81),(72,81),(91,80.5),(97,79),(102,75),(107,67.5),(120,64),(131,60),(140,54)]}
_y=np.array(sorted(SEC));_S=np.array([SEC[k] for k in sorted(SEC)],float)
_yy=np.arange(-60,372.1,1.);_FS=gaussian_filter1d(CubicSpline(_y,_S,bc_type='natural')(_yy),9,axis=0,mode='mirror')
_f=CubicSpline(_yy[::6],_FS[::6])   # lengthwise lines without the small bumps of single readings
_YY=np.arange(-70,372.1,1.);_ZZ=np.arange(20,152.1,.5)
def _tab():
    T=np.zeros((len(_YY),len(_ZZ)))
    for i,y in enumerate(_YY):
        s=_f(y);p=PchipInterpolator(s[:,0],s[:,1]);d=p.derivative();z=_ZZ
        a,b=s[0,0],s[-1,0];T[i]=np.where(z<a,p(a)+d(a)*(z-a),np.where(z>b,p(b)+d(b)*(z-b),p(np.clip(z,a,b))))
    return gaussian_filter(T,(2,2.4),mode='nearest')
_T=_tab();_R=RegularGridInterpolator((_YY,_ZZ),_T,bounds_error=False,fill_value=None)
def side(y,z):
    y,z=np.broadcast_arrays(np.asarray(y,float),np.asarray(z,float));return _R(np.stack([y,z],-1))
def edge(y):return _f(np.asarray(y,float))[...,-1,0],_f(np.asarray(y,float))[...,-1,1]  # roof edge z,x
def _ext(p,X):  # past the last point the line runs straight on
    a,b=np.array(p,float).T;f=PchipInterpolator(a,b);k=(b[-1]-b[-2])/(a[-1]-a[-2]);return f(np.minimum(X,a[-1]))+k*np.maximum(X-a[-1],0)
def _plan(L):
    """L: {z:[(x,y)...]} plan curves; returns y(x,z) through common x fractions"""
    zs=sorted(L);X=np.arange(0,96,.5);A=np.array([_ext(L[z],X) for z in zs])
    G=gaussian_filter(np.array(A),(0,3),mode='nearest');G=np.where(X<3,A,G)
    ip=PchipInterpolator(zs,G,axis=0,extrapolate=True);Z=np.arange(zs[0]-2,zs[-1]+2.1,.5);T=ip(np.clip(Z,zs[0],zs[-1]))
    R=RegularGridInterpolator((X,Z),T.T,bounds_error=False,fill_value=None)
    def g(x,z):
        x,z=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(z,float));return R(np.stack([x,np.clip(z,Z[0],Z[-1])],-1))
    return g
def _off(c,d,x1):  # front plan curve moved back by d, narrower too
    return [(x*(1-d/95.),y+d) for x,y in c]
B0=[(0,-93),(15,-92.6),(30,-91),(40,-89),(50,-85.5),(60,-80.5),(70,-73),(78,-64),(84,-54),(87.5,-45),(90,-35),(92,-22)]
bump=_plan({24:_off(B0,14,0),30:_off(B0,7,0),35:_off(B0,3.3,0),40:_off(B0,1,0),50:B0,55:_off(B0,1.2,0),58:_off(B0,2.6,0)})
nose=_plan({57:[(0,-91),(20,-90),(30,-88.5),(40,-86),(50,-80),(60,-72.5),(70,-63),(78,-53),(84,-42),(88,-30)],
68:[(0,-88),(20,-87),(30,-85.5),(40,-82),(50,-76),(60,-68.5),(70,-59),(78,-49.5),(83.5,-40),(88,-28)],
74:[(0,-85.5),(20,-84.5),(30,-83),(40,-79),(50,-73),(60,-66),(70,-57),(78,-47),(83,-38),(88,-26)],
78:[(0,-79),(20,-78),(30,-76),(40,-73),(50,-69),(60,-62.5),(70,-54),(78,-43.5),(82.5,-35),(88,-20)]})
R0=[(0,381.5),(20,381.2),(40,380),(55,377.5),(66,373.5),(74,367.5),(79.5,359),(83,348),(86,335),(89,318)]
_r=lambda d:[(x*(1-d/110.),y-d) for x,y in R0]
rbump=_plan({28:_r(14),34:_r(7),38:_r(3.5),43:_r(1),50:R0,55:_r(.8),58:_r(2.5),62:[(0,377),(40,375.5),(55,373),(66,369),(74,363.5),(79.5,356),(83.2,346),(86.3,333),(89,318)],75:[(0,377),(40,376),(60,371.5),(70,367),(76,362),(80.5,355),(83.8,346),(86,335),(89,318)]})
tail=_plan({60:[(0,370.5),(30,370),(50,369),(62,367.5),(70,365),(76,361),(80,355),(84,343)],
72:[(0,371),(30,370.5),(50,369),(62,367.5),(70,365),(76,361),(80,355),(84,343)],
90:[(0,370.5),(30,369.7),(50,368),(62,366),(70,363),(76,359),(80,353),(84,341)],
102:[(0,370),(30,369),(50,367),(60,365),(66,362),(72,357),(76,351),(80,343)],
117:[(0,367),(30,365.8),(50,363),(58,360.5),(63,357),(68,350),(72,341),(76,330)],
131:[(0,361.5),(30,360.5),(45,358.3),(55,354.5),(60,350.5),(64,344),(68,333),(72,322)],
141:[(0,356.5),(30,355.5),(45,352.5),(52,349),(57,343),(61,333),(66,320),(72,310)],
147:[(0,349),(30,347.8),(45,344.5),(52,340),(57,331),(61,320),(66,308),(72,297)]})
# front and rear corners: the side takes over the nose's and the tail's shape, so that lamps and wings are one skin
def _corner():
    global _T,_R
    X=np.arange(40,95,.25);up=lambda a,b,v:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip((v-a)/(b-a),0,1))
    for j,z in enumerate(_ZZ):
        n=np.interp(_YY,nose(X,np.clip(z,58,79)),X);wn=1-up(-44,-14,_YY);wn=wn*(1-up(78,84,z))*up(56,60,z)
        t=np.interp(-_YY,-tail(X,np.clip(z,62,147)),X);wt=up(318,345,_YY)*up(62,72,z);_T[:,j]=_T[:,j]*(1-wn-wt)+n*wn+t*wt
    _R=RegularGridInterpolator((_YY,_ZZ),_T,bounds_error=False,fill_value=None)
# _corner()  (dropped: it dented the skin)
# centre line of everything on top, and the bonnet and windscreen
CZ=PchipInterpolator([-86,-80,-77,-70,-60,-45,-20,0,20,38],[74,78.3,79.6,82,85,88.5,93.3,96.7,99.8,102.6],extrapolate=True)
RZ=CubicSpline([90,105,120,135,150,170,200,245,290,330,345,355],[132.8,139,143.2,145.6,147,148.2,149,149.4,149.4,148.8,147.3,144.8])
def bonnet(x,y):
    """z: middle line blended into the side sections"""
    x=np.abs(np.asarray(x,float));y=np.asarray(y,float);x,y=np.broadcast_arrays(x,y);o=np.empty(x.shape).ravel()
    for i,(a,b) in enumerate(zip(x.ravel(),y.ravel())):
        s=_f(np.clip(b,-60,58));c=CZ(b);s=s-np.array([.33*max(0,-60-b),0]);X=np.r_[-s[::-1][1:4,1][::-1],0,s[::-1][:,1]][3:] if 0 else np.r_[0,s[::-1][:,1]];Z=np.r_[c,s[::-1][:,0]]
        k=np.r_[True,np.diff(X)>1e-6];X,Z=X[k],Z[k];o[i]=np.interp(a,_bx,PchipInterpolator(X,Z,extrapolate=True)(_bx))
    return o.reshape(x.shape)
_bx=np.linspace(0,92,93)
_gx=np.arange(0,93,1.);_gy=np.arange(-84,60.1,1.);_B=None
def bonnet_fast(x,y):
    global _B
    if _B is None:
        T=gaussian_filter(bonnet(*np.meshgrid(_gx,_gy)),1.5,mode=('nearest','mirror'));_B=RegularGridInterpolator((_gy,_gx),T,bounds_error=False,fill_value=None)
    x,y=np.broadcast_arrays(np.abs(np.asarray(x,float)),np.asarray(y,float));return _B(np.stack([y,x],-1))
def roof(x,y):
    ze,xe=edge(y);t=np.abs(np.asarray(x,float))/xe;zc=RZ(y);return zc-(zc-ze)*(.30*t**2+.70*t**11)
