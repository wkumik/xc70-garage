"""Shared hard points of the front suspension (left side, cm, car coordinates: x left, y rear, z up, zero on the ground
under the middle of the front axle). Not a part: every front_* part reads its positions from here so they always meet.
Sources: wheel centre measured (anchors.json); hub face from the wheels area; strut top from the engine area's tower
(estimate); tube and rod radius catalogue motostacja ktypenr 16845 TRW JGM877T (52 / 22 mm); spring 165 outside, wire
13.2-13.5 mm, 6 coils (catalogue Eibach R10902, KYB RC3463). Everything else is an estimate from the ad photos."""
import numpy as np
from areas.haldex import frame,unit

# ---- hard points, left side, cm (all estimates unless noted) ----
W=np.array((80.5,0.,33.))           # wheel centre: measured (anchors.json)
HUB_FACE=84.8                        # wheel seat on the hub/disc: wheels area (4.3 outside the wheel centre)
T=np.array((56.,10.,79.))            # top mount centre (bearing) under the tower top at z 80 (engine area)
B=np.array((72.,1.,22.))             # lower ball joint centre (raised and moved in to stay 0.8 inside the rim)
D=unit(B-T)                          # strut axis, downwards (about 16 deg inboard lean, 8 deg caster)
def ax(s):return T+D*s               # point on the strut axis, s cm below the top mount centre
TOWER_NUTS=[(56+5.6*np.cos(a),10+5.6*np.sin(a)) for a in np.radians((30,150,270))]
RT,RR=2.6,1.1                        # tube and rod radius (catalogue 52 / 22 mm)
S_TUBE=(10.,41.)                     # tube top and bottom
S_SEAT=25.5                          # lower spring seat
S_LINK=27.5                          # anti-roll bar link bracket
S_LABEL=(29.,33.5)
S_CLAMP=(34.,41.)                    # knuckle clamp round the tube
S_UPPER=3.8                          # upper spring seat
SPRING_OFF=(np.array((-4.,0,0)),np.array((-1.5,0,0)))   # spring axis offset at the bottom and the top seat
RC,RW,TURNS=(16.5-1.32)/2,.66,6.0    # coil radius to the wire centre, wire radius, coils
LINK_TOP=np.array((64.3,10.8,ax(S_LINK)[2]))   # anti-roll bar link, upper ball centre
LINK_BOT=np.array((64.3,10.8,29.5))  # lower ball centre, in the bar's end eye
BRACKET_X=(65.6,66.1)                # bracket plate on the tube (link stud goes through it along +x)
F=np.array((36.,.5,20.5))            # lower arm front bush centre, axis along y
R=np.array((44.,27.,19.75))          # lower arm rear bush centre, axis upright
TR=np.array((70.5,14.5,26.))         # track rod end ball centre
BAR_Z=32.3                           # anti-roll bar centre height over the subframe rails
RAIL_Z=(24.,30.)                     # subframe side rail underside and top


def spring_ends():
    """lower seat centre and spring axis (upwards), upper seat centre"""
    c=ax(S_SEAT)+SPRING_OFF[0]
    top=ax(S_UPPER)+SPRING_OFF[1]
    return c,unit(top-c),top
