"""Garage rules on a built car, for pull requests:
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/rules.py [-- AREA,AREA]
Checks every visible part (or only the given areas' collections):
  names   of a mirrored pair (NAME, NAME_r) the _r part sits on the right (x < 0) and the other on the left; no .001 copies
  floats  every part touches or overlaps another part (bounding boxes, 0.3 cm slack)
  ground  nothing below the ground
Exits 1 if anything fails. Coordinates in cm (1 Blender unit = 10 cm)."""
import bpy,sys
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
only=set(a[0].split(',')) if a else None
car=bpy.data.collections['XC70 car']
def area(o):return o.users_collection[0].name if o.users_collection else '?'
V=[o for o in car.all_objects if o.type=='MESH' and o.visible_get() and len(o.data.polygons)]
B={}
for o in V:
    P=[o.matrix_world@Vector(c) for c in o.bound_box];B[o.name]=([min(p[i] for p in P)*10 for i in range(3)],[max(p[i] for p in P)*10 for i in range(3)])
T=[o for o in V if only is None or area(o) in only]
bad={'names':[],'floats':[],'ground':[]}
for o in T:
    lo,hi=B[o.name];cx=(lo[0]+hi[0])/2;n=o.name
    if '.0' in n[-4:]:bad['names'].append(f'{n}: copy suffix')
    pair=n[:-2] if n.endswith('_r') else n+'_r'
    if pair in B and not(lo[0]<-.5<.5<hi[0]):
        if n.endswith('_r') and cx>0:bad['names'].append(f'{n}: named _r but on the left (x {cx:.1f})')
        if not n.endswith('_r') and cx<0:bad['names'].append(f'{n}: has a pair {pair} but sits on the right (x {cx:.1f})')
    if lo[2]<-.5:bad['ground'].append(f'{n}: {lo[2]:.1f} cm below the ground')
    s=.3
    if not any(all(lo[i]-s<=B[k][1][i] and B[k][0][i]<=hi[i]+s for i in range(3)) for k in B if k!=n):bad['floats'].append(f'{n}: touches nothing')
for k,v in bad.items():
    print(f'{k.upper()} {len(v)}');[print('  ',area(bpy.data.objects[x.split(":")[0]]),x) for x in v[:40]]
print('RULES','FAIL' if any(bad.values()) else 'PASS',f'({len(T)} parts)')
sys.exit(1 if any(bad.values()) else 0)
