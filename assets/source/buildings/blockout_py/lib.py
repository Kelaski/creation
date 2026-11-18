# Blockout builder: everything is given in GODOT world coordinates (x east, y up, z north),
# minus the building origin O. Each collision piece is a convex hull object "<Name>-convcol"
# (visible too); boards etc. are visual-only meshes.
import bpy, bmesh, math
from mathutils import Vector

ROOT = "~/Documents/creation/"
S = {"O": (0.0, 0.0, 0.0), "count": {}, "coll": None, "mats": {}}

COLORS = {
    "wall": (0.80, 0.74, 0.62), "wall2": (0.62, 0.70, 0.78), "wall3": (0.78, 0.55, 0.45),
    "wall4": (0.70, 0.78, 0.55), "wall5": (0.82, 0.70, 0.80), "wall6": (0.85, 0.80, 0.50),
    "inner": (0.88, 0.86, 0.80), "floor": (0.55, 0.55, 0.55), "roof": (0.35, 0.33, 0.33),
    "ramp": (0.95, 0.60, 0.15), "rubble": (0.50, 0.42, 0.36), "boards": (0.45, 0.30, 0.16),
    "awning": (0.75, 0.20, 0.20), "dome": (0.45, 0.60, 0.75), "yard": (0.60, 0.60, 0.65),
}


def start(origin):
    bpy.ops.wm.read_homefile(use_empty=True)
    S["O"] = origin
    S["count"] = {}
    S["mats"] = {}
    S["coll"] = bpy.context.scene.collection


def mat(key):
    if key in S["mats"]:
        return S["mats"][key]
    m = bpy.data.materials.new("bk_" + key)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = COLORS.get(key, (0.7, 0.7, 0.7))
    bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    S["mats"][key] = m
    return m


def g2b(p):
    ox, oy, oz = S["O"]
    return Vector((p[0] - ox, -(p[2] - oz), p[1] - oy))


def _name(base):
    i = S["count"].get(base, 0)
    S["count"][base] = i + 1
    return "%s_%d" % (base, i) if i else base


def hull(base, pts, mkey, collide=True):
    name = _name(base)
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(g2b(p))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mkey))
    ob = bpy.data.objects.new(name + ("-convcol" if collide else ""), me)
    S["coll"].objects.link(ob)
    return ob


def box(base, x0, x1, y0, y1, z0, z1, mkey, collide=True):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
        return None
    pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return hull(base, pts, mkey, collide)


def rect_minus(a0, a1, b0, b1, holes):
    """Rectangle [a0,a1]x[b0,b1] minus hole rects (ha0,ha1,hb0,hb1): list of solid rects,
    merged into vertical runs per a-interval, then equal runs merged across a."""
    hs = []
    for h in holes:
        c = (max(a0, h[0]), min(a1, h[1]), max(b0, h[2]), min(b1, h[3]))
        if c[1] - c[0] > 1e-4 and c[3] - c[2] > 1e-4:
            hs.append(c)
    xs = sorted(set([a0, a1] + [h[0] for h in hs] + [h[1] for h in hs]))
    ys = sorted(set([b0, b1] + [h[2] for h in hs] + [h[3] for h in hs]))
    cols = []
    for i in range(len(xs) - 1):
        xm = (xs[i] + xs[i + 1]) * 0.5
        runs = []
        cur = None
        for j in range(len(ys) - 1):
            ym = (ys[j] + ys[j + 1]) * 0.5
            solid = not any(h[0] < xm < h[1] and h[2] < ym < h[3] for h in hs)
            if solid:
                cur = [ys[j], ys[j + 1]] if cur is None else [cur[0], ys[j + 1]]
            elif cur is not None:
                runs.append(tuple(cur))
                cur = None
        if cur is not None:
            runs.append(tuple(cur))
        cols.append((xs[i], xs[i + 1], runs))
    out = []
    k = 0
    while k < len(cols):
        x0, x1, runs = cols[k]
        while k + 1 < len(cols) and cols[k + 1][2] == runs:
            x1 = cols[k + 1][1]
            k += 1
        for r in runs:
            out.append((x0, x1, r[0], r[1]))
        k += 1
    return out


def slab(base, x0, x1, z0, z1, ytop, holes=(), mkey="floor", t=0.3):
    for (a0, a1, b0, b1) in rect_minus(x0, x1, z0, z1, holes):
        box(base, a0, a1, ytop - t, ytop, b0, b1, mkey)


def wall_x(base, z0, z1, x0, x1, y0, y1, openings=(), mkey="wall"):
    """Wall running along x (thickness z0..z1); openings (xa, xb, ya, yb)."""
    for (a0, a1, b0, b1) in rect_minus(x0, x1, y0, y1, openings):
        box(base, a0, a1, b0, b1, z0, z1, mkey)


def wall_z(base, x0, x1, z0, z1, y0, y1, openings=(), mkey="wall"):
    """Wall running along z (thickness x0..x1); openings (za, zb, ya, yb)."""
    for (a0, a1, b0, b1) in rect_minus(z0, z1, y0, y1, openings):
        box(base, x0, x1, b0, b1, a0, a1, mkey)


def boards_x(z_face, xa, xb, ya, yb, out):
    """Planks over a boarded window in a wall along x; out = +1/-1 the side they sit on."""
    z = z_face + out * 0.04
    box("Boards", xa - 0.1, xb + 0.1, ya, yb, min(z, z + out * 0.06), max(z, z + out * 0.06), "boards", collide=False)


def boards_z(x_face, za, zb, ya, yb, out):
    x = x_face + out * 0.04
    box("Boards", min(x, x + out * 0.06), max(x, x + out * 0.06), ya, yb, za - 0.1, zb + 0.1, "boards", collide=False)


def ramp(base, axis, l0, l1, s0, s1, y0, y1, mkey="ramp"):
    """Walkable wedge: runs along axis ('x' or 'z') from s0 (height y0) to s1 (height y1);
    lane l0..l1 across. Named Floor* (L_FLOOR)."""
    pts = []
    for l in (l0, l1):
        for (s, y) in ((s0, y0), (s1, y0), (s1, y1)):
            pts.append((s, y, l) if axis == "x" else (l, y, s))
    return hull(base, pts, mkey)


def cyl_pts(cx, cz, r, y0, y1, sides=24):
    pts = []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        for y in (y0, y1):
            pts.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    return pts


def dome_pts(cx, cz, r, y0, sides=24, rings=8):
    pts = []
    for k in range(rings + 1):
        phi = (math.pi / 2) * k / rings
        rr = r * math.cos(phi)
        y = y0 + r * math.sin(phi)
        for i in range(sides):
            a = 2 * math.pi * i / sides
            pts.append((cx + rr * math.cos(a), y, cz + rr * math.sin(a)))
    return pts


def empty(name, p, yaw_deg=0.0):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.5
    ob.location = g2b(p)
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    S["coll"].objects.link(ob)
    return ob


def finish(name):
    blend = ROOT + "assets/source/buildings/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    import os
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")  # no .blend1 backup beside the source
    import logging
    logging.disable(logging.WARNING)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/buildings/%s.glb" % name, export_format="GLB",
                              use_selection=False, export_yup=True, export_apply=True)
    cols = [o for o in bpy.data.objects if o.name.endswith("-convcol")]
    print("%s: %d collision bodies, %d objects" % (name, len(cols), len(bpy.data.objects)))
