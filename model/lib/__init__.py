"""Part library: one file per part, built on its own at the origin, placed in the car later.

Each part file has:
  NAME    object name prefix (the main object is called NAME; right-side copies are made at placement, ending in _r)
  SPEC    'area/part' in specs/<area>.json that holds its sizes, part numbers and sources
  ORIGIN  words: which point of the part sits at (0,0,0) (its mount point, e.g. 'centre of the base, under the case')
  build() makes the objects and returns them. Units cm, axes as the car: x left, y rear, z up, as the part sits fitted.
Helpers: kit (materials, kit.obj) and areas.haldex (prism, rev, cyl, ring, sweep, spline, rr, hexbolt, put).

Try one part:   blender -b --factory-startup -P tools/part.py -- NAME            (renders and sizes in parts-out/NAME/)
Live in Blender: import lib; lib.bench('NAME')                                  (collection 'parts bench', beside the car)
"""
import importlib,bpy
BENCH_AT=(0,-250,0)     # cm: in front of the car, on the ground

def load(n):return importlib.reload(importlib.import_module('lib.'+n))

def build(n):
    m=load(n);before={o.session_uid for o in bpy.data.objects};r=m.build() or []
    return [o for o in bpy.data.objects if o.session_uid not in before] or r     # not as_pointer: a new object can get a deleted one's address

def bench(*names,gap=40):
    """build parts live, side by side in front of the car, in the collection 'parts bench'"""
    from mathutils import Vector
    top=bpy.data.collections.get('XC70 car') or bpy.context.scene.collection
    c=bpy.data.collections.get('parts bench')
    if c is None:c=bpy.data.collections.new('parts bench');top.children.link(c)
    for i,n in enumerate(names):
        for o in [o for o in c.objects if o.get('lib_part')==n]:bpy.data.objects.remove(o)
        for o in build(n):
            for u in list(o.users_collection):u.objects.unlink(o)
            c.objects.link(o);o['lib_part']=n
            if o.parent is None:o.location+=Vector(((BENCH_AT[0]+(i-(len(names)-1)/2)*gap)/10,BENCH_AT[1]/10,BENCH_AT[2]/10))
    return c

def place(n,loc,rz=0,rx=0,ry=0):
    """Build part n and move it into the car: rotate (degrees, x then y then z) about its origin, then move to loc (cm)."""
    import math
    from mathutils import Matrix,Vector
    M=Matrix.Translation(Vector(loc)/10)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')
    objs=build(n)
    for o in objs:
        if o.parent is None:o.matrix_world=M@o.matrix_world
    return objs
