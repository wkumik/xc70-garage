"""Headlamps: the small parts from model/lib/headlamp_*.py placed in the car, left one built, right one mirrored.

Glass, clips, reflectors, bulbs, housing, caps, levelling motor and plugs are all in car coordinates, from the shared points in
lib/headlamp_points.py (sources and estimates: there, in each part file and in specs/lights.json).
Runs before engine: the lock carrier's arms are cut to go round the lamps.
"""
import bpy
import lib
from areas.front_suspension import mirror
PARTS=('headlamp_housing','headlamp_inner','headlamp_lens','headlamp_covers','headlamp_extras')
OLD=('headlamp','headlamp_frame','headlamp_cover','headlamp_high_reflector','headlamp_low_reflector','headlamp_high_bulb','headlamp_low_bulb',
     'headlamp_low_ring','headlamp_high_lens','headlamp_low_lens','turn_signal_reflector','turn_signal_bulb','turn_signal_front')
REPLACES=tuple(n+s for n in OLD for s in('','_r'))+('b_xlight',)      # b_xlight: the base mesh's own lamp glass

def build():
    for n in PARTS:
        objs=lib.build(n);bpy.context.view_layer.update()
        for o in objs:mirror(o)
