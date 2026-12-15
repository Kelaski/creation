import bpy, bmesh, math, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
G = lambda p: Vector((p[0], -p[2], p[1]))     # game (x right, y up, z back) -> Blender
def sphere(bm, c, r, sc=(1,1,1)):
    m = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    c = G(c)
    for v in m["verts"]:
        v.co = Vector((v.co.x*r*sc[0], v.co.y*r*sc[2], v.co.z*r*sc[1])) + c
def chain(bm, pts, n=10):   # pts: [(x,y,z,r)]: a swept rounded rod
    for a, b in zip(pts, pts[1:]):
        for i in range(n+1):
            t = i/n
            sphere(bm, [a[k]+(b[k]-a[k])*t for k in range(3)], a[3]+(b[3]-a[3])*t)
def pol(deg, r, y): return (r*math.sin(math.radians(deg)), y, r*math.cos(math.radians(deg)))
def arc(a0, a1, r0, r1, y0, y1, s0, s1, n=7):
    return [(*pol(a0+(a1-a0)*i/n, r0+(r1-r0)*i/n, y0+(y1-y0)*i/n), s0+(s1-s0)*i/n) for i in range(n+1)]
def blob(name, fill, mat, voxel=0.0022, smooth=10):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); fill(bm); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=voxel; m.use_smooth_shade=True
    s = ob.modifiers.new("s","SMOOTH"); s.factor=0.5; s.iterations=smooth
    me.materials.append(mat)
    return ob
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c,1); b.inputs["Roughness"].default_value = 1.0
    return m
MAIN, DARK, PATCH = mat("Main",(0.05,0.2,0.7)), mat("Dark",(0.10,0.075,0.055)), mat("Patch",(0.32,0.17,0.07))
R = 0.021                     # radius of what it grips
WR = (0.030, -0.030, 0.058)   # the wrist
def palm(bm, fat=1.0):
    for y in (0.028, 0.010, -0.010, -0.028):
        chain(bm, arc(15, 100, R+0.019, R+0.019, y*0.9, y, 0.018*fat, 0.016*fat))
    chain(bm, [(0.022,-0.004,0.030,0.027*fat), (*WR, 0.024*fat)])
def thumb(bm, r=0.0135):
    k = (R+0.019)/0.040; up = 0.006 if R < 0.015 else 0.0
    chain(bm, [(0.012*k,0.010,0.036*k,0.019), (-0.010*k,0.026+up,0.032*k,r*1.1), (-0.028*k,0.033+up,0.012*k,r), (-0.031*k,0.034+up,-0.012*k,r*0.95)])
def mitten(bm):
    palm(bm); thumb(bm, 0.0145)
    for k in range(9):
        y = -0.031 + 0.0072*k
        chain(bm, arc(95, 265, R+0.017, R+0.012, y, y, 0.0155, 0.0135))
def three(bm, r=0.0148):
    palm(bm); thumb(bm)
    for y in (0.029, 0.0, -0.029):
        chain(bm, arc(95, 270, R+0.0175, R+0.0115, y, y*0.95, r, r*0.88))
def cuff(r, w, d, bm):      # a rolled ring round the wrist, along its direction
    a = Vector((0.022,-0.004,0.030)); ax = (Vector(WR)-a).normalized(); c = Vector(WR)+ax*d
    u = ax.cross(Vector((0,1,0))).normalized(); v = ax.cross(u)
    ring = [c+(u*math.cos(t)+v*math.sin(t))*r for t in [math.tau*i/20 for i in range(21)]]
    chain(bm, [(*p, w) for p in ring], 3)
def stump(bm, d=0.022, r=0.023):
    a = Vector((0.022,-0.004,0.030)); ax = (Vector(WR)-a).normalized(); e = Vector(WR)+ax*d
    chain(bm, [(*WR, r), (*e, r)])
def strap(bm):
    for k in range(19):
        y = -0.036+0.004*k
        chain(bm, arc(48, 76, R+0.0335, R+0.0335, y, y, 0.0045, 0.0045, 3), 4)
def knuckles(bm):
    for y in (0.029, 0.0, -0.029):
        sphere(bm, pol(112, R+0.029, y), 0.0105, (1,1.05,1))
OPT = {
 "A": [("hand", mitten, MAIN), ],
 "B": [("hand", lambda b:(three(b,0.0155), stump(b,0.006)), MAIN), ("cuff", lambda b: cuff(0.021,0.0085,0.014,b), MAIN)],
 "C": [("hand", lambda b:(three(b), stump(b,0.016)), MAIN), ("cuff", lambda b: (cuff(0.0215,0.0062,0.010,b), cuff(0.0225,0.0062,0.020,b)), DARK), ("strap", strap, DARK), ("kn", knuckles, PATCH)],
}
dg = None
for side, sx, R in (("R",1,0.021),("L",-1,0.021),("RF",1,0.007),("LF",-1,0.007)):
    for o, parts in OPT.items():
        bm = bmesh.new(); me = bpy.data.meshes.new("Hand%s_%s"%(o,side)); mats=[]
        for n, f, m in parts:
            ob = blob(n, f, m); bpy.context.view_layer.update()
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); t = bpy.data.meshes.new_from_object(ev)
            k = len(bm.faces); bm.from_mesh(t); bm.faces.ensure_lookup_table()
            if m not in mats: mats.append(m)
            for fc in bm.faces[k:]: fc.material_index = mats.index(m); fc.smooth=True
            bpy.data.objects.remove(ob)
        if sx < 0:
            for v in bm.verts: v.co.x *= -1
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        for v in bm.verts: v.co *= 0.74
        bm.to_mesh(me); bm.free()
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob)
        print(me.name, len(me.polygons), [round(x,3) for x in ob.dimensions])
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True)
