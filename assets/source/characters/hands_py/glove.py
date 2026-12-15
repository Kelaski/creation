"""Your first-person hands: the slim scrapyard work glove (docs/decisions/2026-12-15-animation-redo.md).

  blender -b --factory-startup --python-exit-code 1 --python glove.py -- <checkout root> [out.glb] [out.blend]

Writes assets/models/hands/glove.glb: Glove_R and Glove_L, each one mesh with two surfaces (Skin: your
color times the painted shade; Leather: painted) and two blend shapes: "fist" closes the grip from a
gun's handle to a thin knob, "open" lets go. It is shaped open, where no finger touches the thumb, and closed from there. Axes as in the game: the origin is the middle of what the
hand holds, +y the thumb's side along it, the palm toward +x +z (the right hand; -x +z the left), the
wrist toward +z, down and out. ViewHands turns it.
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index("--") + 1:]
ROOT = args[0].replace("\\", "/").rstrip("/") + "/"
OUT = args[1] if len(args) > 1 else ROOT + "assets/models/hands/glove.glb"
exec(open(ROOT + "assets/source/buildings/blockout_py/lib.py", encoding="utf-8").read())
bpy.ops.wm.read_factory_settings(use_empty=True)

SCALE = 0.74           # the sketch's units to meters
GRIP, FIST = 0.021, 0.007   # radius held, sketch units: a gun's handle, a knob
FINGERS = (0.0215, 0.0, -0.0215)
WR = Vector((0.026, -0.030, 0.056))    # the wrist
PALM = Vector((0.018, -0.004, 0.026))
AXIS = (WR - PALM).normalized()        # down the sleeve
MOUTH = WR + AXIS * 0.026              # the glove's open end

# ---- the hand's lines, for a held radius: what the shapes are swept along and posed by

def pol(deg, r, y):
    a = math.radians(deg)
    return Vector((r * math.sin(a), y, r * math.cos(a)))

def arc(a0, a1, r0, r1, y0, y1, n=14):
    return [pol(a0 + (a1 - a0) * i / n, r0 + (r1 - r0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]

def finger(R, y, let_go):
    pts = arc(95, 272, R + 0.0122, R + 0.0085, y, y * 0.95)
    if not let_go:
        return pts
    out = [pts[0]]     # the same finger, each joint bent less
    head = 0.0
    for a, b in zip(pts, pts[1:]):
        d = b - a
        out.append(out[-1] + Matrix.Rotation(-head, 3, "Y") @ d)
        head += math.radians(177 / 14) * 0.5
    return out

def thumb(R, let_go):
    k = (R + 0.0125) / 0.0335
    up = 0.004 if R < 0.015 else 0.0
    out = [Vector((0.012 * k, 0.008, 0.030 * k)), Vector((-0.010 * k, 0.021 + up, 0.028 * k)),
           Vector((-0.025 * k, 0.027 + up, 0.010 * k)), Vector((-0.027 * k, 0.028 + up, -0.010 * k))]
    if let_go:
        out[2] += Vector((-0.004, 0.006, 0.004)); out[3] += Vector((-0.010, 0.013, 0.004))
    return out

def lines(R, let_go=False):
    """Every line of the hand, same count and order for every pose."""
    out = [finger(R, y, let_go) for y in FINGERS]
    out += [arc(20, 100, R + 0.0125, R + 0.0125, y * 0.85, y, 8) for y in (-0.023, -0.0077, 0.0077, 0.023)]
    out += [thumb(R, let_go), [PALM, WR, MOUTH]]
    return out

# ---- swept shapes, blended into one skin

_b = bmesh.new(); bmesh.ops.create_icosphere(_b, subdivisions=3, radius=1.0)
BALL = [v.co.copy() for v in _b.verts]; BALL_F = [[v.index for v in f.verts] for f in _b.faces]; _b.free()

def ball(acc, c, r, sc=(1, 1, 1), turn=None):
    k = len(acc[0])
    for p in BALL:
        q = Vector((p.x * r * sc[0], p.y * r * sc[1], p.z * r * sc[2]))
        acc[0].append((turn @ q if turn else q) + c)
    acc[1].extend([i + k for i in f] for f in BALL_F)

def sweep(acc, pts, radii, step=0.0015):
    for (a, ra), (b, rb) in zip(zip(pts, radii), list(zip(pts, radii))[1:]):
        n = max(1, math.ceil((b - a).length / step))
        for i in range(n + 1):
            ball(acc, a.lerp(b, i / n), ra + (rb - ra) * i / n)

def ease(r0, r1, n):
    return [r0 + (r1 - r0) * i / (n - 1) for i in range(n)]

def solid(name, fill, voxel, smooth, tris, cuts=()):
    acc = ([], []); fill(acc)
    me = bpy.data.meshes.new(name); me.from_pydata(acc[0], [], acc[1])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel
    m = ob.modifiers.new("smooth", "SMOOTH"); m.factor = 0.5; m.iterations = smooth
    for cut in cuts:
        m = ob.modifiers.new("hollow", "BOOLEAN"); m.object = cut; m.operation = "DIFFERENCE"; m.solver = "EXACT"
    m = ob.modifiers.new("fewer", "DECIMATE")
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    m.ratio = 1.0
    bpy.context.view_layer.update()
    full = sum(len(p.vertices) - 2 for p in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().polygons)
    m.ratio = min(1.0, tris / full)
    bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    return out

def skin(acc):
    L = lines(GRIP, True)
    for f in L[:3]:
        r = ease(0.0106, 0.0094, len(f))
        for i in (5, 9): r[i] += 0.0006        # the joints, a little fuller
        sweep(acc, f, r)
    for k in range(7):
        y = -0.023 + 0.0077 * k
        sweep(acc, arc(20, 100, GRIP + 0.0125, GRIP + 0.0125, y * 0.85, y, 8), ease(0.0125, 0.0115, 9))
    sweep(acc, L[7], [0.0135, 0.0110, 0.0098, 0.0090])
    sweep(acc, [PALM, WR, MOUTH - AXIS * 0.004], [0.0185, 0.0150, 0.0150])

def cuff(acc):      # two rolls of worn leather, the last one round the rim of the sleeve
    u = AXIS.cross(Vector((0, 1, 0))).normalized(); v = AXIS.cross(u)
    for d, r, w in ((-0.0095, 0.0158, 0.0033), (-0.0025, 0.0150, 0.0040)):
        ring = [MOUTH + AXIS * d + (u * math.cos(t) + v * math.sin(t)) * r for t in [math.tau * i / 48 for i in range(49)]]
        sweep(acc, ring, [w] * 49)

def on_skin(c, out):    # where a line from far out along `out` back to `c` meets the glove
    out = out.normalized()
    hit = SKIN.ray_cast(c + out * 0.06, -out, 0.07)[0]
    return hit if hit is not None else c + out * 0.0125

def across(deg, phi):   # the back of the hand, `deg` round the grip, `phi` from its middle over either edge
    c = pol(deg, GRIP + 0.0125, 0.0); radial = pol(deg, 1.0, 0.0)
    a = math.radians(phi); y = max(-0.023, min(0.023, 0.030 * math.sin(a) / max(0.35, math.cos(a)) if abs(phi) < 60 else math.copysign(0.023, phi)))
    return on_skin(c + Vector((0, y, 0)), radial * math.cos(a if abs(phi) > 45 else 0.0) + Vector((0, math.sin(a) if abs(phi) > 45 else 0.0, 0)))

def strap(acc):     # across the back of the hand and over both edges
    for deg in [49 + 1.5 * i for i in range(15)]:
        sweep(acc, [across(deg, phi) for phi in range(-105, 106, 5)], [0.0019] * 43)

def pads(acc):      # one on each knuckle
    for y in FINGERS:
        for i in range(9):
            for j in range(9):
                u, v = i / 4 - 1, j / 4 - 1
                if u ** 4 + v ** 4 > 1.15:
                    continue
                deg = 110 + 10 * u; yy = y + 0.0062 * v
                ball(acc, on_skin(pol(deg, GRIP + 0.006, yy), pol(deg, 1.0, 0.0)), 0.0030 - 0.0008 * max(abs(u), abs(v)) ** 2)

def stitches(acc):  # thread along both edges of the strap
    for deg in (50.5, 68.5):
        for phi in range(-40, 41, 10):
            q = across(deg, phi)
            ball(acc, q + pol(deg, 0.0017, 0.0), 0.0009, (1.0, 2.0, 1.0))

# ---- poses: each point follows the nearest lines

def pose_map(points, frm, to):
    segs = []
    for la, lb in zip(frm, to):
        for i in range(len(la) - 1):
            a0, a1, b0, b1 = la[i], la[i + 1], lb[i], lb[i + 1]
            segs.append((a0, a1, b0, b1, (a1 - a0).rotation_difference(b1 - b0).to_matrix()))
    out = []
    for p in points:
        total, acc = 0.0, Vector()
        near = []
        for a0, a1, b0, b1, rot in segs:
            d = a1 - a0
            t = max(0.0, min(1.0, (p - a0).dot(d) / d.length_squared))
            c = a0 + d * t
            near.append(((p - c).length, b0 + (b1 - b0) * t + rot @ (p - c)))
        least = min(n[0] for n in near)
        for dist, q in near:
            w = math.exp(-((dist - least) / 0.0022) ** 2)
            total += w; acc += q * w
        out.append(acc / total)
    return out

# ---- paint

def mix(a, b, t):
    t = max(0.0, min(1.0, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))

LEATHER, LEATHER_DK, SCUFF, TAN, THREAD = (0.13, 0.075, 0.042), (0.055, 0.032, 0.02), (0.30, 0.20, 0.125), (0.36, 0.20, 0.095), (0.62, 0.52, 0.36)

def n3(p, f): return noise.noise(p * f)      # -1..1

def paint(kind, p, nrm, occ):
    if kind == "skin":
        depth = (p - MOUTH).dot(AXIS)
        off = ((p - MOUTH) - AXIS * depth).length
        if depth > -0.024 and off < 0.0122 and (nrm.dot(p - MOUTH - AXIS * depth) < 0 or nrm.dot(AXIS) > 0.8 and depth < -0.006):
            v = 0.10 + 0.25 * max(0.0, 1.0 + depth / 0.020)     # inside the sleeve
            return (v, v, v)
        v = 1.0 - 0.42 * occ
        tip = max(0.0, 1.0 - min((p - f[-1]).length for f in lines(GRIP, True)[:3]) / 0.018)
        dirt = tip * 0.5 + max(0.0, n3(p, 95) - 0.18) * 0.9     # grime on the fingertips and in patches
        v *= 1.0 - 0.40 * min(1.0, dirt)
        g = min(1.0, dirt) * 0.10
        return (v + g * 0.5, v + g * 0.35, v * (1.0 - g))
    if kind == "thread":
        return mix(THREAD, LEATHER, 0.35 + 0.5 * n3(p, 300))
    base = TAN if kind == "pad" else LEATHER
    c = mix(base, LEATHER_DK, occ * 0.9 + 0.25 * max(0.0, n3(p, 70)))
    worn = n3(p, 160) * 0.7 + n3(p, 420) * 0.4 + (0.20 if kind == "pad" else 0.02)
    return mix(c, SCUFF if kind != "pad" else (0.50, 0.34, 0.20), (worn - 0.22) * 4.0) if worn > 0.22 else c

# ---- build

def drill(r0, r1, d0, d1):     # a cylinder down the sleeve, from d0 to d1 past its mouth
    me = bpy.data.meshes.new("cut"); cb = bmesh.new()
    bmesh.ops.create_cone(cb, cap_ends=True, segments=48, radius1=r0, radius2=r1, depth=d1 - d0)
    q = Vector((0, 0, 1)).rotation_difference(AXIS).to_matrix().to_4x4()
    bmesh.ops.transform(cb, matrix=Matrix.Translation(MOUTH + AXIS * (d0 + d1) / 2) @ q, verts=cb.verts)
    cb.to_mesh(me); cb.free()
    ob = bpy.data.objects.new("cut", me); bpy.context.scene.collection.objects.link(ob)
    return ob

cutters = [drill(0.0112, 0.0122, -0.018, 0.012), drill(0.030, 0.030, -0.0020, 0.030)]
skin_me = solid("skin", skin, 0.0011, 9, 7000, cutters)
for c in cutters: bpy.data.objects.remove(c)
SKIN = BVHTree.FromPolygons([v.co.copy() for v in skin_me.vertices], [tuple(p.vertices) for p in skin_me.polygons])
PARTS = [("skin", skin_me, 0), ("cuff", solid("cuff", cuff, 0.0008, 5, 2400), 1), ("strap", solid("strap", strap, 0.0007, 5, 2000), 1),
         ("pad", solid("pads", pads, 0.0007, 5, 1500), 1), ("thread", solid("thread", stitches, 0.0004, 2, 900), 1)]

trees = {}
for kind, me, _ in PARTS:
    trees[kind] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

def occlusion(p, n):     # how closed in a spot is: short rays round its normal
    u = n.orthogonal().normalized(); w = n.cross(u); hit = 0.0
    for k in range(10):
        a = math.tau * k / 10; d = (n + (u * math.cos(a) + w * math.sin(a)) * 1.1).normalized()
        best = min((t.ray_cast(p + n * 0.0007, d, 0.016)[3] or 0.016) for t in trees.values())
        hit += 1.0 - best / 0.016
    return hit / 10

def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    c = m.node_tree.nodes.new("ShaderNodeVertexColor"); c.layer_name = "Col"
    m.node_tree.links.new(c.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    return m
MATS = [material("Skin"), material("Leather")]

pts, faces, mats, cols = [], [], [], []
for kind, me, mat in PARTS:
    k = len(pts)
    for v in me.vertices:
        pts.append(v.co.copy()); cols.append(paint(kind, v.co, v.normal, occlusion(v.co, v.normal)))
    for p in me.polygons:
        faces.append([i + k for i in p.vertices]); mats.append(mat)
made = lines(GRIP, True)
shapes = {"fist": pose_map(pts, made, lines(FIST)), "open": pts}
grip = pose_map(pts, made, lines(GRIP))

to_b = lambda p, side: Vector((p.x * side, -p.z, p.y)) * SCALE      # the game's axes -> Blender's
for name, side in (("Glove_R", 1), ("Glove_L", -1)):
    me = bpy.data.meshes.new(name)
    # (x, -z, y) is a pure turn, so the faces keep their way round; the mirrored hand flips them.
    me.from_pydata([to_b(p, side) for p in grip], [], [f if side > 0 else f[::-1] for f in faces])
    for m in MATS: me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols): ca.data[i].color = (*c, 1.0)
    me.color_attributes.active_color = ca
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.shape_key_add(name="Basis")
    for s, where in shapes.items():
        key = ob.shape_key_add(name=s)
        for i, p in enumerate(where): key.data[i].co = to_b(p, side)
    print(name, len(me.polygons), [round(x, 3) for x in ob.dimensions])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_apply=False, export_morph=True,
                          export_morph_normal=True, export_image_format="NONE", export_vertex_color="ACTIVE")
check_glb(OUT, names=["Glove_R", "Glove_L"])
if len(args) > 2:
    bpy.ops.wm.save_as_mainfile(filepath=args[2])
