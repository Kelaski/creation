# Blockout builder: everything is given in GODOT world coordinates (x east, y up, z north),
# minus the building origin O. Each collision piece is a convex hull object "<Name>-convcol"
# (visible too); boards etc. are visual-only meshes.
import bpy, bmesh, math
from mathutils import Vector

ROOT = __import__("os").path.expanduser("~/Documents/creation/")
S = {"O": (0.0, 0.0, 0.0), "count": {}, "coll": None, "mats": {}}


def glb_summary(path):
    """Counts read back from a written .glb's JSON chunk (no import). From blender-skills' export_asset.py (MIT)."""
    import json, struct
    with open(path, "rb") as f:
        magic, _, _ = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            return {"error": "not a GLB"}
        clen, _ = struct.unpack("<II", f.read(8))
        doc = json.loads(f.read(clen))
    tris = 0
    for m in doc.get("meshes", []):
        for p in m.get("primitives", []):
            if "indices" in p:
                tris += doc["accessors"][p["indices"]]["count"] // 3
    out = {k: len(doc.get(k, [])) for k in ("nodes", "meshes", "materials", "animations", "skins")}
    out["tris"] = tris
    out["node_names"] = {n.get("name", "") for n in doc.get("nodes", [])}
    out["animation_names"] = [a.get("name") for a in doc.get("animations", [])]
    return out


def check_glb(path, animations=None, skins=None, names=None):
    """Fail the export when the written .glb is empty or lost clips, skins or named objects.
    names=None checks every collision mesh (-col / -convcol / -colonly) in the view layer."""
    if names is None:
        names = [o.name for o in bpy.context.view_layer.objects
                 if o.type == "MESH" and ("-col" in o.name or "-convcol" in o.name)]
    s = glb_summary(path)
    bad = []
    if "error" in s:
        bad.append(s["error"])
    else:
        if s["meshes"] == 0 or s["tris"] == 0:
            bad.append("no meshes")
        if animations is not None and s["animations"] != animations:
            bad.append("%d clips, expected %d" % (s["animations"], animations))
        if skins is not None and s["skins"] != skins:
            bad.append("%d skins, expected %d" % (s["skins"], skins))
        lost = sorted(n for n in names if n not in s["node_names"])
        if lost:
            bad.append("missing objects %s" % lost[:8])
    if bad:
        raise RuntimeError("%s: %s" % (path, "; ".join(bad)))
    print("glb ok: %s (%d meshes, %d tris, %d clips)" % (path.rsplit("/", 1)[-1], s["meshes"], s["tris"], s["animations"]))
    return s

COLORS = {
    "wall": (0.80, 0.74, 0.62), "wall2": (0.62, 0.70, 0.78), "wall3": (0.78, 0.55, 0.45),
    "wall4": (0.70, 0.78, 0.55), "wall5": (0.82, 0.70, 0.80), "wall6": (0.85, 0.80, 0.50),
    "inner": (0.88, 0.86, 0.80), "floor": (0.55, 0.55, 0.55), "roof": (0.35, 0.33, 0.33),
    "ramp": (0.95, 0.60, 0.15), "rubble": (0.50, 0.42, 0.36), "boards": (0.45, 0.30, 0.16),
    "awning": (0.75, 0.20, 0.20), "dome": (0.45, 0.60, 0.75), "yard": (0.60, 0.60, 0.65),
}
# Medium / large style families (2026-12-07-medium-large-cities.md): brutalist concrete, Roman
# stone, modern angular panels and glass.
COLORS.update({"concrete": (0.60, 0.59, 0.56), "concrete_dk": (0.36, 0.36, 0.35), "marble": (0.86, 0.83, 0.76),
               "panel": (0.30, 0.52, 0.62), "panel2": (0.86, 0.47, 0.30), "glass_bk": (0.42, 0.66, 0.74)})


def start(origin, detail=False):
    """detail=True (Tasks 5-7, the detailed models): every collision piece becomes an invisible
    <Name>-convcolonly body plus a visible copy V_<Name> (custom props "shell" = its material key,
    "base" = its name) that detail.py paints, cuts and joins; boards_x / boards_z only record the
    boarded window (S["boarded"]) for detail.py to dress."""
    bpy.ops.wm.read_homefile(use_empty=True)
    S["O"] = origin
    S["detail"] = detail
    S["boarded"] = []
    S["count"] = {}
    S["mats"] = {}
    S["coll"] = bpy.context.scene.collection
    S["zf_moves"] = {}  # zf_resolve: (piece, direction) -> net push in meters, over the build
    S["zf_hist"] = []
    # Per-build records the detail pass appends to (frame records, window spans, clutter groups):
    # rim.py builds three pieces in one run, and the Planetarium's frame records were landing in
    # Dome Depot's and The Round Bun's proud/*.json (Q1).
    for k in ("proud", "windows", "clutter", "floats", "openings", "lights", "door_leaves", "door_slots", "skylights"):
        S.pop(k, None)
    S["zf_pairs"] = {}


