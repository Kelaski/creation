# The figure's body: a CC0 base human (the MPFB2 extension, bl_ext.user_default.mpfb) shaped by params.py
# and facefit.json (the face, fitted to the reference by its landmarks), then posed: feet and hands by
# IK onto their spots, each fingertip onto the phone. Writes body.npz, all that selfie_statue.py needs,
# so only a change of shape or pose needs the extension:
#   python .claude/skills/blender-core/scripts/run_in_blender.py assets/source/street/selfie_py/body.py
import bpy, bmesh, sys, math, importlib, os, json
import numpy as np
import addon_utils
WD = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(WD + "/../../../..").replace("\\", "/") + "/"
exec(open(WD + "/cam.py", encoding="utf-8").read()); exec(open(WD + "/params.py", encoding="utf-8").read())
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
HS=importlib.import_module("bl_ext.user_default.mpfb.services.humanservice").HumanService
TS=importlib.import_module("bl_ext.user_default.mpfb.services.targetservice").TargetService
win=bpy.context.window_manager.windows[0]; area=win.screen.areas[0]
with bpy.context.temp_override(window=win,area=area,scene=bpy.context.scene,view_layer=bpy.context.view_layer):
    human=HS.create_human(mask_helpers=True,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=0.1,macro_detail_dict=MACRO)
    TD=os.path.join(os.path.dirname(sys.modules["bl_ext.user_default.mpfb"].__file__),"data","targets")
    FF=json.load(open(WD+"/facefit.json"))
    for k,v in list(TARGETS.items())+list(FF["t"].items())+list(EXTRA.items()):
        sub,n=k.split("/")
        names=[n] if not n.startswith("*") else ["l-"+n[1:],"r-"+n[1:]]
        for nn in names:
            TS.load_target(human,os.path.join(TD,sub,nn+".target.gz"),weight=v)
    TS.bake_targets(human)
    rig=HS.add_builtin_rig(human,"default")
bpy.context.view_layer.update()
s=SCALE
print("scale",s)
rig.scale=(s,s,s); bpy.context.view_layer.update()
pb=rig.pose.bones
def upd(): bpy.context.view_layer.update()
def rotw(name,axis,deg):
    b=pb[name]; M=rig.matrix_world@b.matrix; h=M.translation.copy()
    R=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-h)
    b.matrix=rig.matrix_world.inverted()@(R@M); upd()
def head(n): return rig.matrix_world@pb[n].head
def tail(n): return rig.matrix_world@pb[n].tail
def ik(bone,target,pole,n,ang=-90):
    for nm,loc in (("t",target),("p",pole)):
        e=bpy.data.objects.new("ik_%s_%s"%(nm,bone),None); e.location=loc; bpy.context.scene.collection.objects.link(e)
    c=pb[bone].constraints.new("IK"); c.target=bpy.data.objects["ik_t_"+bone]; c.pole_target=bpy.data.objects["ik_p_"+bone]
    c.pole_angle=math.radians(ang); c.chain_count=n; c.use_tail=True; upd()
    m={b.name:b.matrix.copy() for b in pb}
    chain=[];b=pb[bone]
    for _ in range(n): chain.append(b.name); b=b.parent
    pb[bone].constraints.remove(c)
    for nm in reversed(chain): pb[nm].matrix=m[nm]; upd()
    print("ik",bone,"miss",(tail(bone)-Vector(target)).length)
# ---- pose
V=Vector
def frame(d,a):
    d=V(d).normalized(); n=d.cross(V(a)).normalized(); a=n.cross(d).normalized(); return Matrix((d,a,n)).transposed()
def set_rot(name,R):  # world rotation about the bone's head
    b=pb[name]; M=rig.matrix_world@b.matrix; h=M.translation.copy()
    b.matrix=rig.matrix_world.inverted()@(Matrix.Translation(h)@R.to_4x4()@Matrix.Translation(-h)@M); upd()
def orient_hand(sd,d,across):
    w=head("wrist."+sd); cd=head("finger3-1."+sd)-w; ca=head("finger2-1."+sd)-head("finger5-1."+sd)
    set_rot("wrist."+sd, frame(d,across)@frame(cd,ca).inverted())
