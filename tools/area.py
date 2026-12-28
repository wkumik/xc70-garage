"""Try one or more areas on the saved car, without touching the owner's open Blender.
blender -b --factory-startup -Y model/xc70_work.blend -P tools/area.py -- AREAS OUTDIR VIEWS [only=PREFIX,PREFIX] [hide=PREFIX,PREFIX] [res=1400x900] [clay] [save=FILE.blend]
AREAS  names in model/areas joined by commas, or none
VIEWS  joined by ';' : name:camx,camy,camz>atx,aty,atz,lens      (cm, lens in mm on a 36 mm sensor)
       or ortho       : name:front|rear|left|right|top|under@cx,cy,cz,width   (cm)
only=  render only objects whose names start with these; hide= leave out objects whose names start with these; clay = plain grey, shows the surface; zebra = stripe reflections, shows lumps"""
import sys,os,importlib
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/model',R+'/model/_libs']
import bpy
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];opt=dict((x.split('=',1)+[''])[:2] for x in a[3:]);out=os.path.abspath(a[1]);os.makedirs(out,exist_ok=True)
sc=bpy.data.scenes['XC70'];bpy.context.window.scene=sc
import xc,areas
if a[0]!='none':
    areas.live(*a[0].split(','))
bpy.context.view_layer.update()
vis=[o for o in sc.objects if o.type=='MESH' and not o.hide_get()]
for o in sc.objects:
    if o.type=='MESH':o.hide_render=o not in vis or ('only' in opt and not o.name.startswith(tuple(opt['only'].split(',')))) or ('hide' in opt and o.name.startswith(tuple(opt['hide'].split(','))))
print('OBJECTS',len(vis),'TRIS',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in vis))
if 'save' in opt:bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt['save']),copy=True)
if 'zebra' in opt:
    sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='MATCAP';s.studio_light='check_reflection_horizontal.exr';s.color_type='SINGLE';s.single_color=(1,1,1)
elif 'clay' in opt:
    sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.color_type='SINGLE';s.single_color=(.6,.6,.6);s.show_cavity=True;s.cavity_type='BOTH'
else:
    for e in('BLENDER_EEVEE','BLENDER_EEVEE_NEXT'):
        try:sc.render.engine=e;break
        except TypeError:pass
    w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(.62,.68,.78,1);b.inputs[1].default_value=.9
    for k,(d,e) in enumerate((((.5,-.6,1),2.2),((-.7,.6,.8),1.4),((0,0,-1),.25))):
        l=bpy.data.lights.new(f'area_{k}','SUN');l.energy=e;l.angle=.5;q=bpy.data.objects.new(f'area_{k}',l);sc.collection.objects.link(q);q.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
sc.render.film_transparent=False;sc.render.image_settings.file_format='PNG';sc.render.resolution_percentage=100
W,H=map(int,opt.get('res','1400x900').split('x'));sc.render.resolution_x=W;sc.render.resolution_y=H
cam=bpy.data.objects.new('area_cam',bpy.data.cameras.new('area_cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_start=.05;cam.data.clip_end=500
D={'front':(0,-1,0),'rear':(0,1,0),'left':(1,0,0),'right':(-1,0,0),'top':(0,0,1),'under':(0,0,-1)}
for v in a[2].split(';'):
    n,s=v.split(':')
    if '@' in s:
        k,s=s.split('@');x,y,z,w=map(float,s.split(','));d=Vector(D[k]);at=Vector((x,y,z))/10;cam.data.type='ORTHO';cam.data.ortho_scale=w/10*max(1,H/W);cam.location=at+d*60
    else:
        p,q=s.split('>');at=[float(x) for x in q.split(',')];cam.data.type='PERSP';cam.data.lens=at[3];cam.location=Vector([float(x)/10 for x in p.split(',')]);d=cam.location-Vector(at[:3])/10
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}/{n}.png';bpy.ops.render.render(write_still=True);print('SAVED',sc.render.filepath)