def mat(key):
    if key in S["mats"]:
        return S["mats"][key]
    if key in EMIT:
        # (Q1: both share the S["mats"] cache, so an emissive key first used by a box() came out
        # flat paint, and every later obox of it too: the lit windows, exit signs and security
        # lenses never glowed, and their lights stood at no fixture.)
        return emat(key)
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
    if collide and S.get("detail"):
        ob = bpy.data.objects.new(name + "-convcolonly", me)
        S["coll"].objects.link(ob)
        vis = bpy.data.objects.new("V_" + name, me.copy())
        vis["shell"] = mkey
        vis["base"] = base
        S["coll"].objects.link(vis)
        return ob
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


# Q3 fix round 1: a broken wall top (the top of a solid piece under a breach) is a crest, not a
# ledge: the piece stops CREST lower and a ridge across the thickness rises back to the old top.
# Its faces fall atan(CREST / (T/2)) = 60 degrees on a 0.3 m wall (normal.y 0.5, under the
# 0.7 stand limit), so the stub is no new place to stand or mantle onto.
CREST = 0.26


def _crested_top(a, b1, y1, openings, crested):
    """True when the hole over a solid piece's top b1 (at a) is, or runs up into, a crested breach."""
    y = b1
    for _ in range(8):
        up = [h for h in openings if h[0] < a < h[1] and h[2] - 1e-4 <= y + 0.01 < h[3]]
        if not up:
            return False
        if any(h in crested for h in up):
            return True
        y = max(h[3] for h in up)
        if y >= y1 - 1e-4:
            return False
    return False


PENT_TAN = 1.7321  # tan 60 degrees: a pent top's fall per meter of wall thickness


def _wall_pieces(base, a0w, a1w, y0, y1, openings, crested, mkey, mk_box, mk_crest, top_crest=False, mk_pent=None):
    for (a0, a1, b0, b1) in rect_minus(a0w, a1w, y0, y1, openings):
        if top_crest and mk_pent is not None and b1 >= y1 - 1e-4:
            mk_pent(a0, a1, b0, b1)
        elif (top_crest and b1 >= y1 - 1e-4) or (crested and b1 < y1 - 1e-4 and _crested_top((a0 + a1) * 0.5, b1, y1, openings, crested)):
            lo = max(b0, b1 - CREST)
            mk_box(a0, a1, b0, lo)
            mk_crest(a0, a1, lo, b1)
        else:
            mk_box(a0, a1, b0, b1)


def wall_x(base, z0, z1, x0, x1, y0, y1, openings=(), mkey="wall", crested=(), top_crest=False, high=None):
    """Wall running along x (thickness z0..z1); openings (xa, xb, ya, yb). An opening also in
    crested is a breach: the tops under it are crests (CREST). top_crest crests the wall's own top
    too (final fix wave: a wall or parapet top that saw a spawn). With high (z0 or z1, the side that
    faces out) that top is a pent instead: full height on that face, falling 60 degrees across the
    thickness, so every line over the wall's outer edge is blocked exactly as before."""
    zm = (z0 + z1) * 0.5
    pent = None
    if high is not None:
        fall = abs(z1 - z0) * PENT_TAN

        def pent(a0, a1, b0, b1):
            box(base, a0, a1, b0, max(b0, b1 - fall), z0, z1, mkey)
            hull("Crest", [(x, b1 - fall, z) for x in (a0, a1) for z in (z0, z1)] + [(x, b1, high) for x in (a0, a1)], mkey)
    _wall_pieces(base, x0, x1, y0, y1, openings, crested, mkey,
                 lambda a0, a1, b0, b1: box(base, a0, a1, b0, b1, z0, z1, mkey),
                 lambda a0, a1, lo, hi: hull("Crest", [(x, lo, z) for x in (a0, a1) for z in (z0, z1)] + [(x, hi, zm) for x in (a0, a1)], mkey),
                 top_crest, pent)


def wall_z(base, x0, x1, z0, z1, y0, y1, openings=(), mkey="wall", crested=(), top_crest=False, high=None):
    """Wall running along z (thickness x0..x1); openings (za, zb, ya, yb); crested, top_crest and
    high (x0 or x1) as wall_x."""
    xm = (x0 + x1) * 0.5
    pent = None
    if high is not None:
        fall = abs(x1 - x0) * PENT_TAN

        def pent(a0, a1, b0, b1):
            box(base, x0, x1, b0, max(b0, b1 - fall), a0, a1, mkey)
            hull("Crest", [(x, b1 - fall, z) for z in (a0, a1) for x in (x0, x1)] + [(high, b1, z) for z in (a0, a1)], mkey)
    _wall_pieces(base, z0, z1, y0, y1, openings, crested, mkey,
                 lambda a0, a1, b0, b1: box(base, x0, x1, b0, b1, a0, a1, mkey),
                 lambda a0, a1, lo, hi: hull("Crest", [(x, lo, z) for z in (a0, a1) for x in (x0, x1)] + [(xm, hi, z) for z in (a0, a1)], mkey),
                 top_crest, pent)


