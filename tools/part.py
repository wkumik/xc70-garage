"""Build one library part (model/lib/NAME.py) in an empty scene, check it, render it. Never touches the owner's Blender.
    blender -b --factory-startup -P tools/part.py -- NAME [clay] [res=900]
Writes parts-out/NAME/: front.png, side.png, top.png, three_quarter.png (material colours, or clay = grey with cavity),
and prints each object's size (cm), triangle count, open edges and wrong-way faces, then the spec check for SPEC."""
import sys,os,json,math
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[R+'/model',R+'/model/_libs',R+'/tools']
import bpy,bmesh
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];name=a[0];opt=dict((x.split('=',1)+[''])[:2] for x in a[1:])
out=os.path.join(R,'parts-out',name);os.makedirs(out,exist_ok=True)
sc=bpy.context.scene;sc.name='XC70'
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
import lib
objs=[o for o in lib.build(name) if o.type=='MESH']
bpy.context.view_layer.update()
lo=Vector((1e9,)*3);hi=Vector((-1e9,)*3);tri=0;bad=0
print('PART',name)
for o in objs:
    c=[o.matrix_world@Vector(v)*10 for v in o.bound_box];l=Vector([min(v[i] for v in c) for i in range(3)]);h=Vector([max(v[i] for v in c) for i in range(3)])
    lo=Vector(map(min,lo,l));hi=Vector(map(max,hi,h))
    b=bmesh.new();b.from_mesh(o.data);t=sum(len(f.verts)-2 for f in b.faces);tri+=t
    opn=sum(1 for e in b.edges if not e.is_manifold);vol=b.calc_volume(signed=True);b.free()
    if vol<0:bad+=1
    print(f'  {o.name:34s} size {h.x-l.x:6.1f} x {h.y-l.y:6.1f} x {h.z-l.z:6.1f} cm  from ({l.x:.1f},{l.y:.1f},{l.z:.1f})  tris {t:6d}  open edges {opn:4d}  volume {"INSIDE OUT" if vol<0 else "ok"}  mats {[m.name for m in o.data.materials]}')
print(f'ALL  size {hi.x-lo.x:.1f} x {hi.y-lo.y:.1f} x {hi.z-lo.z:.1f} cm, {tri} tris, {len(objs)} objects, {bad} inside out')
m=lib.load(name)
spec=getattr(m,'SPEC','')
if spec:
    ar,pn=spec.split('/');f=os.path.join(R,'specs',ar+'.json')
    if os.path.exists(f):
        import specs
        p=next((p for p in json.load(open(f,encoding='utf-8'))['parts'] if p['name']==pn),None)
        if p is None:print('SPEC',spec,'not found')
        else:
            for w in {x['what'] for x in p.get('dims',[]) if x.get('axis')}:
                b=specs.best(p,w);i='xyz'.index(b['axis']);got=hi[i]-lo[i]
                print(f"SPEC {'ok ' if abs(got-b['cm'])<=max(.5,.03*b['cm']) else 'OFF'} {w}: part {got:.1f} cm, spec {b['cm']} ({b['src']})")
# ---- render ----
ctr=(lo+hi)/2/10;size=max(hi-lo)/10
res=int(opt.get('res','900'));sc.render.resolution_x=res;sc.render.resolution_y=int(res*.75)
sc.render.engine='BLENDER_WORKBENCH';s=sc.display.shading;s.light='STUDIO';s.show_cavity=True;s.cavity_type='BOTH';s.show_shadows=False
s.color_type='SINGLE' if 'clay' in opt else 'MATERIAL';s.single_color=(.6,.6,.6)
sc.display.shading.background_type='VIEWPORT';sc.display.shading.background_color=(.75,.78,.82)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=60
for v,d in {'front':(0,-1,.12),'side':(1,0,.12),'top':(0,.001,1),'three_quarter':(.8,-1,.65),'back_low':(-.8,1,.25)}.items():
    d=Vector(d).normalized();cam.location=ctr+d*size*2.6;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(out,v+'.png');bpy.ops.render.render(write_still=True)
print('RENDERS',out)
