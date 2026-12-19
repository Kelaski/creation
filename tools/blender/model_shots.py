# Quick review pictures of one generated model in headless Blender: a sun and sky, the views side
# by side in one PNG (needs ffmpeg). For the real light use tests/tools/map_prop_shots.tscn.
#   blender -b assets/source/street/car_a.blend -P tools/blender/model_shots.py -- out.png [fl,br,front,left] [900] [x,y,z,radius]
# Views: fl fr bl br (three quarter), fll frl bll brl (low), front back left right top under, fh bh (high). The last
# argument aims at a Godot point: the close-up.
import bpy,sys,math,os
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]
out=a[0]; views=(a[1] if len(a)>1 else "fl,br,front,left").split(","); res=int(a[2]) if len(a)>2 else 900
sc=bpy.context.scene
for o in list(sc.objects):
    if o.name.endswith("colonly"): o.hide_render=True
obs=[o for o in sc.objects if o.type=="MESH" and not o.hide_render]
if not any(m and m.name=="vcol_flat" for o in obs for m in o.data.materials): pass
P=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box]
lo=Vector([min(p[i] for p in P) for i in range(3)]);hi=Vector([max(p[i] for p in P) for i in range(3)])
ctr=(lo+hi)/2;rad=(hi-lo).length/2
if len(a)>3:
    x,y,z,r=map(float,a[3].split(","));ctr=Vector((x,-z,y));rad=r
D={"fl":(-1,1.15,.5),"fr":(1,1.15,.5),"bl":(-1,-1.15,.5),"br":(1,-1.15,.5),"front":(0,1,.12),"back":(0,-1,.12),"left":(-1,0,.1),"right":(1,0,.1),"top":(0,.001,1),"fh":(-.5,.8,1.1),"bh":(.5,-.8,1.1),"under":(.5,.6,-1),"fll":(-.9,1.4,.15),"brl":(.9,-1.4,.15),"frl":(.9,1.4,.15),"bll":(-.9,-1.4,.15)}
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND");bg.inputs[0].default_value=(.62,.7,.8,1);bg.inputs[1].default_value=.5
s=bpy.data.lights.new("s","SUN");s.energy=2.0;s.color=(1,.95,.86);s.angle=.03;so=bpy.data.objects.new("s",s);sc.collection.objects.link(so);so.rotation_euler=(math.radians(48),math.radians(8),math.radians(150))
s2=bpy.data.lights.new("s2","SUN");s2.energy=.7;so2=bpy.data.objects.new("s2",s2);sc.collection.objects.link(so2);so2.rotation_euler=(math.radians(50),0,math.radians(-30))
me=bpy.data.meshes.new("g");me.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);g=bpy.data.objects.new("g",me);sc.collection.objects.link(g);g.location.z=-.002 if lo.z>-.5 else lo.z-.01  # a pool: see into it
m=bpy.data.materials.new("g");m.use_nodes=True;next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs[0].default_value=(.17,.17,.18,1);me.materials.append(m)
sc.render.engine="BLENDER_EEVEE";sc.view_settings.view_transform="Standard"
try: sc.eevee.taa_render_samples=24
except Exception: pass
sc.render.resolution_x=res;sc.render.resolution_y=int(res*.66)
cam=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60;cam.clip_start=.02
fs=[]
for i,v in enumerate(views):
    d=Vector(D[v]).normalized();co.location=ctr+d*rad*(3.35 if len(a)<=3 else 3.5)
    if v=="under": g.hide_render=True
    co.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
    f=os.path.splitext(out)[0]+"_%d.png"%i;sc.render.filepath=f;bpy.ops.render.render(write_still=True);fs.append(f);g.hide_render=False
import subprocess
n=len(fs);cols=2 if n>1 else 1
cmd=["ffmpeg","-loglevel","error","-y"]+sum([["-i",f] for f in fs],[])
cmd+=["-filter_complex","".join("[%d:v]"%i for i in range(n))+("concat=n=%d:v=1:a=0,"%n if n>1 else "null,")+"tile=%dx%d"%(cols,math.ceil(n/cols)),"-frames:v","1",out]
subprocess.run(cmd,check=True)
for f in fs: os.remove(f)