def crest_box(base, x0, x1, y0, y1, z0, z1, mkey, high):
    """A wall-like box whose top is a pent (as wall_x's high): full height along its outer side
    `high` (a z for a box long in x, an x for one long in z), falling 60 degrees across it."""
    if x1 - x0 >= z1 - z0:
        lo = max(y0, y1 - (z1 - z0) * PENT_TAN)
        box(base, x0, x1, y0, lo, z0, z1, mkey)
        return hull("Crest", [(x, lo, z) for x in (x0, x1) for z in (z0, z1)] + [(x, y1, high) for x in (x0, x1)], mkey)
    lo = max(y0, y1 - (x1 - x0) * PENT_TAN)
    box(base, x0, x1, y0, lo, z0, z1, mkey)
    return hull("Crest", [(x, lo, z) for z in (z0, z1) for x in (x0, x1)] + [(high, y1, z) for z in (z0, z1)], mkey)


def boards_x(z_face, xa, xb, ya, yb, out):
    """Planks over a boarded window in a wall along x; out = +1/-1 the side they sit on."""
    if S.get("detail"):
        S["boarded"].append(("x", z_face, out, xa, xb, ya, yb))
        return
    z = z_face + out * 0.04
    box("Boards", xa - 0.1, xb + 0.1, ya, yb, min(z, z + out * 0.06), max(z, z + out * 0.06), "boards", collide=False)


def boards_z(x_face, za, zb, ya, yb, out):
    if S.get("detail"):
        S["boarded"].append(("z", x_face, out, za, zb, ya, yb))
        return
    x = x_face + out * 0.04
    box("Boards", min(x, x + out * 0.06), max(x, x + out * 0.06), ya, yb, za - 0.1, zb + 0.1, "boards", collide=False)


def stair_guard_col(x, s0, s1, y0):
    """The guardrail up the open side of a flight along z that climbs 4 m: 1 m high, 7 cm thick
    (hand_py/motel_inside.py's stair_guard draws it)."""
    return hull("WallRail", [(u, y0 + h + v, s) for u in (x - 0.035, x + 0.035) for (s, h) in ((s0, 0.0), (s1, 4.0)) for v in (0.0, 1.0)], "inner")


def ramp(base, axis, l0, l1, s0, s1, y0, y1, mkey="ramp"):
    """Walkable wedge: runs along axis ('x' or 'z') from s0 (height y0) to s1 (height y1);
    lane l0..l1 across. Named Floor* (L_FLOOR)."""
    pts = []
    for l in (l0, l1):
        for (s, y) in ((s0, y0), (s1, y0), (s1, y1)):
            pts.append((s, y, l) if axis == "x" else (l, y, s))
    return hull(base, pts, mkey)


def slope(base, axis, l0, l1, s0, y0, s1, y1, mkey="roof", t=0.3):
    """Sloped slab (a slide roof or canopy): top runs along axis ('x' or 'z') from s0 (height y0) to
    s1 (height y1), lane l0..l1 across, t thick straight down. Unlike ramp() it leaves the space
    under it open. Name it Roof* / Floor* (L_FLOOR) to stand and slide on it."""
    pts = []
    for l in (l0, l1):
        for (s, y) in ((s0, y0), (s1, y1)):
            for d in (0.0, -t):
                pts.append((s, y + d, l) if axis == "x" else (l, y + d, s))
    return hull(base, pts, mkey)


def column(base, cx, cz, r, y0, y1, mkey="stone", sides=12):
    """Round column (a convex hull, so it collides as drawn)."""
    return hull(base, cyl_pts(cx, cz, r, y0, y1, sides), mkey)


def prism(base, xz, y0, y1, mkey, collide=True):
    """Upright prism over a convex x/z outline [(x, z), ...]."""
    return hull(base, [(x, y, z) for (x, z) in xz for y in (y0, y1)], mkey, collide)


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


def empty(name, p, yaw_deg=0.0, lean_deg=0.0):
    """lean_deg: for a marker on a slanted wall (a Sign on a leaning front), the wall's lean from
    plumb: + when its top leans out towards the marker's readable side. A thing mounted there
    then lies in the wall's plane (mounted things match their surface)."""
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.5
    ob.location = g2b(p)
    ob.rotation_euler = (math.radians(-lean_deg), 0.0, math.radians(yaw_deg))
    S["coll"].objects.link(ob)
    return ob


def label_box(prefix, x0, x1, y0, y1, z0, z1, **extras):
    """A labeled box (docs/decisions/2026-12-09-labeled-rooms-windows.md): an empty named prefix
    at the box's center carrying size [x, y, z] (Godot axes, meters) and any extras;
    building_post_import makes it a BuildingLabels Area3D the motor asks."""
    ob = empty(_name(prefix), ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5))
    ob["size"] = [round(x1 - x0, 4), round(y1 - y0, 4), round(z1 - z0, 4)]
    for k, v in extras.items():
        ob[k] = v
    return ob


def room(x0, x1, y0, y1, z0, z1):
    """An enclosed room (Godot world box, from the floor to the ceiling, out to the walls' inner
    faces): no wall run starts or carries on inside it. Porches, awnings and roofs are outdoors:
    never inside a room box."""
    return label_box("LabelRoom", x0, x1, y0, y1, z0, z1)


