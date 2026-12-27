# ortho render of a scene collection: args blend? out dir
import bpy,sys
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];sc=bpy.data.scenes['XC70'];bpy.context.window.scene=sc
for c in sc.collection.children:c.hide_render=not any(c.name.startswith(k) for k in a[1].split(','))
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_object_outline=True
sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.resolution_percentage=100
cam=bpy.data.objects.new('ov',bpy.data.cameras.new('ov'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=200
# name: h centre, v centre, W,H cm, direction to camera
for n,(loc,d,W,H) in {'left':((50,14,8),(1,0,0),500,170),'front':((0,-50,8),(0,-1,0),220,170),'rear':((0,80,8),(0,1,0),220,170)}.items():
    cam.location=loc;cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=W/10
    sc.render.resolution_x=W*4;sc.render.resolution_y=H*4;sc.render.filepath=a[0]+f'/ov_{n}.png';bpy.ops.render.render(write_still=True)
