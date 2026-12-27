"""Headless test that the car builds from scripts alone:  blender -b --factory-startup -P tools/build_check.py"""
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/model',R+'/model/_libs']
import bpy
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
import xc
xc.build(base_file=R+'/model/xc70_base.blend')
V=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_get()]
print('OBJECTS',len(V),'TRIS',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in V))
bpy.ops.wm.save_as_mainfile(filepath=R+'/model/xc70_work.blend')
