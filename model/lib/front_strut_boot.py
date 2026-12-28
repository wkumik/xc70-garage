"""Front strut dust boot and bump stop, left: bellows from under the top mount to the tube top, foam bump stop on the
piston rod.
Coordinates cm: car coordinates, ORIGIN = car origin; built where it sits on the LEFT (hard points in lib front_points).

SOURCES
 catalogue motostacja ktypenr 16845: Febi 181759 boot (OE 30647076, also 6800221, 9140068, 9191383),
   Febi 22641 bump stop (OE 8672087)
 olx 983769232/04: black bellows between the spring's top and the tube, inside the spring
ESTIMATES  every size: boot about 7 cm across, 6 folds; bump stop 5 cm long."""
import kit
from areas.haldex import put,rev,bellows
from lib.front_points import *

NAME='front_strut_boot'
SPEC='front_suspension/strut_boot'
ORIGIN='car origin; built in place on the left side'
kit.MAT.setdefault('fs_rubber',((.02,.02,.021),0,.75,1))

def build():
    put('front_strut_bump_stop',[rev([(RR+.02,4.0),(2.4,4.0),(2.5,4.6),(2.1,5.2),(2.4,5.8),(2.0,6.5),(2.2,7.2),(1.7,8.6),(RR+.02,8.9)],T,D,32)],'fs_rubber',ang=40)
    put(NAME,[bellows(3.6,13.5,3.1,3.35,2.6,RT+.03,T,D,k=6,n=32,dep=.6)],'fs_rubber',ang=40)
