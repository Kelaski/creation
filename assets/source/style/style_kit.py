# Shared style kit (docs/decisions/2026-12-08-style-kit.md; rules for people in docs/art/style-kit.md).
# One source every generator pulls from so the cartoony TF2 look stays the same everywhere:
#   palette   named swatches from palette.json (families: wall, masonry, trim, roof_ground, wood,
#             metal, neutral, accent, glow); use_palette() adds them to lib.py's COLORS / EMIT
#   bevels    one size per asset class, never over a quarter of a piece's thinnest side
#   shading   paint(ob): flat bk_* colors become vertex colors on vcol_flat (like detail.py
#             flatten_colors) and shade(ob) bakes the painted light into them: darker foot,
#             top-to-bottom falloff, darker creases and undersides, lighter convex edges
#   detail    Python helpers for repeated detail built from lib.py pieces (collision stays right):
#             spaced, column (roman / brutalist / modern), railing, window_frame, window_grid,
#             trim_band
# Run in Blender after lib.py (it uses hull, obox, tube, mat, COLORS, EMIT, S):
#   exec(open(ROOT + "assets/source/buildings/blockout_py/lib.py").read())
#   exec(open(ROOT + "assets/source/style/style_kit.py").read())
#   use_palette()
# The building, street and furniture generators load it through use_kit.py (their own namespace:
# lib.py has a column() of its own). The data and math parts run in plain Python (assets/source/style/test_style_kit.py); bpy is imported only where needed.
import json
import math
import os

KIT_DIR = os.path.join(globals().get("ROOT", os.path.expanduser("~/Documents/creation/")), "assets", "source", "style")


# --- palette ------------------------------------------------------------------------------------
def load_palette(path=None):
    with open(path or os.path.join(KIT_DIR, "palette.json")) as f:
        return json.load(f)["swatches"]


PALETTE = load_palette()
SWATCH = {k: tuple(v["color"]) for k, v in PALETTE.items()}
GLOW = {k for k, v in PALETTE.items() if v["family"] == "glow"}
# Default emission strength for glow swatches (lib.py's emat default is 3; the arcade marquee
# burnt out to white at 3, so the kit starts lower).
GLOW_STRENGTH = 2.0
MIN_TRIM_CONTRAST = 0.15  # luminance gap between a wall and its trim
PALETTE_TOL = 0.025  # per channel, for on_palette


def swatch(name):
    if name not in SWATCH:
        raise KeyError("style kit: no swatch %r (see assets/source/style/palette.json)" % name)
    return SWATCH[name]


def family(name):
    return PALETTE[name]["family"]


def trim_for(name):
    """The default trim swatch for a wall or masonry color (contrast rule)."""
    return PALETTE[name].get("trim", "trim_charcoal")


