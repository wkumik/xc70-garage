"""One file per area of the car. Each has REPLACES (names of objects it takes over) and build()."""
import importlib,bpy
AREAS=('front_bumper','wheels','rear_end','haldex','engine','engine_head','body')   # finished areas, in build order; body goes last (it removes base objects others read)
def run(n):
    m=importlib.reload(importlib.import_module('areas.'+n))
    for k in getattr(m,'REPLACES',()):
        o=bpy.data.objects.get(k)
        if o:bpy.data.objects.remove(o)
    m.build()
def restore():
    """live re-run after 'body': bring back the base objects (b_*) it removed, from xc70_base.blend (written by tools/build_check.py)"""
    import os
    f=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'xc70_base.blend');had=set(bpy.data.materials)
    with bpy.data.libraries.load(f) as (a,b):b.objects=[n for n in a.objects if n.startswith('b_') and n not in bpy.data.objects]
    c=bpy.data.collections.get('XC70 car') or bpy.context.scene.collection
    for o in b.objects:c.objects.link(o)
    for m in set(bpy.data.materials)-had:
        k=bpy.data.materials.get(m.name[:-4]) if m.name[-4:-3]=='.' else None
        if k:m.user_remap(k);bpy.data.materials.remove(m)
    return [o.name for o in b.objects]
def live(*names):
    """rebuild areas in an open Blender: base objects back in, run, then drop the ones that were only needed as input"""
    back=restore()
    for n in names:run(n)
    if 'body' not in names:run('body')
    for n in back:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.materials if m.users==0 and m.name[-4:-3]=='.']:bpy.data.materials.remove(m)
