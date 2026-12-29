"""One file per area of the car. Each has REPLACES (names of objects it takes over) and build()."""
import importlib,bpy
AREAS=('front_bumper','wheels','front_suspension','headlamps','rear_end','haldex','engine','engine_head','cooling','engine_cover','engine_extras','body','bonnet','rear_extras')   # finished areas, in build order; body goes last (it removes base objects others read)
def run(n):
    m=importlib.reload(importlib.import_module('areas.'+n))
    for k in getattr(m,'REPLACES',()):
        o=bpy.data.objects.get(k)
        if o:bpy.data.objects.remove(o)
    before={o.session_uid for o in bpy.data.objects};m.build()     # by object, not name: a rerun recreates objects under the same names
    top=bpy.data.collections.get('XC70 car');loose={o.name for o in top.objects} if top else set()   # parts reused in place end up loose
    file([o.name for o in bpy.data.objects if o.session_uid not in before or o.name in loose],n)
def file(names,n):
    """tidy outliner: objects an area made go into a child collection of 'XC70 car' named after the area; the rest of the car into 'base'"""
    top=bpy.data.collections.get('XC70 car')
    if top is None:return
    c=bpy.data.collections.get(n)
    if c is None:c=bpy.data.collections.new(n);top.children.link(c)
    for k in names:
        o=bpy.data.objects.get(k)
        if o is None:continue
        for u in list(o.users_collection):
            if u is not c:u.objects.unlink(o)
        if o.name not in c.objects:c.objects.link(o)
def tidy():
    top=bpy.data.collections.get('XC70 car')
    if top:file([o.name for o in top.objects],'base')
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
    after=AREAS[AREAS.index('body')+1:]           # these change the body's objects (bonnet hinges the skin), so they go after it
    for n in names:
        if n!='body' and n not in after:run(n)
    run('body')
    for n in after:run(n)
    for n in back:
        o=bpy.data.objects.get(n)
        if o:bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.materials if m.users==0 and m.name[-4:-3]=='.']:bpy.data.materials.remove(m)