def curl(sd,f,angs,spread=0.0):
    w=head("wrist."+sd); d=head("finger3-1."+sd)-w; a=(head("finger2-1."+sd)-head("finger5-1."+sd)).normalized()
    sign=-1 if sd=="R" else 1
    n=d.cross(a).normalized()
    if spread: set_rot("finger%d-1.%s"%(f,sd),Matrix.Rotation(math.radians(spread),3,n))
    for j,x in enumerate(angs): 
        fd=tail("finger%d-%d.%s"%(f,j+1,sd))-head("finger%d-%d.%s"%(f,j+1,sd)); ax=fd.cross(n).normalized()
        set_rot("finger%d-%d.%s"%(f,j+1,sd),Matrix.Rotation(math.radians(x*sign),3,ax))
# hips and spine: weight a touch on his left leg
root=pb["root"]; M=root.matrix.copy()
root.matrix=Matrix.Translation((HIP[0]/s,HIP[1]/s,HIP[2]/s))@M; upd()
ank={"R":unproject(347,888,0.0),"L":unproject(477,896,0.0)}
for sd,t in ank.items():
    t.z=ANK_Z; sx=-1 if sd=="R" else 1
    ik("lowerleg02."+sd,t,V((t.x+sx*KNEE[sd],-1.0,0.55)),4)
    f=tail("foot."+sd)-head("foot."+sd); cur=math.degrees(math.atan2(f.x,-f.y)); 
    set_rot("foot."+sd,Matrix.Rotation(math.radians(TOE[sd]-cur),3,'Z'))
    f=tail("foot."+sd)-head("foot."+sd); print("foot",sd,cur,tuple(round(c,3) for c in f))
wr=unproject(*WR_R); wl=unproject(*WR_L); er=unproject(*EL_R); el=unproject(*EL_L)
for sd in "RL":
    rotw("clavicle."+sd,'Y',CLAV[sd])
def arm(sd,w,e):
    sh=head("upperarm01."+sd); pole=e+(e-(sh+w)*.5).normalized()*0.6
    print(sd,"reach",(w-sh).length, "arm",sum(pb[n+"."+sd].length for n in("upperarm01","upperarm02","lowerarm01","lowerarm02"))*s)
    ik("lowerarm02."+sd,w,pole,4); print("elbow want",tuple(round(c,3) for c in e),"got",tuple(round(c,3) for c in head("lowerarm01."+sd)))
arm("R",wr,er); arm("L",wl,el)
b=pb["neck02"]; M=rig.matrix_world@b.matrix; h=M.translation.copy()
b.matrix=rig.matrix_world.inverted()@(Matrix.Translation(h+V(FF["tr"]))@__import__("mathutils").Euler([math.radians(a) for a in FF["rot"]],"XYZ").to_matrix().to_4x4()@Matrix.Scale(1+FF.get("sc",0),4)@Matrix.Translation(-h)@M); upd()
orient_hand("R",HAND_R,(-.75,-.1,.8)); orient_hand("L",HAND_L,HAND_LA)
for f,a,sp in FING_L: curl("L",f,a,sp)
def solve(sd,f,target,bend=(1.0,.9,.6),sp=(-35,35),fl=(-10,85)):
    """spread and flex of finger f so its tip lands on target"""
    w=head("wrist."+sd); d=head("finger3-1."+sd)-w; a=(head("finger2-1."+sd)-head("finger5-1."+sd)).normalized()
    n=d.cross(a).normalized(); sign=-1 if sd=="R" else 1
    nm=["finger%d-%d.%s"%(f,j,sd) for j in(1,2,3)]
    h0=head(nm[0]); seg=[tail(x)-head(x) for x in nm]; best=None
    def tip(s0,g1,g2):
        R0=Matrix.Rotation(math.radians(s0),3,n); sg=[R0@q for q in seg]; ang=(g1*bend[0],g2*bend[1],g2*bend[2]); p=h0.copy()
        ax=sg[0].cross(n).normalized(); acc=0
        for q,x in zip(sg,ang):
            acc+=x; p=p+Matrix.Rotation(math.radians(acc*sign),3,ax)@q
        return p
    rng=[(sp[0],sp[1],7),(fl[0],fl[1],8),(0,80,8)]
    c=[0,30,30]; span=[sp[1]-sp[0],fl[1]-fl[0],80]
    for it in range(7):
        cand=[]
        for i in range(-4,5):
            for j in range(-4,5):
                for k in range(-4,5):
                    v=[c[0]+i*span[0]/8,c[1]+j*span[1]/8,c[2]+k*span[2]/8]
                    v[0]=min(max(v[0],sp[0]),sp[1]); v[1]=min(max(v[1],fl[0]),fl[1]); v[2]=min(max(v[2],0),80)
                    cand.append(((tip(*v)-target).length+1e-5*(abs(v[0])+abs(v[1]-v[2])),v))
        best=min(cand,key=lambda q:q[0]); c=best[1]; span=[q*.45 for q in span]
    curl(sd,f,(c[1]*bend[0],c[2]*bend[1],c[2]*bend[2]),c[0])
    print("finger",f,"miss %.4f"%best[0],[round(q) for q in c],"tip",project(tail(nm[2])))