def luminance(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    return abs(luminance(a) - luminance(b))


def on_palette(c, tol=PALETTE_TOL, lo=0.45, hi=1.05):
    """True if c is a swatch times a gray shading factor in lo..hi (what shade() can make of it)."""
    for s in SWATCH.values():
        d = s[0] * s[0] + s[1] * s[1] + s[2] * s[2]
        if d < 1e-6:
            continue
        k = (c[0] * s[0] + c[1] * s[1] + c[2] * s[2]) / d
        if lo <= k <= hi and all(abs(c[i] - k * s[i]) <= tol for i in range(3)):
            return True
    return False


def use_palette():
    """Adds every swatch to lib.py's COLORS (glow swatches to EMIT), so mat(name) works for them.
    A swatch shares a name with an existing key only when the value is the same (checked by
    test_style_kit.py against lib.py; a generator's own COLORS.update may differ: it wins)."""
    g = globals()
    for k, c in SWATCH.items():
        if k in GLOW:
            g["EMIT"].setdefault(k, c)
            g["EMIT_STRENGTH"].setdefault(k, GLOW_STRENGTH)
        else:
            g["COLORS"].setdefault(k, c)


def roles(names):
    """{role: swatch name} -> {role: color}. A generator keeps its own role names (bun, car_red,
    tile) and says which swatch each one wears: COLORS.update(roles({"car_red": "red"})), and the
    same for EMIT. An unknown swatch name raises."""
    return {k: swatch(v) for k, v in names.items()}


# lib.py's own color keys (it stays free of the palette: the guns and the player build on it too).
LIB_ROLES = {
    "wall": "wall_cream", "wall2": "wall_sky", "wall3": "wall_terracotta", "wall4": "wall_sage",
    "wall5": "wall_mauve", "wall6": "wall_mustard", "inner": "plaster_white", "floor": "concrete",
    "ramp": "orange", "rubble": "stone_dk", "boards": "wood", "awning": "red", "dome": "sky",
    "yard": "steel_lt", "marble": "plaster_white", "panel": "patina",
    "panel2": "orange", "glass_bk": "sky", "peel": "mortar", "weeds": "leaf_lt",
    "dropping": "trim_white", "flag": "red", "dark": "rubber", "fabric": "plaster_white",
}


# --- bevels -------------------------------------------------------------------------------------
BEVEL = {
    "building": 0.03,     # walls, slabs, columns, cornices
    "prop": 0.012,        # street props, furniture, signs
    "character": 0.005,   # player and NPC parts
    "weapon": 0.006,      # gun bodies (weapons.py BEVEL)
    "weapon_cut": 0.0015, # carved-in gun details (weapons.py carve)
    "ability": 0.0008,    # ability model segments
}
BEVEL_SEGMENTS = 2
BEVEL_ANGLE = 30.0  # degrees: edges sharper than this get the bevel


def bevel_width(cls, dims):
    return min(BEVEL[cls], 0.25 * min(dims))


def add_bevel(ob, cls):
    """A bevel modifier sized for the asset class (applied on export: export_apply=True)."""
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = bevel_width(cls, ob.dimensions)
    m.segments = BEVEL_SEGMENTS
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(BEVEL_ANGLE)
    m.harden_normals = False
    return m


# --- painted shading ----------------------------------------------------------------------------
FOOT_H = 0.6         # meters of darkening up from the foot (ground contact)
FOOT_DARK = 0.72     # value right at the foot
TOP_GRAD_MIN = 0.90  # value at the bottom of the overall top-to-bottom falloff (1 at the top)
CREASE = 0.45        # darkening per unit of concavity
EDGE = 0.10          # lightening per unit of convexity (a painted edge highlight)
UNDER = 0.18         # darkening of faces turned fully down
SHADE_MIN, SHADE_MAX = 0.45, 1.05


def _smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def shade_value(foot_h, rel_h, concave, nz):
    """Gray multiplier for one face corner. foot_h: meters above the foot; rel_h: 0 at the
    object's bottom, 1 at its top; concave: -1 (sharp outer edge) .. 1 (deep crease); nz: the
    face normal's up component."""
    foot = FOOT_DARK + (1.0 - FOOT_DARK) * _smooth01(foot_h / FOOT_H)
    grad = TOP_GRAD_MIN + (1.0 - TOP_GRAD_MIN) * max(0.0, min(1.0, rel_h))
    cav = 1.0 - CREASE * max(concave, 0.0) + EDGE * max(-concave, 0.0)
    under = 1.0 - UNDER * max(-nz, 0.0)
    return max(SHADE_MIN, min(SHADE_MAX, foot * grad * cav * under))


def to_vertex_colors(ob):
    """The flat bk_* colors (glow aside) become vertex colors ("Col") on the shared vcol_flat
    material (res://assets/materials/buildings/vcol_flat.tres at import). Returns how many
    materials it merged. Same scheme as detail.py flatten_colors."""
    import bpy
    me = ob.data
    emit = set(globals().get("EMIT", {})) | GLOW
    flat = {}
    for i, m in enumerate(me.materials):
        if m is not None and m.name.startswith("bk_") and m.name[3:] not in emit:
            bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            flat[i] = tuple(bsdf.inputs["Base Color"].default_value)
    col = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = col
    if not flat:
        if me.materials.find("vcol_flat") < 0:
            for d in col.data:  # nothing flat: white, so shade() has something to multiply
                d.color = (1.0, 1.0, 1.0, 1.0)
        return 0
    vm = bpy.data.materials.get("vcol_flat") or bpy.data.materials.new("vcol_flat")
    vm.use_nodes = True
    nt = vm.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    vc = next((n for n in nt.nodes if n.type == "VERTEX_COLOR"), None) or nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    me.materials.append(vm)
    vi = len(me.materials) - 1
    white = (1.0, 1.0, 1.0, 1.0)
    for p in me.polygons:
        c = flat.get(p.material_index, white)
        for li in p.loop_indices:
            col.data[li].color = c
        if p.material_index in flat:
            p.material_index = vi
    used = sorted(set(p.material_index for p in me.polygons))
    keep = [me.materials[i] for i in used]
    remap = {old: new for new, old in enumerate(used)}
    idx = [remap[p.material_index] for p in me.polygons]
    me.materials.clear()
    for m in keep:
        me.materials.append(m)
    for p, i in zip(me.polygons, idx):
        p.material_index = i
    return len(flat)


def overlap_area(a, b):
    """Shared area of two 2D triangles (either winding)."""
    def ccw(t):
        c = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
        return list(t) if c >= 0 else [t[0], t[2], t[1]]
    poly, clip = ccw(a), ccw(b)
    for i in range(3):
        p, q = clip[i], clip[(i + 1) % 3]
        side = [(q[0] - p[0]) * (v[1] - p[1]) - (q[1] - p[1]) * (v[0] - p[0]) for v in poly]
        out = []
        for j in range(len(poly)):
            k = (j + 1) % len(poly)
            if side[j] >= 0:
                out.append(poly[j])
            if (side[j] >= 0) != (side[k] >= 0):
                t = side[j] / (side[j] - side[k])
                out.append(tuple(poly[j][m] + (poly[k][m] - poly[j][m]) * t for m in (0, 1)))
        poly = out
        if len(poly) < 3:
            return 0.0
    return abs(sum(poly[j][0] * poly[(j + 1) % len(poly)][1] - poly[(j + 1) % len(poly)][0] * poly[j][1] for j in range(len(poly)))) / 2


OVERLAP_PLANE = 0.006  # m: faces this close to one plane fight (zfight_check: 5 mm)
OVERLAP_AREA = 0.00005  # m^2 (zfight_check: 1 cm^2)
OVERLAP_CELL = 0.5


def overlapping_faces(ob):
    """Groups of painted (vcol_flat) faces that lie on each other: coplanar, facing the same way and
    overlapping. Returns lists of polygon indices."""
    from mathutils import Vector
    me, mw = ob.data, ob.matrix_world
    slot = me.materials.find("vcol_flat")
    if slot < 0:
        return []
    me.calc_loop_triangles()
    pts = [mw @ v.co for v in me.vertices]
    cells, tris = {}, []
    for t in me.loop_triangles:
        if t.material_index != slot:
            continue
        a, b, c = (pts[i] for i in t.vertices)
        n = (b - a).cross(c - a)
        if n.length < 1e-6:
            continue
        n.normalize()
        ax = max(range(3), key=lambda i: abs(n[i]))
        u, v = [i for i in range(3) if i != ax]
        flat = [(p[u], p[v]) for p in (a, b, c)]
        ti = len(tris)
        tris.append((t.polygon_index, n, n.dot(a), (a + b + c) / 3, flat, ax))
        lo = [int(math.floor(min(p[i] for p in (a, b, c)) / OVERLAP_CELL - 0.02)) for i in range(3)]
        hi = [int(math.floor(max(p[i] for p in (a, b, c)) / OVERLAP_CELL + 0.02)) for i in range(3)]
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    # Only cells the triangle's plane passes through.
                    mid = Vector(((x + 0.5) * OVERLAP_CELL, (y + 0.5) * OVERLAP_CELL, (z + 0.5) * OVERLAP_CELL))
                    if abs(n.dot(mid) - n.dot(a)) <= OVERLAP_CELL:
                        cells.setdefault((x, y, z, ax, n[ax] > 0), []).append(ti)
    root = {}

    def find(i):
        while root.get(i, i) != i:
            i = root[i]
        return i
    for ids in cells.values():
        for k, i in enumerate(ids):
            pi, ni, di, ci, fi, ax = tris[i]
            for j in ids[k + 1:]:
                pj, nj, dj, cj, fj, _ = tris[j]
                if pi == pj or abs(ni.dot(cj) - di) > OVERLAP_PLANE or abs(nj.dot(ci) - dj) > OVERLAP_PLANE:
                    continue
                if ni.dot(nj) < 0.999 or find(pi) == find(pj):
                    continue
                if overlap_area(fi, fj) / max(abs(ni[ax]), 1e-6) > OVERLAP_AREA:
                    root[find(pj)] = find(pi)
                    root.setdefault(find(pi), find(pi))
    groups = {}
    for i in root:
        groups.setdefault(find(i), set()).add(i)
    return [sorted(g) for g in groups.values() if len(g) > 1]


def shade(ob, ground_z=None, strength=1.0):
    """Bakes shade_value into the "Col" attribute (multiplies what is there; white if new).
    ground_z: the world height the foot darkening starts from (default: the object's lowest
    point). strength 0..1 eases the whole effect. Glow faces are left alone. Painted faces lying on
    each other share one even value: two different shades in one plane would flicker."""
    import bmesh
    me = ob.data
    col = me.color_attributes.get("Col")
    if col is None:
        col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        for d in col.data:
            d.color = (1.0, 1.0, 1.0, 1.0)
    me.color_attributes.active_color = col
    mw = ob.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    zs = [(mw @ v.co).z for v in bm.verts]
    if not zs:
        bm.free()
        return
    z0, z1 = min(zs), max(zs)
    g = z0 if ground_z is None else ground_z
    span = max(z1 - z0, 1e-4)
    # Concavity per vertex: how far its neighbors lie along its normal (positive = a crease).
    conc = []
    for v in bm.verts:
        n = v.normal
        s, k = 0.0, 0
        for e in v.link_edges:
            d = e.other_vert(v).co - v.co
            if d.length > 1e-6:
                s += n.dot(d.normalized())
                k += 1
        conc.append(s / k if k else 0.0)
    emit = set(globals().get("EMIT", {})) | GLOW
    glow_slots = {i for i, m in enumerate(me.materials) if m is not None and m.name.startswith("bk_") and m.name[3:] in emit}
    corner_n = [n.vector.copy() for n in me.corner_normals]
    vals = [1.0] * len(me.loops)
    for f in bm.faces:
        if f.material_index in glow_slots:
            continue
        for loop in f.loops:
            v = loop.vert
            # The shading normal, not the face's: a smooth curve's underside darkens smoothly.
            nz = (nm @ corner_n[loop.index]).normalized().z
            z = zs[v.index]
            vals[loop.index] = 1.0 + (shade_value(z - g, (z - z0) / span, conc[v.index], nz) - 1.0) * strength
    for group in overlapping_faces(ob):
        loops = [li for i in group for li in me.polygons[i].loop_indices]
        even = sum(vals[li] for li in loops) / len(loops)
        for li in loops:
            vals[li] = even
    for d, val in zip(col.data, vals):
        c = d.color
        d.color = (c[0] * val, c[1] * val, c[2] * val, c[3])
    bm.free()


def apply_modifiers(ob):
    """Bakes the modifier stack (bevels) into the mesh, so shade() sees the final corners."""
    import bpy
    if not ob.modifiers:
        return ob
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def join(objs, name):
    """Joins mesh objects into one named object (materials kept). Returns it."""
    import bpy
    objs = [o for o in objs if o is not None and o.type == "MESH"]
    if not objs:
        return None
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()
    ob = objs[0]
    ob.name = name
    ob.data.name = name
    return ob


def paint(ob, ground_z=None, strength=1.0):
    """to_vertex_colors then shade: the usual last step for a finished, joined mesh."""
    n = to_vertex_colors(ob)
    shade(ob, ground_z, strength)
    return n


# --- repeated detail ----------------------------------------------------------------------------
def spaced(a, b, step):
    """Evenly spaced positions from a to b, both ends included, gaps as close to step as fits.
    a, b: numbers or 3-tuples."""
    if isinstance(a, (int, float)):
        n = max(1, int(round(abs(b - a) / step)))
        return [a + (b - a) * i / n for i in range(n + 1)]
    d = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
    n = max(1, int(round(d / step)))
    return [tuple(a[j] + (b[j] - a[j]) * i / n for j in range(3)) for i in range(n + 1)]


def _ring(cx, cz, r, y, sides):
    return [(cx + r * math.cos(2 * math.pi * i / sides), y, cz + r * math.sin(2 * math.pi * i / sides)) for i in range(sides)]


FLUTES = 20
FLUTE_DEPTH = 0.07  # of the radius


def fluted_shaft(base, x, z, y0, y1, r0, r1, mkey, collide=True, flutes=FLUTES, rings=6):
    """A Roman shaft from y0 to y1 tapering r0 -> r1 (a slight swell a third up: entasis), with
    flutes cut as rounded grooves between sharp arrises. One closed, non-convex visual mesh; when
    collide, a separate invisible convex hull (<base>-convcolonly) is the body."""
    import bmesh
    prof = []  # (angle, radius factor) round one ring: per flute an arris then a U-shaped groove
    for i in range(flutes):
        a0 = 2 * math.pi * i / flutes
        da = 2 * math.pi / flutes
        prof.append((a0, 1.0))
        for k, f in ((0.2, 0.55), (0.35, 0.9), (0.5, 1.0), (0.65, 0.9), (0.8, 0.55)):
            prof.append((a0 + da * k, 1.0 - FLUTE_DEPTH * f))
    def rad(t):
        return r0 + (r1 - r0) * t + r0 * 0.02 * math.sin(math.pi * min(1.0, t * 1.5))
    bm = bmesh.new()
    loops = []
    for j in range(rings + 1):
        t = j / rings
        y = y0 + (y1 - y0) * t
        rr = rad(t)
        loops.append([bm.verts.new(g2b((x + rr * f * math.cos(a), y, z + rr * f * math.sin(a)))) for a, f in prof])
    n = len(prof)
    for j in range(rings):
        lo, hi = loops[j], loops[j + 1]
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    name = _name(base)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mkey))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(50.0))
    ob = bpy.data.objects.new(name, me)
    S["coll"].objects.link(ob)
    if collide:
        pts = []
        for t in (0.0, 0.33, 1.0):
            pts += _ring(x, z, rad(t), y0 + (y1 - y0) * t, 20)
        body = hull(base + "Body", pts, mkey, collide=False)
        body.name = name + "-convcolonly"
    return ob