def ground_floor(x0, x1, z0, z1, mkey="floor"):
    """A blockout building's ground-floor finish: a thin visual slab (no collision; the arena's
    ground carries you), so the rooms don't show the lawn."""
    return box("GroundFloor", x0, x1, 0.0, 0.015, z0, z1, mkey, collide=False)


def room_light(c, kind="tube"):
    """A blockout room light: a small glowing fitting with a Light_<kind> empty just under it
    (building_post_import makes that an interior light in tod_interior). c is the fitting's
    underside, in Godot coordinates. The detail pass replaces these with real fixtures."""
    box("LightFitting", c[0] - 0.6, c[0] + 0.6, c[1], c[1] + 0.1, c[2] - 0.1, c[2] + 0.1, "bulb", collide=False)
    return empty(_name("Light_" + kind), (c[0], c[1] - 0.15, c[2]))


# --- Detail helpers (sign carriers, the collapsed garage): tilted boxes, tubes, lumps, weeds. ---
import random
from mathutils import Matrix

COLORS.update({
    "paint": (0.70, 0.70, 0.70),  # tinted per building in Godot (SignCarrier.paint)
    "wood": (0.50, 0.36, 0.22), "wood_dk": (0.36, 0.25, 0.15), "white": (0.88, 0.86, 0.79),
    "peel": (0.66, 0.60, 0.50), "rust": (0.56, 0.29, 0.14), "steel": (0.44, 0.46, 0.48),
    "steel_dk": (0.24, 0.25, 0.27), "brick": (0.64, 0.31, 0.22), "brick_dk": (0.47, 0.21, 0.16),
    "mortar": (0.70, 0.66, 0.58), "stone": (0.76, 0.72, 0.64), "stone_dk": (0.56, 0.53, 0.47),
    "concrete": (0.60, 0.60, 0.58), "moss": (0.34, 0.47, 0.20), "weeds": (0.44, 0.58, 0.24),
    "dropping": (0.93, 0.93, 0.86), "flag": (0.82, 0.16, 0.12), "dark": (0.10, 0.10, 0.11),
    "dirt": (0.40, 0.31, 0.22), "fabric": (0.90, 0.88, 0.80), "black": (0.06, 0.06, 0.07),
})
EMIT = {"bulb": (1.0, 0.86, 0.55), "neon_pink": (1.0, 0.25, 0.70), "neon_cyan": (0.25, 0.95, 1.0)}
# Emission strength per key (Q1 fix round: one global 3 burnt the arcade screen and marquee out
# to white); a key not listed glows at 3.
EMIT_STRENGTH = {}


