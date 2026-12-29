"""Front suspension: puts the small parts from model/lib in the car and mirrors them to the right side.

The parts are built in car coordinates on the left, all from the shared points in lib/front_points.py (sources and
estimates: there, in each part file and in specs/front_suspension.json).
"""
import bpy
import lib
REPLACES=()
PARTS=('front_knuckle','front_hub','front_abs_sensor',
       'front_strut','front_spring','front_strut_mount','front_strut_boot',
       'front_lower_arm','front_arm_bushes','front_ball_joint',
       'front_antiroll_bar','front_antiroll_clamp','front_antiroll_link',
       'front_tie_rod_end')
CENTRE=('front_antiroll_bar',)      # goes across the car: no right-side copy

def mirror(o):
    """Right-side copy: x turned over in the mesh itself, faces turned back outward."""
    n=o.name+'_r';old=bpy.data.objects.get(n)
    if old:bpy.data.objects.remove(old)
    me=o.data.copy();me.name=n
    M=o.matrix_world.copy();me.transform(M)
    for v in me.vertices:v.co.x=-v.co.x
    me.flip_normals();me.update()
    r=bpy.data.objects.new(n,me)
    for c in o.users_collection:c.objects.link(r)
    return r

def build():
    for n in PARTS:
        objs=lib.build(n);bpy.context.view_layer.update()
        for o in objs:
            if o.name not in CENTRE:mirror(o)