def column(base, x, z, y0, y1, style="roman", r=0.3, mkey=None, trim=None, collide=True):
    """A column standing on (x, y0, z), top at y1 (Godot coordinates), radius r.
    roman: square plinth, round base ring, fluted tapered shaft (fluted_shaft), round echinus
           and square abacus. brutalist: chamfered square pier, a recessed shadow-gap
           collar and a heavy cap. modern: thin steel tube with base and top plates.
    Only the shaft collides (one convex hull); trim pieces are visual."""
    h = y1 - y0
    if style == "roman":
        mkey = mkey or "stone"
        trim = trim or "stone"
        pl = 0.14 * h if h < 3 else 0.42
        obox(base + "Plinth", (x, y0 + pl * 0.5, z), (r * 1.25, pl * 0.5, r * 1.25), trim)
        hull(base + "Torus", _ring(x, z, r * 1.12, y0 + pl, 20) + _ring(x, z, r * 1.08, y0 + pl + 0.12 * r * 4, 20)
             + _ring(x, z, r * 1.18, y0 + pl + 0.06 * r * 4, 20), trim, collide=False)
        cap = min(0.6, 0.1 * h)
        sy0, sy1 = y0 + pl + 0.48 * r, y1 - cap
        fluted_shaft(base + "Shaft", x, z, sy0, sy1, r, r * 0.86, mkey, collide=collide)
        hull(base + "Echinus", _ring(x, z, r * 0.9, sy1, 20) + _ring(x, z, r * 1.2, sy1 + cap * 0.55, 20), trim, collide=False)
        obox(base + "Abacus", (x, y1 - cap * 0.22, z), (r * 1.3, cap * 0.22, r * 1.3), trim)
    elif style == "brutalist":
        mkey = mkey or "concrete"
        trim = trim or "concrete_dk"
        c = r * 0.28  # chamfer
        def pier(rr, ya, yb):
            q = [(x + sx * rr, zz, z + sz * (rr - c)) for sx in (-1, 1) for sz in (-1, 1) for zz in (ya, yb)]
            q += [(x + sx * (rr - c), zz, z + sz * rr) for sx in (-1, 1) for sz in (-1, 1) for zz in (ya, yb)]
            return q
        cap = min(0.5, 0.12 * h)
        gap = 0.12
        # "crisp": lib.py smooth_pieces leaves them faceted (the 45-degree chamfers would round off).
        hull(base + "Pier", pier(r, y0, y1 - cap - gap), mkey, collide=collide)["crisp"] = True
        hull(base + "Collar", pier(r * 0.8, y1 - cap - gap - 0.01, y1 - cap + 0.01), trim, collide=False)["crisp"] = True
        obox(base + "Cap", (x, y1 - cap * 0.5, z), (r * 1.35, cap * 0.5, r * 1.35), mkey)
    elif style == "modern":
        mkey = mkey or "steel"
        trim = trim or "steel_dk"
        tube(base + "Post", (x, y0, z), (x, y1, z), r * 0.45, mkey, sides=16, collide=collide)
        for y, s in ((y0, 1), (y1, -1)):
            obox(base + "Plate", (x, y + s * 0.015, z), (r * 0.9, 0.015, r * 0.9), trim)
    else:
        raise ValueError("column style: roman, brutalist or modern")