def emat(key):
    if key in S["mats"]:
        return S["mats"][key]
    m = bpy.data.materials.new("bk_" + key)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = EMIT[key]
    bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    bsdf.inputs["Emission Color"].default_value = (c[0], c[1], c[2], 1.0)
    bsdf.inputs["Emission Strength"].default_value = EMIT_STRENGTH.get(key, 3.0)
    m.diffuse_color = (c[0], c[1], c[2], 1.0)
    S["mats"][key] = m
    return m


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Godot-frame rotation (degrees): yaw about Y, then pitch about X, then roll about Z (local)."""
    y, p, r = math.radians(yaw), math.radians(pitch), math.radians(roll)
    ry = Matrix(((math.cos(y), 0, math.sin(y)), (0, 1, 0), (-math.sin(y), 0, math.cos(y))))
    rx = Matrix(((1, 0, 0), (0, math.cos(p), -math.sin(p)), (0, math.sin(p), math.cos(p))))
    rz = Matrix(((math.cos(r), -math.sin(r), 0), (math.sin(r), math.cos(r), 0), (0, 0, 1)))
    return ry @ rx @ rz


def _hull(base, pts, mkey, collide):
    ob = hull(base, pts, mkey if mkey not in EMIT else "paint", collide)
    if mkey in EMIT:
        ob.data.materials[0] = emat(mkey)
    return ob


def obox(base, c, h, mkey, yaw=0.0, pitch=0.0, roll=0.0, collide=False, pivot=None):
    """Box of half-size h centred at c, turned (about pivot, default its centre)."""
    R = _rot(yaw, pitch, roll)
    pv = Vector(pivot) if pivot is not None else Vector(c)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = Vector((c[0] + sx * h[0], c[1] + sy * h[1], c[2] + sz * h[2]))
                pts.append(tuple(pv + R @ (q - pv)))
    return _hull(base, pts, mkey, collide)


def tube(base, a, b, r, mkey, sides=8, collide=False):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    pts = []
    for e in (a, b):
        for i in range(sides):
            t = 2 * math.pi * i / sides
            pts.append(tuple(e + u * (r * math.cos(t)) + v * (r * math.sin(t))))
    return _hull(base, pts, mkey, collide)


def ball(base, c, r, mkey, rings=4, sides=10):
    pts = []
    for k in range(rings + 1):
        ph = math.pi * k / rings - math.pi / 2
        for i in range(sides):
            t = 2 * math.pi * i / sides
            pts.append((c[0] + r * math.cos(ph) * math.cos(t), c[1] + r * math.sin(ph), c[2] + r * math.cos(ph) * math.sin(t)))
    return _hull(base, pts, mkey, False)


def blob(base, c, r, mkey, seed, squash=0.6):
    """A lumpy rock / tuft: a hull of jittered points."""
    rnd = random.Random(seed)
    pts = []
    for i in range(14):
        t = rnd.uniform(0, 2 * math.pi)
        ph = rnd.uniform(-0.2, 1.0) * math.pi / 2
        rr = r * rnd.uniform(0.7, 1.15)
        pts.append((c[0] + rr * math.cos(ph) * math.cos(t), c[1] + rr * math.sin(ph) * squash, c[2] + rr * math.cos(ph) * math.sin(t)))
    pts.append((c[0], c[1], c[2]))
    return _hull(base, pts, mkey, False)


def tuft(base, c, h, seed):
    """Weeds: seven thin leaning blades, spread round (Q3: the street props' finer 1 x 3 cm blades;
    the old 3 x 8 cm ones read as chunky crystals). The foot sits on c, sunk 4 mm."""
    rnd = random.Random(seed)
    for i in range(7):
        a = i * 51.4 + rnd.uniform(-12, 12)  # spread round: two blades turned alike share a plane
        hb = h * rnd.uniform(0.3, 0.55)
        # Never quite upright (6-20 degrees of lean, 4-10 of twist): a blade face standing square
        # beside a wall face could lie in its plane (Q3: one did at the school's portal).
        obox(base, (c[0], c[1] + hb - 0.004, c[2]), (0.005, hb, 0.015), "weeds",
             yaw=a, pitch=rnd.choice((-1, 1)) * rnd.uniform(4, 10), roll=rnd.choice((-1, 1)) * rnd.uniform(6, 20),
             pivot=(c[0], c[1], c[2]))


def roof_pieces(base, x0, x1, z0, z1, holes, top, th, mkey):
    """A planar roof slab over x0..x1, z0..z1 (its top y = top(x, z), th thick) minus hole rects
    (hx0, hx1, hz0, hz1): one convex hull per solid rect (Q3 missing roof chunks)."""
    out = []
    for (a0, a1, b0, b1) in rect_minus(x0, x1, z0, z1, holes):
        pts = []
        for x in (a0, a1):
            for z in (b0, b1):
                t = top(x, z)
                pts += [(x, t, z), (x, t - th, z)]
        out.append(hull(base, pts, mkey))
    return out


def face(p, gx, gy, gz, w, h):
    """The Face empty: centre p, basis gx/gy/gz in the Godot frame, face_size [w, h]."""
    b = lambda v: Vector((v[0], -v[2], v[1]))
    m = Matrix((b(gx), b(tuple(-k for k in gz)), b(gy))).transposed()
    ob = bpy.data.objects.new("Face", None)
    ob.empty_display_size = 0.3
    ob.matrix_world = Matrix.Translation(g2b(p)) @ m.to_4x4()
    ob["face_size"] = [w, h]
    S["coll"].objects.link(ob)
    return ob


# --- Z-fighting cleanup (ruling R17; tests/headless/zfight_check.gd uses the same thresholds) ---
# Two visible faces fight when they are coplanar (normals within ZF_ANGLE, each centroid within
# ZF_PLANE of the other's plane), face the same way and overlap by more than ZF_AREA. Where two
# pieces were built flush (wall corners, a slab ending on a wall face, a decal on a panel), the
# smaller face moves ZF_PUSH away from the other one (all its piece's vertices on that plane move,
# so a box just gets 1 cm shorter or longer; truly flush, it sinks into its own piece); a piece
# thinner than ZF_THIN along the normal (a decal, a mortar line) shifts whole instead. Downward faces lying on the ground (y = 0) are
# hidden and deleted (a convex collision hull keeps every vertex, so collision is unchanged).
# Objects named *-colonly / *-convcolonly are invisible collision and left alone.
ZF_ANGLE = 2.0
ZF_PLANE = 0.006  # a hair over the Godot check's 5 mm, so a 5 mm offset gets pushed too
ZF_AREA = 0.0001
ZF_PUSH = 0.01
ZF_THIN = 0.03
# ZF_UNGUARDED = True (a global set before running a generator) brings back the pre-fix pass: no
# landing look-ahead, and the three guards (chase, net move, pairs left) only warn. Only to
# reproduce a failure (the RED for building_contract_check's frame check), never to ship.
ZF_PAIR_MAX = 3  # pushes between the same two pieces over a build before it counts as a chase
ZF_MAX_MOVE = 0.025  # net push per piece face (or whole thin piece) over a whole build


class ZFError(RuntimeError):
    """The z-fight cleanup could not finish cleanly; the generator must not export."""


def _zf_visible(ob):
    return ob.type == "MESH" and not ob.name.endswith("colonly")


def _zf_clip(poly, a, b):
    """Sutherland-Hodgman: keep the part of convex 2D poly left of a->b."""
    out = []
    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _zf_area2(poly):
    s = 0.0
    for i in range(len(poly)):
        s += poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
    return s * 0.5


def _zf_overlap(pa, pb):
    if _zf_area2(pa) < 0:
        pa = pa[::-1]
    if _zf_area2(pb) < 0:
        pb = pb[::-1]
    out = pb
    for i in range(len(pa)):
        if not out:
            return 0.0
        out = _zf_clip(out, pa[i], pa[(i + 1) % len(pa)])
    return abs(_zf_area2(out)) if len(out) >= 3 else 0.0


def zf_delete_ground_faces(objs):
    for ob in objs:
        if not _zf_visible(ob):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        mw = ob.matrix_world
        rot = mw.to_3x3()
        dead = [f for f in bm.faces if (rot @ f.normal).normalized().z < -0.99 and all((mw @ v.co).z <= 0.002 for v in f.verts)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY")
            bm.to_mesh(ob.data)
        bm.free()


def _zf_pieces(ob, split):
    """Vertex index lists per piece of ob: the whole object, or (split) one per material (an
    imported prop keeps each material's primitive as a vertex-disjoint part of one mesh)."""
    if not split or len(ob.data.materials) < 2:
        return {0: list(range(len(ob.data.vertices)))}
    out = {}
    for f in ob.data.polygons:
        out.setdefault(f.material_index, set()).update(f.vertices)
    return {k: sorted(v) for k, v in out.items()}


def _zf_extent(ob, vids, n):
    mw = ob.matrix_world
    ds = [n.dot(mw @ ob.data.vertices[i].co) for i in vids]
    return max(ds) - min(ds)


def _zf_sign(f, other, thin):
    """Which way f's face moves (+1 along its normal, -1 against): away from the other face, so
    the gap only grows; truly flush, a thin piece steps out and a solid's face sinks in."""
    gap = f[1].dot(f[5] - other[5])
    if abs(gap) > 1e-4:
        return 1.0 if gap > 0 else -1.0
    return 1.0 if thin else -1.0


def zf_resolve(objs, passes=12, log=None, split_materials=False, joined=False):
    """Pushes flush coplanar faces apart (see above); returns how many pushes it made. A piece is
    one object, or with split_materials one material's part of it. joined: the objects become
    one mesh (the detailed buildings), drawn one surface per material, so two pieces of the same
    material never fight and are left alone (pushing them only starts chains of pushes).
    Since Task 5 every caller gets two more rules: a flush pair's partner holds still for the pass,
    and a thin piece moves before a solid face. Glbs generated before then were not regenerated;
    after regenerating one, re-run zfight_check."""
    import math as _m
    cos_max = _m.cos(_m.radians(ZF_ANGLE))
    total = 0
    vis = [ob for ob in objs if _zf_visible(ob)]
    moved = {}  # thin piece -> the directions it was shifted
    for _p in range(passes):
        faces = []  # (ob, n, d, poly3, area, centroid, piece key, piece vertex ids, material name)
        for ob in vis:
            mw = ob.matrix_world
            pieces = _zf_pieces(ob, split_materials)
            one = len(pieces) == 1
            for f in ob.data.polygons:
                pts = [mw @ ob.data.vertices[i].co for i in f.vertices]
                n = (mw.to_3x3() @ f.normal)
                if n.length < 1e-9:
                    continue
                n = n.normalized()
                c = sum(pts, Vector()) / len(pts)
                pk = 0 if one else f.material_index
                mats = ob.data.materials
                mname = mats[f.material_index].name if f.material_index < len(mats) and mats[f.material_index] else ""
                faces.append((ob, n, n.dot(c), pts, f.area, c, (ob.name, pk), pieces[pk], mname))
        buckets = {}
        for i, f in enumerate(faces):
            n, d = f[1], f[2]
            k = (round(n.x * 4), round(n.y * 4), round(n.z * 4), _m.floor(d / ZF_PLANE))
            buckets.setdefault(k, []).append(i)
        thin_cache = {}
        piece_faces = {}
        for i, f in enumerate(faces):
            piece_faces.setdefault(f[6], []).append(i)

        def lands_clean(tgt, sgn, k):
            """Would shifting tgt's whole piece k pushes along sgn * normal leave every one of its
            faces off every other piece's same-facing plane? (Without this look-ahead a piece
            pushed off one partner lands its far face on the next one's, and the two then push
            each other in turn: a chase.)"""
            sh = tgt[1] * (sgn * ZF_PUSH * k)
            for gi in piece_faces[tgt[6]]:
                g = faces[gi]
                c2 = g[5] + sh
                d2 = g[1].dot(c2)
                nk = (round(g[1].x * 4), round(g[1].y * 4), round(g[1].z * 4))
                ax = max(range(3), key=lambda q: abs(g[1][q]))
                u, w = [q for q in range(3) if q != ax]
                pg = None
                for off in (-1, 0, 1):
                    for hi in buckets.get(nk + (_m.floor(d2 / ZF_PLANE) + off,), []):
                        h = faces[hi]
                        if h[6] == tgt[6] or (joined and h[8] == g[8]) or g[1].dot(h[1]) < cos_max:
                            continue
                        if abs(h[2] - d2) >= ZF_PLANE or abs(h[1].dot(c2) - h[2]) >= ZF_PLANE:
                            continue
                        if pg is None:
                            pg = [((p + sh)[u], (p + sh)[w]) for p in g[3]]
                        if _zf_overlap(pg, [(p[u], p[w]) for p in h[3]]) / max(abs(g[1][ax]), 1e-6) > ZF_AREA:
                            return False
            return True

        def thin(f):
            key = (f[6], round(f[1].x, 3), round(f[1].y, 3), round(f[1].z, 3))
            if key not in thin_cache:
                thin_cache[key] = _zf_extent(f[0], f[7], f[1]) < ZF_THIN
            return thin_cache[key]

        def may_move(f, sgn):
            # A thin piece already shifted one way never goes back another (that oscillates).
            return not thin(f) or all((f[1] * sgn).dot(m) > 0.99 for m in moved.get(f[6], []))

        actions = {}
        other_of = {}  # action key -> the face it was pushed away from (for the history)
        # A flush pair's partner holds still this pass: otherwise both faces of a pair (each the
        # smaller face of some other pair) sink the same way together and stay flush forever.
        held_faces, held_pieces, moving_pieces = set(), set(), set()

        def fkey(f):
            return (f[6], round(f[2], 4), tuple(round(q, 2) for q in f[1]))
        for k, own in buckets.items():
            nxt = buckets.get((k[0], k[1], k[2], k[3] + 1), [])
            cand = own + nxt
            for x in range(len(own)):
                for y in range(x + 1, len(cand)):
                    A, B = faces[cand[x]], faces[cand[y]]
                    if A[6] == B[6] or (joined and A[8] == B[8]):
                        continue
                    if A[1].dot(B[1]) < cos_max:
                        continue
                    if abs(A[1].dot(B[5]) - A[2]) >= ZF_PLANE or abs(B[1].dot(A[5]) - B[2]) >= ZF_PLANE:
                        continue
                    ax = max(range(3), key=lambda q: abs(A[1][q]))
                    u, w = [q for q in range(3) if q != ax]
                    pa = [(p[u], p[w]) for p in A[3]]
                    pb = [(p[u], p[w]) for p in B[3]]
                    if _zf_overlap(pa, pb) / max(abs(A[1][ax]), 1e-6) <= ZF_AREA:
                        continue
                    # A thin piece moves before a solid's face: sinking a solid face into a stack
                    # of thin pieces at 1 cm steps would only meet the next one, pass after pass.
                    if thin(A) != thin(B):
                        tgt, other = (A, B) if thin(A) else (B, A)
                    else:
                        tgt, other = (A, B) if A[4] <= B[4] else (B, A)
                    sgn = _zf_sign(tgt, other, thin(tgt))
                    if not may_move(tgt, sgn):
                        tgt, other = other, tgt
                        sgn = _zf_sign(tgt, other, thin(tgt))
                    if not may_move(tgt, sgn):
                        continue
                    key, okey = fkey(tgt), fkey(other)
                    if (key in held_faces or okey in actions or (thin(tgt) and tgt[6] in held_pieces)
                            or (thin(other) and other[6] in moving_pieces)):
                        continue
                    steps = 1
                    if thin(tgt) and not globals().get("ZF_UNGUARDED"):
                        steps = next((k for k in (1, 2) if lands_clean(tgt, sgn, k)), 1)
                    actions[key] = (tgt, sgn, thin(tgt), steps)
                    other_of[key] = other
                    held_faces.add(okey)
                    held_pieces.add(other[6])
                    if thin(tgt):
                        moving_pieces.add(tgt[6])
        if not actions:
            break
        shifted = set()
        for key, (f, sgn, is_thin, steps) in actions.items():
            ob, n, d, vids = f[0], f[1], f[2], f[7]
            mw = ob.matrix_world
            inv = mw.inverted()
            vs = ob.data.vertices
            if is_thin:
                if f[6] in shifted:
                    continue  # one whole-piece shift per pass; the next pass re-checks
                shifted.add(f[6])
                moved.setdefault(f[6], []).append(n * sgn)
                for i in vids:
                    vs[i].co = inv @ (mw @ vs[i].co + n * (sgn * ZF_PUSH * steps))
            else:
                for i in vids:
                    p = mw @ vs[i].co
                    if abs(n.dot(p) - d) < 1e-4:
                        vs[i].co = inv @ (p + n * (sgn * ZF_PUSH))
            # Net movement per piece face (solid) or per piece (thin), along the world axis the
            # face normal is closest to: a piece pushed again and again is sinking, not separating.
            ax = max(range(3), key=lambda q: abs(n[q]))
            mk = (f[6], "whole" if is_thin else "face%+d" % (ax + 1 if n[ax] > 0 else -(ax + 1)), ax)
            zm = S.setdefault("zf_moves", {})
            zm[mk] = zm.get(mk, 0.0) + sgn * ZF_PUSH * steps * (1.0 if n[ax] > 0 else -1.0)
            # A pair pushed apart is solved by one push. Pushed again and again, the two pieces are
            # chasing each other (each push leaves the mover's far face on the partner's plane):
            # the ratchet that once marched an arcade window's planks, frame and sill into the wall.
            pk2 = tuple(sorted((f[6], other_of[key][6])))
            zp = S.setdefault("zf_pairs", {})
            zp[pk2] = zp.get(pk2, 0) + 1
            if zp[pk2] > ZF_PAIR_MAX and not globals().get("ZF_UNGUARDED"):
                raise ZFError("zf_resolve: %s#%s and %s#%s pushed apart %d times: they chase each other "
                              "(a piece's far face lands on its partner's plane); re-space them in the generator"
                              % (pk2[0][0], pk2[0][1], pk2[1][0], pk2[1][1], zp[pk2]))
            S.setdefault("zf_hist", []).append((ob.name, f[6][1], mk[1], round(zm[mk], 3), round(d, 4), fkey(other_of[key])))
            if abs(zm[mk]) > ZF_MAX_MOVE + 1e-6 and not globals().get("ZF_UNGUARDED"):
                raise ZFError("zf_resolve: %s#%s %s moved %.3f m net along Blender %s (cap %.3f m): its "
                              "partners keep pushing it; space the pieces apart in the generator"
                              % (ob.name, f[6][1], mk[1], zm[mk], "xyz"[ax], ZF_MAX_MOVE))
            ob.data.update()
            total += 1
            if log is not None:
                log.append("%s %s#%s" % ("out" if is_thin else "in", ob.name, f[6][1]))
    return total


def zf_clean(log=None, ground=True):
    """The cleanup over every object in the scene (generators call it from finish()). ground=False
    keeps the faces looking down from under the origin: a piece mounted off the ground (a wall sign,
    a blade, an awning fascia; V2: the library sign's bottom frame and panel lost their undersides
    to the ground cull, and read from the street as a panel with no bottom border)."""
    objs = [o for o in bpy.data.objects if "hand" not in o.keys()]   # hand_py pieces are spaced by hand
    if ground:
        zf_delete_ground_faces(objs)
    return zf_resolve(objs, log=log)


# Smooth shading (art audit, 2026-12-06): a curved piece (a tube, ball, cone, dome, blob: at
# least ROUND_MIN_SOFT edges between faces under its smooth angle) is shaded smooth with its hard
# edges (caps, corners) kept sharp; boxes, slabs and wall shells stay flat. Run per piece, before
# the pieces are joined, so one piece's curve never smooths into its neighbor.
ROUND_DEG = 50.0
ROUND_MIN_SOFT = 6


def is_round(me, deg=ROUND_DEG):
    bm = bmesh.new()
    bm.from_mesh(me)
    lo, hi = math.radians(3.0), math.radians(deg)
    soft = sum(1 for e in bm.edges if len(e.link_faces) == 2 and lo < e.calc_face_angle(0.0) < hi)
    bm.free()
    return soft >= ROUND_MIN_SOFT


def smooth_round(me, deg=ROUND_DEG):
    """Shades a curved mesh smooth (edges over deg stay sharp). Returns True if it was curved."""
    if not is_round(me, deg):
        return False
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(deg))
    return True


