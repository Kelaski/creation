import bpy, bmesh, math, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
G = lambda p: Vector((p[0], -p[2], p[1]))     # game (x right, y up, z back) -> Blender
_b = bmesh.new(); bmesh.ops.create_icosphere(_b, subdivisions=3, radius=1.0)
UV = [v.co.copy() for v in _b.verts]; UF = [[v.index for v in f.verts] for f in _b.faces]; _b.free()
def sphere(acc, c, r, sc=(1,1,1)):   # acc: (points, faces), joined into one mesh by blob
    c = G(c); k = len(acc[0])
    acc[0].extend((p.x*r*sc[0]+c.x, p.y*r*sc[2]+c.y, p.z*r*sc[1]+c.z) for p in UV)
    acc[1].extend([i+k for i in f] for f in UF)
def chain(bm, pts, n=12):   # pts: [(x,y,z,r)]: a swept rounded rod
    for a, b in zip(pts, pts[1:]):
        for i in range(n+1):
            t = i/n
            sphere(bm, [a[k]+(b[k]-a[k])*t for k in range(3)], a[3]+(b[3]-a[3])*t)
def pol(deg, r, y): return (r*math.sin(math.radians(deg)), y, r*math.cos(math.radians(deg)))
def arc(a0, a1, r0, r1, y0, y1, s0, s1, n=7):
    return [(*pol(a0+(a1-a0)*i/n, r0+(r1-r0)*i/n, y0+(y1-y0)*i/n), s0+(s1-s0)*i/n) for i in range(n+1)]
def blob(name, fill, mat, voxel=0.0016, smooth=8):
    me = bpy.data.meshes.new(name); acc = ([], []); fill(acc); me.from_pydata(acc[0], [], acc[1])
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
WR = (0.026, -0.030, 0.056)   # the wrist
PALM = (0.018, -0.004, 0.026)
def palm(bm):
    for k in range(7):
        y = -0.023 + 0.0077*k
        chain(bm, arc(20, 100, R+0.0125, R+0.0125, y*0.85, y, 0.0125, 0.0115))
    chain(bm, [(*PALM, 0.0185), (*WR, 0.0150)])
def thumb(bm, r=0.0098):
    k = (R+0.0125)/0.0335; up = 0.004 if R < 0.015 else 0.0
    chain(bm, [(0.012*k,0.008,0.030*k,0.0135), (-0.010*k,0.021+up,0.028*k,r*1.12), (-0.025*k,0.027+up,0.010*k,r), (-0.027*k,0.028+up,-0.010*k,r*0.92)])
def mitten(bm):
    palm(bm); thumb(bm, 0.0105)
    for k in range(9):
        y = -0.024 + 0.0058*k
        chain(bm, arc(95, 268, R+0.0118, R+0.0088, y, y, 0.0108, 0.0092))
def three(bm, r=0.0106):
    palm(bm); thumb(bm)
    for y in (0.0215, 0.0, -0.0215):
        chain(bm, arc(95, 272, R+0.0122, R+0.0085, y, y*0.95, r, r*0.86))
def axis():
    a = Vector(PALM); return (Vector(WR)-a).normalized()
def cuff(r, w, d, bm):      # a rolled ring round the wrist, along its direction
    ax = axis(); c = Vector(WR)+ax*d
    u = ax.cross(Vector((0,1,0))).normalized(); v = ax.cross(u)
    ring = [c+(u*math.cos(t)+v*math.sin(t))*r for t in [math.tau*i/24 for i in range(25)]]
    chain(bm, [(*p, w) for p in ring], 4)
def stump(bm, d=0.022, r=0.0145):
    chain(bm, [(*WR, r), (*(Vector(WR)+axis()*d), r)])
def strap(bm):
    for k in range(19):
        y = -0.027+0.003*k
        chain(bm, arc(50, 74, R+0.0225, R+0.0225, y, y, 0.0035, 0.0035, 3), 4)
def knuckles(bm):
    for y in (0.0215, 0.0, -0.0215):
        sphere(bm, pol(112, R+0.0200, y), 0.0072, (1,1.1,1))
OPT = {
 "A": [("hand", mitten, MAIN), ],
 "B": [("hand", lambda b:(three(b,0.0110), stump(b,0.006)), MAIN), ("cuff", lambda b: cuff(0.0130,0.0052,0.012,b), MAIN)],
 "C": [("hand", lambda b:(three(b), stump(b,0.016)), MAIN), ("cuff", lambda b: (cuff(0.0135,0.0040,0.008,b), cuff(0.0140,0.0040,0.015,b)), DARK), ("strap", strap, DARK), ("kn", knuckles, PATCH)],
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