CR=cam_matrix().to_3x3()@Matrix.Rotation(math.radians(PHONE_ROLL),3,'Z'); CO=cam_matrix().translation
def ray(px,py): return (cam_matrix().to_3x3()@V(((px-W/2)/F,-(py-H_/2)/F,-1)))
PHC=CO+ray(*PHONE_C)*PHONE_D; PHN=CR@V((0,0,1))   # center, normal toward the mirror
def on_phone(px,py,off):
    d=ray(px,py); return CO+d*(((PHC+PHN*(PHONE_T/2+off)-CO).dot(PHN))/d.dot(PHN))
def thumb(sd,target,bow):
    nm=["finger1-%d.%s"%(j,sd) for j in(1,2,3)]; h0=head(nm[0]); L=[(tail(x)-head(x)).length for x in nm]
    dist=min((target-h0).length,sum(L)*.995); lo,hi=0,1.5
    def pts(b):
        p=[V((0,0))]; a=0
        for i,l in enumerate(L): p.append(p[-1]+l*V((math.cos(a),math.sin(a)))); a-=b*(1 if i==0 else .9)
        return p
    for _ in range(40):
        m=(lo+hi)/2
        if pts(m)[-1].length>dist: lo=m
        else: hi=m
    p=pts(lo); e=p[-1].normalized(); u=(target-h0).normalized(); w=(V(bow)-u*V(bow).dot(u)).normalized()
    q=[h0+u*(r.x*e.x+r.y*e.y)+w*(-r.x*e.y+r.y*e.x) for r in p]
    for i,x in enumerate(nm):
        c=(tail(x)-head(x)).normalized(); g=(q[i+1]-q[i]).normalized(); set_rot(x,c.rotation_difference(g).to_matrix())
    print("thumb miss",(tail(nm[2])-target).length,"bend",math.degrees(lo),project(tail(nm[2])))
for f,px_,dy,kw in TIPS:
    if f==1: thumb("R",on_phone(px_[0],px_[1],dy),THUMB_BOW)
    else: solve("R",f,on_phone(px_[0],px_[1],dy),**kw)
PHM=Matrix.Translation(PHC)@CR.to_4x4()

J={b.name:[list(rig.matrix_world@b.head),list(rig.matrix_world@b.tail)] for b in pb}
# ---- the posed mesh, without the base's helper cages
human=next(o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>10000)
dg=bpy.context.evaluated_depsgraph_get()
for m in human.modifiers:
    if m.type=='MASK': m.show_viewport=False; m.show_render=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
me=bpy.data.meshes.new_from_object(human.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(human.matrix_world)
names=[g.name for g in human.vertex_groups]
grp={}
for v in me.vertices:
    for g in v.groups:
        if g.weight>.5: grp.setdefault(names[g.group],set()).add(v.index)
bi=names.index("body"); armi={i for i,n in enumerate(names) if n.startswith(("lowerarm","wrist","finger","metacarpal"))}; sci=names.index("scalp")
keep=[v.index for v in me.vertices if any(g.group==bi and g.weight>.5 for g in v.groups)]; at_={v:i for i,v in enumerate(keep)}
w=lambda v,s: sum(g.weight for g in me.vertices[v].groups if g.group in s)
quads=[[at_[i] for i in p.vertices] for p in me.polygons if all(i in at_ for i in p.vertices)]
assert all(len(q)==4 for q in quads)
np.savez_compressed(WD+"/body.npz", co=np.array([me.vertices[v].co[:] for v in keep],dtype=np.float32), quads=np.array(quads,dtype=np.int32),
    arm=np.array([w(v,armi)>.5 for v in keep]), scalp=np.array([w(v,{sci})>.5 for v in keep]), joints=np.array(json.dumps(J)), phone=np.array([v for r in PHM for v in r]))
print("body", len(keep), "verts", len(quads), "quads")