def smooth_pieces(objs, deg=ROUND_DEG, visible_col=False):
    """smooth_round over unjoined visible pieces; painted wall shells (custom prop "shell"), pieces
    meant to stay faceted (custom prop "crisp": the style kit's chamfered brutalist piers) and
    collision bodies are left flat, unless visible_col (finish(): there the -convcol hulls are the
    visible pieces; shading never changes a collision shape). Returns how many were smoothed."""
    n = 0
    seen = set()
    for o in objs:
        col = "-col" in o.name or "convcol" in o.name
        if o.type != "MESH" or o.get("shell") or o.get("crisp") or o.name.endswith("colonly") or (col and not visible_col) or o.data in seen:
            continue
        seen.add(o.data)
        n += smooth_round(o.data, deg)
    return n


def finish(name, sub="", ground=True, paint=None):
    """Saves assets/source/buildings/<sub><name>.blend and exports
    assets/models/buildings/<sub><name>.glb (sub: "" or a folder such as "signs/"); custom
    properties (a sign Face's face_size) go out as glTF extras. paint: called on each visible mesh
    before saving (the signs' vertex colors, use_kit.py flatten_colors)."""
    blend = ROOT + "assets/source/buildings/%s%s.blend" % (sub, name)
    pushed = zf_clean(ground=ground)
    smooth_pieces([o for o in bpy.data.objects], visible_col=True)
    if paint is not None:
        for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]:
            paint(o)
        if "close_backs" in globals():   # use_kit.py
            close_backs([o for o in bpy.data.objects if not o.name.endswith(("colonly", "-col"))])
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    import os
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")  # no .blend1 backup beside the source
    import logging
    logging.disable(logging.WARNING)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/buildings/%s%s.glb" % (sub, name), export_format="GLB",
                              use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                              **({"export_vertex_color": "ACTIVE"} if paint is not None else {}))
    check_glb(ROOT + "assets/models/buildings/%s%s.glb" % (sub, name))
    cols = [o for o in bpy.data.objects if o.name.endswith("-convcol")]
    print("%s: %d collision bodies, %d objects, %d z-fight pushes" % (name, len(cols), len(bpy.data.objects), pushed))
