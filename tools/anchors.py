"""Measure where everything sits now:  blender -b --factory-startup -Y model/xc70_work.blend -P tools/anchors.py"""
import bpy,json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));p=R+'/model/anchors.json';A=json.load(open(p)) if os.path.exists(p) else {}
A['extents']={o.name:[[round(min(v.co[i] for v in o.data.vertices)*10,1) for i in range(3)],[round(max(v.co[i] for v in o.data.vertices)*10,1) for i in range(3)]] for o in sorted(bpy.data.objects,key=lambda o:o.name) if o.type=='MESH' and len(o.data.vertices) and not o.hide_get()}
json.dump(A,open(p,'w'),indent=0);print(len(A['extents']))
for k,v in A['extents'].items():
    if not k.startswith('b_'):print(k,v)