def railing(base, a, b, h=1.0, step=1.2, style="steel", mkey=None, collide=False):
    """A railing from a to b (Godot points on the floor), h tall, posts about step apart.
    steel: round posts, top and mid rails. stone: square balusters under a wide cap rail (Roman).
    concrete: a solid parapet with a cap (brutalist). collide=True makes the rail/cap one
    convex body for the whole run (a straight run only)."""
    pts = spaced(a, b, step)
    dx, dz = b[0] - a[0], b[2] - a[2]
    yaw = math.degrees(math.atan2(dx, dz)) - 90.0
    ln = math.hypot(dx, dz)
    mid = ((a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2)
    if style == "steel":
        mkey = mkey or "steel"
        for p in pts:
            tube(base + "Post", p, (p[0], p[1] + h, p[2]), 0.025, mkey, sides=10)
        tube(base + "Rail", (a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), 0.03, mkey, sides=10, collide=collide)
        tube(base + "Mid", (a[0], a[1] + h * 0.5, a[2]), (b[0], b[1] + h * 0.5, b[2]), 0.015, mkey, sides=8)
    elif style == "stone":
        mkey = mkey or "stone"
        for p in spaced(a, b, 0.28)[1:-1]:
            obox(base + "Baluster", (p[0], p[1] + h * 0.45, p[2]), (0.05, h * 0.38, 0.05), mkey, yaw=yaw)
        for p in pts:
            obox(base + "Pedestal", (p[0], p[1] + h * 0.45, p[2]), (0.11, h * 0.45, 0.11), mkey, yaw=yaw)
        obox(base + "Plinth", (mid[0], a[1] + 0.05, mid[2]), (ln / 2 + 0.12, 0.05, 0.12), mkey, yaw=yaw)
        obox(base + "Cap", (mid[0], a[1] + h - 0.05, mid[2]), (ln / 2 + 0.14, 0.05, 0.15), mkey, yaw=yaw, collide=collide)
    elif style == "concrete":
        mkey = mkey or "concrete"
        obox(base + "Parapet", (mid[0], a[1] + h * 0.47, mid[2]), (ln / 2, h * 0.47, 0.1), mkey, yaw=yaw, collide=collide)
        obox(base + "Cap", (mid[0], a[1] + h - 0.03, mid[2]), (ln / 2 + 0.04, 0.03, 0.15), trim_for(mkey) if mkey in PALETTE and "trim" in PALETTE[mkey] else mkey, yaw=yaw)
    else:
        raise ValueError("railing style: steel, stone or concrete")


def _on_wall(c, yaw, u, v, w):
    """A point u right, v up, w out from c on a wall facing yaw (0 = facing +z)."""
    t = math.radians(yaw)
    return (c[0] + u * math.cos(t) + w * math.sin(t), c[1] + v, c[2] - u * math.sin(t) + w * math.cos(t))


def window_frame(base, c, yaw, w, h, frame=0.08, depth=0.06, mkey="trim_white", sill=True, lintel=True):
    """A window surround on a wall face: c is the opening's center on the face, yaw the way the
    wall faces (0 = +z, 90 = +x). Four frame bars, a sill that sticks out and a lintel above.
    Visual only; the opening and glass stay the caller's (lib wall openings, city_glass panes)."""
    hw, hh = w / 2, h / 2
    obox(base + "FrameL", _on_wall(c, yaw, -hw - frame / 2, 0, depth / 2), (frame / 2, hh + frame, depth / 2), mkey, yaw=yaw)
    obox(base + "FrameR", _on_wall(c, yaw, hw + frame / 2, 0, depth / 2), (frame / 2, hh + frame, depth / 2), mkey, yaw=yaw)
    obox(base + "FrameT", _on_wall(c, yaw, 0, hh + frame / 2, depth / 2), (hw, frame / 2, depth / 2), mkey, yaw=yaw)
    obox(base + "FrameB", _on_wall(c, yaw, 0, -hh - frame / 2, depth / 2), (hw, frame / 2, depth / 2), mkey, yaw=yaw)
    if sill:
        obox(base + "Sill", _on_wall(c, yaw, 0, -hh - frame - 0.03, depth + 0.03), (hw + frame + 0.06, 0.03, depth / 2 + 0.03), mkey, yaw=yaw)
    if lintel:
        obox(base + "Lintel", _on_wall(c, yaw, 0, hh + frame + 0.06, depth / 2 + 0.01), (hw + frame + 0.04, 0.06, depth / 2 + 0.01), mkey, yaw=yaw)


def window_grid(base, c, yaw, cols, rows, w, h, gap_x, gap_y, **kw):
    """cols x rows window_frames centered on c (a point on the wall face). Returns the opening
    centers (Godot points on the face), for the caller's openings and glass."""
    out = []
    for i in range(cols):
        for j in range(rows):
            u = (i - (cols - 1) / 2) * (w + gap_x)
            v = (j - (rows - 1) / 2) * (h + gap_y)
            p = _on_wall(c, yaw, u, v, 0.0)
            window_frame(base, p, yaw, w, h, **kw)
            out.append(p)
    return out


def trim_band(base, a, b, y, height=0.2, depth=0.06, yaw=None, mkey="trim_charcoal"):
    """A horizontal trim band on a wall face from a to b (points on the face line) at height y
    (its bottom): the darker band at a roof edge, a floor line or the base (contrast rule).
    yaw: the way the wall faces; default the left-hand normal of a -> b."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    ln = math.hypot(dx, dz)
    run = math.degrees(math.atan2(dx, dz))  # the direction a -> b as a yaw
    if yaw is None:
        yaw = run - 90.0
    mid = ((a[0] + b[0]) / 2, y + height / 2, (a[2] + b[2]) / 2)
    p = _on_wall(mid, yaw, 0, 0, depth / 2)
    obox(base + "Trim", p, (ln / 2, height / 2, depth / 2), mkey, yaw=yaw)
