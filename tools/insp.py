import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
if a[0].endswith('.glb'):
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=a[0])
sc=bpy.context.scene
ms=[o for o in sc.objects if o.type=='MESH']
if a[0]=='-':
    for o in ms:print('OBJ',o.name,'|',o.data.name,len(o.data.polygons),'quads',sum(len(p.vertices)==4 for p in o.data.polygons),[m.type for m in o.modifiers],[round(v,2) for v in o.dimensions],[m.name for m in o.data.materials if m])
    print('IMAGES',[(i.name,i.filepath) for i in bpy.data.images]);print('LIBS',[l.filepath for l in bpy.data.libraries],'TEXTS',[t.name for t in bpy.data.texts])
bpy.context.view_layer.update()
P=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
lo=Vector([min(p[i] for p in P) for i in range(3)]);hi=Vector([max(p[i] for p in P) for i in range(3)])
print('SIZE',hi-lo);c=(lo+hi)/2;L=max(hi-lo)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=L*20;cam.data.clip_start=L/1000;cam.data.lens=70
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH'
sc.render.resolution_x=1100;sc.render.resolution_y=650;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
long_y=(hi-lo).y>(hi-lo).x
for n,(u,v) in enumerate([(1,.75),(-1,-.75)]):
    d=Vector((v,u,.45)) if long_y else Vector((u,v,.45))
    cam.location=c+d.normalized()*L*2.1;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=a[1]+f'_{n}.png';bpy.ops.render.render(write_still=True)
