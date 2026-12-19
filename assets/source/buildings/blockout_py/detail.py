# Detail layer for the small-arena building models (Tasks 5-7, ruling R14 detail bar).
# A building script runs start(origin, detail=True) and builds its blockout exactly as before: every
# collision piece becomes an invisible <Name>-convcolonly body (the proven Task 3 collision, never
# touched again) plus a visible copy V_<Name>. This module then cuts and paints those visible shells
# per face (brick outside, plaster inside, floors, ceilings, coping) and adds visual-only detail:
# window frames, sills and lintels, planks over boarded windows, broken glass, door frames and
# steps, bands and cornices, pilasters, downpipes, vines, weeds, rubble, interior fittings.
# finish_detail() joins everything visible into one mesh (one draw call per material), writes
# box UVs, saves the .blend and exports the .glb without images: materials named city_<name> are
# swapped for res://assets/materials/city/<name>.tres at import (building_post_import.gd).
# Everything is given in Godot world coordinates (x east, y up, z north), as in lib.py.
# Detail never adds collision: anything a player can reach stays thin (a few cm proud of a face)
# or low (rubble and steps under ~0.3 m), or sits above head height.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/interior/interior_py/kit.py")).read())

CITY.update({
    "plaster_green": ("plaster", 0.5, (0.70, 0.84, 0.68)),
    "plaster_cream": ("plaster", 0.5, (1.0, 0.92, 0.76)),
    "stone": ("concrete", 0.5, (0.98, 0.88, 0.70)),
    "roof_tar": ("concrete", 0.5, (0.42, 0.40, 0.40)),
    "lino": ("plaster", 1.0, (0.58, 0.66, 0.74)),
    "grime": ("grime", 0.5, (1, 1, 1)),
    "cracks": ("cracks", 0.5, (1, 1, 1)),
})
COLORS.update(roles({
    "frame": "white", "frame_green": "trim_green", "glass_dirty": "glass_paint", "pipe": "steel",
    "pipe_dk": "steel_dk", "chalk": "green_deep", "leaf": "leaf", "leaf2": "leaf_lt", "stem": "wood_dk",
    "court": "yellow", "court_w": "trim_white", "pad_blue": "blue", "ac": "chrome", "door_red": "red_dk",
    "door_blue": "denim", "tank": "stone_dk", "cork": "cardboard", "poster1": "amber", "poster2": "sky",
    "poster3": "pink", "bulb_dead": "stone_dk", "fixture": "plaster_white", "hoop": "orange",
    "net": "trim_white", "gold": "brass", "green_paint": "trim_green", "sign_red": "red",
}))
EMIT.update(roles({
    "lit": "lamp_warm", "exit": "exit_green", "tube": "tube_cool", "sec_light": "bulb", "score": "neon_red",
}))
# Q3 (ruling R33): the building glow keys tuned one by one, like the kit's (0.9-1.4), so no fixture
# burns out to pure white (they all glowed at 3).
EMIT_STRENGTH.update({"lit": 1.2, "exit": 1.3, "tube": 1.1, "sec_light": 1.4, "score": 1.2,
                      "neon_pink": 1.4, "neon_cyan": 1.3, "bulb": 1.4,
                      "neon_yellow": 1.3, "neon_red": 1.4, "slit_glow": 1.2, "uplight": 1.4})

_kit_city_mat = _city_mat


def _city_mat(key):
    m = _kit_city_mat(key)
    if key in ("city_grime", "city_cracks"):  # alpha overlays: preview the alpha in Blender too
        nt = m.node_tree
        im = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        nt.links.new(im.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m


# ---------------------------------------------------------------------------- coordinates
def b2g(v):
    ox, oy, oz = S["O"]
    return Vector((v.x + ox, v.z + oy, -v.y + oz))


def gn(n):
    return Vector((n.x, n.z, -n.y))


def rnd(seed):
    return random.Random(seed)


# ---------------------------------------------------------------------------- shells
def shells(base=None):
    out = [o for o in bpy.data.objects if o.type == "MESH" and "shell" in o.keys()]
    if base is not None:
        out = [o for o in out if o["base"] == base or o["base"] in base]
    return out


def cut_shells(objs, point, normal):
    """Bisects the shells by the plane through Godot `point` with Godot `normal` (both halves kept,
    faces split), so one face can be painted two ways (a dado line, a roof line, a room edge)."""
    co = g2b(point)
    no = Vector((normal[0], -normal[2], normal[1]))
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                               clear_inner=False, clear_outer=False)
        bm.to_mesh(o.data)
        bm.free()


def cut_levels(objs, ys):
    for y in ys:
        cut_shells(objs, (0.0, y, 0.0), (0.0, 1.0, 0.0))


def paint_shells(rule, objs=None):
    """rule(shell_key, base, centre, normal) -> material key, or None to drop the face (hidden)."""
    for o in objs if objs is not None else shells():
        me = o.data
        res = [rule(o["shell"], o["base"], b2g(p.center), gn(p.normal)) for p in me.polygons]
        keys = sorted(set(k for k in res if k))
        me.materials.clear()
        for k in keys:
            me.materials.append(mat(k))
        for p, k in zip(me.polygons, res):
            if k:
                p.material_index = keys.index(k)
        dead = [i for i, k in enumerate(res) if k is None]
        if dead:
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context="FACES_ONLY")
            bm.to_mesh(me)
            bm.free()


def settle_shells():
    """The z-fight cleanup over the painted shells alone, before any detail is added, so detail
    is laid against the shells' final faces (a later push would leave it flush with a wrong one)."""
    objs = shells()
    triangulate(objs)
    zf_delete_ground_faces(objs)
    return zf_resolve(objs, split_materials=True, joined=True)


def triangulate(objs):
    """Ready pieces for zf_resolve(split_materials=True). Triangulate: the overlap test clips
    convex polygons, and the bisected wall n-gons are not convex (a concave pair slips through);
    Godot's check works on the triangles anyway. Split the edges between materials: a split
    piece must be vertex-disjoint (as an imported prop's primitives are), or pushing one
    material's face drags the shared vertices and tilts its neighbour's."""
    for o in objs:
        if o.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        seams = [e for e in bm.edges if len(set(f.material_index for f in e.link_faces)) > 1]
        if seams:
            bmesh.ops.split_edges(bm, edges=seams)
        bm.to_mesh(o.data)
        bm.free()


def furniture_spots(name):
    """World (x, y, z, r) of each Furniture child of props/buildings/<name>.tscn (scene-local is
    world minus the origin, unrotated). Floor litter keeps clear of them: a kit piece's feet sit
    within 5 mm of a sheet's faces, and the two would z-fight."""
    import re
    txt = open(ROOT + "props/buildings/%s.tscn" % name, encoding="utf-8").read()
    ox, oy, oz = S["O"]
    out = []
    pat = r'\[node name="(\w+)" parent="Furniture"[^\]]*\]\n(?:[^\[]*?)transform = Transform3D\(([^)]*)\)'
    for m in re.finditer(pat, txt):
        v = [float(x) for x in m.group(2).split(",")]
        n = m.group(1)
        if n.startswith("Bleachers"):
            r = 3.2
        elif n.startswith("Lockers"):
            r = 2.0
        elif n.startswith(("Stack", "Counter", "TeacherDesk", "ReadingTable", "Sofa", "RefDesk", "Seats", "Popcorn", "Booth", "Kiosk", "Planter", "Table", "Rack", "Bench")) or n.endswith("Toppled"):
            # (GPF: a toppled shelf lies at its full length: its 0.85 m spot let a checker tile
            # under its end, which the z-fight pass then lifted into it.)
            r = 1.3
        else:
            r = 0.85
        out.append((v[9] + ox, v[10] + oy, v[11] + oz, r))
    return out


def clear_of(spots, x, y, z):
    return all(abs(y - sy) > 1.0 or math.hypot(x - sx, z - sz) > r for (sx, sy, sz, r) in spots)


# ---------------------------------------------------------------------------- wall frames
class WF:
    """A wall face: axis "x" (the wall runs along x, its face is the plane z = plane) or "z"
    (runs along z, face x = plane); out = +1 / -1, the face's outward normal along that plane's
    axis. Local coordinates: a along the wall (world x or z), y up, d out of the face (metres)."""

    def __init__(self, axis, plane, out):
        self.axis, self.plane, self.out = axis, plane, out

    def P(self, a, y, d):
        if self.axis == "x":
            return (a, y, self.plane + self.out * d)
        return (self.plane + self.out * d, y, a)

    def inner(self, t):
        return WF(self.axis, self.plane - self.out * t, -self.out)

    def proud(self, kind, a0, a1, y0, y1, d):
        """Records a frame, sill, lintel or architrave front that must stand d proud of this face
        (finish_detail writes them out for building_contract_check's frame check)."""
        S.setdefault("proud", []).append([kind, self.axis, self.plane, self.out, a0, a1, y0, y1, d])

    def box(self, base, a0, a1, y0, y1, d0, d1, mk):
        p, q = self.P(a0, y0, d0), self.P(a1, y1, d1)
        o = box(base, min(p[0], q[0]), max(p[0], q[0]), y0, y1, min(p[2], q[2]), max(p[2], q[2]), mk, collide=False)
        if o is not None and abs(d0) < 1e-6 and base not in ("Step", "Landing"):  # those front doorways
            self.drop_back(o)
        return o

    def drop_back(self, o):
        """Delete o's face lying on the wall face and looking into it: never seen, and two
        pieces' backs there (a keystone on a recess, a band over a frame) would count as flush."""
        ox, _oy, oz = S["O"]
        if self.axis == "x":
            nb, k, c = Vector((0.0, self.out, 0.0)), 1, -(self.plane - oz)
        else:
            nb, k, c = Vector((-self.out, 0.0, 0.0)), 0, self.plane - ox
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        dead = [f for f in bm.faces if f.normal.dot(nb) > 0.99 and all(abs(v.co[k] - c) < 1e-4 for v in f.verts)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY")
            bm.to_mesh(me)
        bm.free()

    def obox(self, base, a, y, d, ha, hy, hd, mk, tilt=0.0, lean=0.0):
        """A box turned `tilt` degrees in the wall's plane (about its normal); `lean` tips its top
        out of the face (degrees about the along-wall axis)."""
        c = self.P(a, y, d)
        if self.axis == "x":
            return obox(base, c, (ha, hy, hd), mk, roll=tilt * self.out, pitch=-lean * self.out)
        return obox(base, c, (hd, hy, ha), mk, pitch=tilt * self.out, roll=lean * self.out)

    def pts(self, base, pts, mk):
        return _hull(base, [self.P(*p) for p in pts], mk, False)

    def decal(self, base, a0, a1, y0, y1, mk="city_grime", d=0.008):
        """An overlay quad (grime, cracks, paint): a 2 mm card d off the face (>= 6 mm, R17)."""
        return self.box(base, a0, a1, y0, y1, d, d + 0.002, mk)

    def tube(self, base, a, b, r, mk, sides=8):
        return tube(base, self.P(*a), self.P(*b), r, mk, sides)


def streak(W, a0, a1, ylo, yhi, d, mk="city_grime"):
    """A rain streak running down face W from yhi, stopped short of the first window under it
    (the frames, planks and nails stand out through every depth a streak could take)."""
    for (V, h0, h1, hy0, hy1) in S.get("windows", []):
        if V.axis != W.axis or V.out != W.out or abs(V.plane - W.plane) > 0.05:
            continue
        if a0 < h1 + 0.15 and a1 > h0 - 0.15 and hy0 < yhi:
            ylo = max(ylo, hy1 + 0.3)
    if yhi - ylo > 0.25:
        W.decal("Streak", a0, a1, ylo, yhi, mk, d=d)


def band(W, a0, a1, ya, yb, d, mk, holes=(), d0=0.0):
    """A string course / plinth / frieze along the face, broken round openings (a0, a1, y0, y1)."""
    for (x0, x1, y0, y1) in rect_minus(a0, a1, ya, yb, holes):
        W.box("Band", x0, x1, y0, y1, d0, d, mk)


def cornice(W, a0, a1, top, t, mk="city_concrete", grow=0.0, ridge=False):
    """Stepped cornice and coping on a parapet / wall top at `top` (wall thickness t). `grow`
    extends the bands past a0/a1 (the walls along x own the corners). ridge: the wall's top is a
    pent (lib.wall_x high), so the coping is a pent over it, high on the face, not a flat cap."""
    W.box("Cornice", a0 - grow, a1 + grow, top - 0.55, top - 0.42, 0.0, 0.05, mk)
    W.box("Cornice", a0 - grow - 0.06, a1 + grow + 0.06, top - 0.42, top - 0.22, 0.0, 0.11, mk)
    W.box("Cornice", a0 - grow - 0.1, a1 + grow + 0.1, top - 0.22, top - 0.07, 0.0, 0.17, mk)
    if ridge:
        saddle(W, a0 - grow - 0.12, a1 + grow + 0.12, top, -t - 0.03, 0.19, -t / 2, mk)
    else:
        W.box("Coping", a0 - grow - 0.12, a1 + grow + 0.12, top - 0.07, top + 0.012, -t - 0.03, 0.19, mk)


def saddle(W, a0, a1, top, d0, d1, dm, mk, drop=0.3, base="Coping"):
    """A pent coping along face W from a0 to a1 over a pent wall top (lib.wall_x high: full height
    on the outer face, falling 60 degrees inward): its high edge 1 cm over `top` on the face (d 0),
    a short drip lip out to d1, the slope down to d0 inside (visual only; dm and drop are unused,
    kept for the call sites)."""
    yin = top + 0.01 + d0 * PENT_TAN
    pts = [W.P(a, y, d) for a in (a0, a1) for (y, d) in ((top + 0.01, 0.0), (top - 0.05, d1), (top - 0.12, d1), (yin, d0), (yin - 0.05, d0))]
    return hull(base, pts, mk, collide=False)


def sill_lintel(W, a0, a1, y0, y1, mk="city_concrete", sill=True, lintel=True):
    if sill:
        W.box("Sill", a0 - 0.07, a1 + 0.07, y0 - 0.09, y0, 0.0, 0.075, mk)
        W.proud("sill", a0 - 0.07, a1 + 0.07, y0 - 0.09, y0, 0.075)
        W.box("Sill", a0 - 0.07, a1 + 0.07, y0 - 0.13, y0 - 0.09, 0.0, 0.04, mk)
    if lintel:
        W.box("Lintel", a0 - 0.13, a1 + 0.13, y1, y1 + 0.24, 0.0, 0.045, mk)
        W.proud("lintel", a0 - 0.13, a1 + 0.13, y1, y1 + 0.24, 0.045)
        W.box("Keystone", (a0 + a1) / 2 - 0.08, (a0 + a1) / 2 + 0.08, y1 - 0.02, y1 + 0.27, 0.0, 0.07, mk)


def shards(W, a0, a1, y0, y1, dg, seed, n=None, mk="city_glass"):
    """Broken glass teeth round the inside of an empty frame at depth dg (along the 4 edges)."""
    r = rnd(seed)
    edges = [("b", a0, a1), ("t", a0, a1), ("l", y0, y1), ("r", y0, y1)]
    g = 0.0003      # each tooth just meets its frame: deeper, its edge would flicker in the frame's face
    for (e, u0, u1) in edges:
        for k in range(n if n is not None else r.randint(1, 3)):
            u = r.uniform(u0 + 0.05, u1 - 0.2)
            w = r.uniform(0.08, 0.26)
            L = r.uniform(0.05, 0.22)
            tip = u + r.uniform(0.0, w)
            dd = dg + r.uniform(-0.012, 0.012)
            if e == "b":
                tri = [(u, y0 - g, dd), (u + w, y0 - g, dd), (tip, y0 + L, dd)]
            elif e == "t":
                tri = [(u, y1 + g, dd), (u + w, y1 + g, dd), (tip, y1 - L, dd)]
            elif e == "l":
                tri = [(a0 - g, u, dd), (a0 - g, u + w, dd), (a0 + L, tip, dd)]
            else:
                tri = [(a1 + g, u, dd), (a1 + g, u + w, dd), (a1 - L, tip, dd)]
            pts = [(p[0], p[1], p[2] - 0.003) for p in tri] + [(p[0], p[1], p[2] + 0.003) for p in tri]
            W.pts("Shard", pts, mk)


def open_shells(W, a0, a1, y0, y1, t, mk):
    """V2 glass: cuts the window (a0..a1, y0..y1) clean through the painted wall shells of face W
    (thickness t) -- visual only, the collision body stays whole, so the pane keeps its collision.
    An exact boolean per shell it reaches; the reveals it leaves take material mk (a timber
    lining). Returns how many shells it cut."""
    pad = 0.012
    p, q = W.P(a0, y0, pad), W.P(a1, y1, -t - pad)
    lo = (min(p[0], q[0]), y0, min(p[2], q[2]))
    hi = (max(p[0], q[0]), y1, max(p[2], q[2]))
    return cut_box(lo, hi, mk)


def cut_box(lo, hi, mk):
    """Cuts the box lo..hi (Godot coordinates) out of every painted shell it reaches -- visual
    only, the collision bodies stay whole. An exact boolean per shell; the cut faces take mk.
    Returns how many shells it cut."""
    cutter = box("Cutter", lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], mk, collide=False)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    n = 0
    for o in shells():
        pts = [b2g(o.matrix_world @ Vector(c)) for c in o.bound_box]
        if any(min(v[i] for v in pts) > hi[i] - 1e-4 or max(v[i] for v in pts) < lo[i] + 1e-4 for i in range(3)):
            continue
        mod = o.modifiers.new("Glass", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = cutter
        mod.material_mode = "TRANSFER"
        with bpy.context.temp_override(window=win, area=area, object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        n += 1
    bpy.data.objects.remove(cutter)
    return n


def skylight(panes, roof_y, t, gy0, gy1, mk="city_concrete", glass="city_glass_dirty"):
    """A working skylight (art audit, 2026-12-06): each pane rect (x0, x1, z0, z1) is cut through
    the roof's painted shells (roof_y - t .. roof_y; the roof between panes stays as the bars) and
    glazed at gy0..gy1. The collision roof stays whole: like a window, the glass is see-through
    but solid (no new route, no shot through). Recorded in S["skylights"] for art_audit_check."""
    for (x0, x1, z0, z1) in panes:
        cut_box((x0, roof_y - t - 0.05, z0), (x1, roof_y + 0.012, z1), mk)
        box("SkyPane", x0, x1, gy0, gy1, z0, z1, glass, collide=False)
        S.setdefault("skylights", []).append([round(v, 4) for v in (x0, x1, z0, z1, roof_y - t, gy1)])


def glass_record(W, a0, a1, y0, y1, t, kind):
    """For tests/headless/openings_check: a real opening (kind "hole": open in collision too) or a
    pane (kind "glass": see-through, collision whole) on face W, thickness t."""
    S.setdefault("openings", []).append([kind, W.axis, W.plane, W.out, a0, a1, y0, y1, t])


def window_label(W, a0, a1, y0, y1, t):
    """The open window's label (docs/decisions/2026-12-09-labeled-rooms-windows.md): the opening
    a0..a1 x y0..y1 through the wall's thickness t, and its outward normal; only labeled windows
    vault on a labeled building."""
    p, q = W.P(a0, y0, 0.0), W.P(a1, y1, -t)
    out = [0.0, 0.0, float(W.out)] if W.axis == "x" else [float(W.out), 0.0, 0.0]
    label_box("LabelWindow", min(p[0], q[0]), max(p[0], q[0]), y0, y1, min(p[2], q[2]), max(p[2], q[2]), out=out)


def window_open(W, a0, a1, y0, y1, t, seed, frame="frame", sill=True, glass=True, stub=True):
    """A broken (open) window: sill, lintel, an empty frame set mid-wall, glass teeth, maybe a
    mullion stub hanging from the head. The opening stays clear (collision has a hole there)."""
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    glass_record(W, a0, a1, y0, y1, t, "open")
    window_label(W, a0, a1, y0, y1, t)
    r = rnd(seed)
    sill_lintel(W, a0, a1, y0, y1, sill=sill)
    m0, m1 = -t * 0.62, -t * 0.38
    fw = 0.06
    W.box("Frame", a0, a0 + fw, y0 + 0.05, y1 - fw, m0, m1, frame)
    W.box("Frame", a1 - fw, a1, y0 + 0.05, y1 - fw, m0, m1, frame)
    W.box("Frame", a0, a1, y1 - fw, y1, m0, m1, frame)
    W.box("Frame", a0, a1, y0, y0 + 0.05, m0 - 0.03, m1, frame)
    if glass:
        shards(W, a0 + fw, a1 - fw, y0 + 0.05, y1 - fw, (m0 + m1) / 2, seed)
    if stub and r.random() < 0.6:
        a = (a0 + a1) / 2 + r.uniform(-0.1, 0.1)
        W.obox("Mullion", a, y1 - fw - 0.22, (m0 + m1) / 2, 0.025, 0.24, 0.03, frame, tilt=r.uniform(-25, 25))


def _planks_cross(p, q):
    """True when two planks' rectangles (a, y, half length, half height, direction) overlap in the
    wall's plane (separating axis test on their two pairs of edges)."""
    def corners(c, y, h, hh, u):
        v = (-u[1], u[0])
        return [(c + sx * h * u[0] + sy * hh * v[0], y + sx * h * u[1] + sy * hh * v[1]) for sx in (-1, 1) for sy in (-1, 1)]
    ca, cb = corners(*p), corners(*q)
    for (_c, _y, _h, _hh, u) in (p, q):
        for ax in (u, (-u[1], u[0])):
            pa = [x * ax[0] + y * ax[1] for (x, y) in ca]
            pb = [x * ax[0] + y * ax[1] for (x, y) in cb]
            if max(pa) < min(pb) or max(pb) < min(pa):
                return False
    return True


def window_boarded(W, a0, a1, y0, y1, t, seed, lit=False, inside=True, planks=None, frame="frame", board=True,
                   max_half=None):
    """A boarded window on a solid wall: sill, lintel, a proud frame round a dark (or lit) recess,
    planks nailed across at odd angles (each one a little prouder, so none share a plane), nail
    heads; inside, the frame round a dirty pane and (board) a window board -- left off where
    furniture stands against the wall under it. max_half caps how far a plank reaches from the
    window's middle (a sign carrier's wall plate beside the window)."""
    r = rnd(seed)
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    sill_lintel(W, a0, a1, y0, y1)
    # V2: with an inside (an enterable room) the window is glass you see the room through: the
    # shells are cut through (the collision stays whole: the pane is solid) and the pane is clear
    # (lit: a warm pane whose glow follows the tod_interior level, glass_lit.tres). The rim pieces'
    # windows (inside=False) are on solid drums: they keep the dark (or lit) recess.
    see = inside
    if see:
        open_shells(W, a0, a1, y0, y1, t, frame if not frame.startswith("city_") else "city_wood")
        glass_record(W, a0, a1, y0, y1, t, "boarded" if "nailed_plank" in globals() else "glass")
    fw = 0.07
    W.box("Frame", a0 - fw, a0, y0, y1, 0.0, 0.035, frame)
    W.box("Frame", a1, a1 + fw, y0, y1, 0.0, 0.035, frame)
    W.proud("frame", a0 - fw, a0, y0, y1, 0.035)
    W.proud("frame", a1, a1 + fw, y0, y1, 0.035)
    if not see:
        W.box("Recess", a0, a1, y0, y1, 0.0, 0.012, "lit" if lit else "dark")
    n = planks if planks is not None else (2 if lit else r.randint(3, 5))
    laid = []  # (a, y, depth, half length, half height, direction along the plank in (a, y))
    for i in range(n):
        yc = y0 + (y1 - y0) * (i + 0.5) / n + r.uniform(-0.06, 0.06)
        if lit:
            yc = y0 + (y1 - y0) * (0.3 + 0.4 * i) + r.uniform(-0.05, 0.05)
        tilt = r.uniform(-11, 11)
        if r.random() < 0.12:
            tilt = r.choice((-1, 1)) * r.uniform(28, 40)  # one hangs off a single nail
        half = (a1 - a0) / 2 + 0.16 + r.uniform(0, 0.08)
        if max_half is not None:
            half = min(half, max_half)
        # Depths: plank i spans d..d + 2.5 cm and its nail heads d + 2.5..d + 3.3 cm (8 mm tall:
        # at 6 mm a head's front sat on the zf plane threshold off its own plank's). Every face
        # that looks the same way as another (plank and nail backs, plank and nail fronts) stays
        # 8 mm or more off it, and off the frame (3.5 cm), sill (4 / 7.5 cm), lintel (4.5 cm) and
        # keystone (7 cm) fronts: d = 3.25 cm, then 6.65 cm in 17 mm steps. (The old 14 mm steps
        # put plank i + 2's back 3 mm off the nail heads on plank i; zf_resolve then pushed nail
        # and plank in turn, each push landing one's far face on the other's plane, and the pair
        # marched 10 cm into the arcade's west wall, dragging the frame and sill with them.)
        ac = (a0 + a1) / 2 + r.uniform(-0.06, 0.06)
        hh = r.uniform(0.08, 0.11)
        # WF.obox turns by roll (x walls) or pitch (z walls) of tilt * out: follow the plank.
        rad = math.radians(tilt)
        u = (math.cos(rad), math.sin(rad) * (W.out if W.axis == "x" else -W.out))
        # Every plank is nailed onto what it crosses (Q1 grounding: a plank laid 6.65 cm out over
        # a bare opening, crossing no plank under it, floated 3 cm off the frame): on the frame at
        # 3.25 cm when it crosses no earlier plank, else on the proudest one it crosses, its back
        # 4 mm off that one's front (between the nail heads, which a crossing plank buries).
        d = 0.0325
        for (c2, y2, d2, h2, hh2, u2) in laid:
            if _planks_cross((ac, yc, half, hh, u), (c2, y2, h2, hh2, u2)):
                d = max(d, d2 + 0.029)
        if "nailed_plank" in globals():      # the hand-made buildings (hand_py/bldkit.py)
            nailed_plank(W, ac, yc, d, half, hh, u, seed * 7 + i)
        else:
            W.obox("Plank", ac, yc, d + 0.0125, half, hh, 0.0125, "city_boards", tilt=tilt)
        laid.append((ac, yc, d, half, hh, u))
    # Nail heads, two per plank, except where a prouder plank crossing over buries them: a buried
    # head is never seen, and inside the other plank its faces lie among that plank's.
    for i, (ac, yc, d, half, hh, u) in enumerate(laid):
        for s in (-1, 1):
            na, ny = ac + s * (half - 0.08) * u[0], yc + s * (half - 0.08) * u[1]
            if any(abs((na - c2) * u2[0] + (ny - y2) * u2[1]) <= h2 + 0.02
                   and abs(-(na - c2) * u2[1] + (ny - y2) * u2[0]) <= hh2 + 0.02
                   for (c2, y2, _d2, h2, hh2, u2) in laid[i + 1:]):
                continue
            W.box("Nail", na - 0.012, na + 0.012, ny - 0.012, ny + 0.012, d + 0.025, d + (0.0365 if "nailed_plank" in globals() else 0.033), "steel_dk")
    if inside:
        Wi = W.inner(t)
        Wi.box("WinFrame", a0 - 0.06, a0, y0, y1, 0.0, 0.03, frame)
        Wi.box("WinFrame", a1, a1 + 0.06, y0, y1, 0.0, 0.03, frame)
        Wi.box("WinFrame", a0 - 0.06, a1 + 0.06, y1, y1 + 0.06, 0.0, 0.03, frame)
        broken = "nailed_plank" in globals()      # the hand-made buildings: shots pass between the boards
        if broken:
            S.setdefault("board_gaps", []).append((W, a0, a1, y0, y1, t))
            for (p, q) in ((a0, (a0 + a1) / 2 - 0.025), ((a0 + a1) / 2 + 0.025, a1)):
                for (v, w) in ((y0, (y0 + y1) / 2 - 0.025), ((y0 + y1) / 2 + 0.025, y1)):
                    shards(Wi, p, q, v, w, -0.036, seed * 5 + int(v * 10) + int(p * 10), n=1)
        else:
            Wi.box("Pane", a0, a1, y0, y1, 0.0, 0.01, "city_glass_lit" if lit else "city_glass_dirty")
        Wi.box("Transom", a0, a1, (y0 + y1) / 2 - 0.025, (y0 + y1) / 2 + 0.025, 0.01, 0.035, frame)
        Wi.box("Mullion", (a0 + a1) / 2 - 0.025, (a0 + a1) / 2 + 0.025, y0, y1, 0.01, 0.035, frame)
        if board:
            Wi.box("WinBoard", a0 - 0.1, a1 + 0.1, y0 - 0.04, y0, 0.0, 0.12, "city_wood")
        if not broken:
            Wi.decal("PaneGrime", a0 + 0.02, a1 - 0.02, y0 + 0.02, y0 + (y1 - y0) * 0.4, "city_grime", d=0.042)


DOOR_WORKING_SHARE = 0.8  ## a doorway with no state given: this share get a working door, the rest none
DOOR_DOUBLE_MIN = 1.6  ## a working doorway this wide or wider gets double doors


def doorway(W, a0, a1, h, t, mk="frame", outer=True, inner=True, step=0.0, y=0.0, door=True, state=None,
            paint="paintwood"):
    """Architraves round a door opening on both faces; a low concrete step outside (step = its
    depth out from the face; 6 cm tall, never a ledge). GPF: records the door ("door": face W, a0..a1,
    y..y + h, wall thickness t, state) for tests/headless/door_clearance_check, which sweeps a player
    through it; door=False for a frame round an opening that is not a door: the gym overlook).
    Doors (2026-12-01): state "working" (an openable door, built in Godot from DoorSlot empties),
    "broken" (the generator dresses a hanging / fallen / leaning leaf) or "empty" (no door at all);
    None rolls working (DOOR_WORKING_SHARE) or empty from the doorway's place, so it is fixed per
    build. paint: the working leaf's city material (paintwood, paintwood_red, paintwood_green)."""
    if door:
        glass_record(W, a0, a1, y, y + h, t, "door")
        if state is None:
            seed = int(round(abs(W.plane) * 1000.0 + abs(a0) * 100.0 + y * 10.0)) + (7 if W.axis == "x" else 13)
            state = "working" if rnd(seed).random() < DOOR_WORKING_SHARE else "empty"
        S["openings"][-1].append(state)
        if state == "working":
            _door_slots(W, a0, a1, h, t, y, paint)
    aw = 0.11
    for (V, on) in ((W, outer), (W.inner(t), inner)):
        if not on:
            continue
        V.box("Architrave", a0 - aw, a0, y, y + h, 0.0, 0.03, mk)
        V.box("Architrave", a1, a1 + aw, y, y + h, 0.0, 0.03, mk)
        V.box("Architrave", a0 - aw - 0.02, a1 + aw + 0.02, y + h, y + h + 0.13, 0.0, 0.04, mk)
        V.proud("architrave", a0 - aw, a0, y, y + h, 0.03)
        V.proud("architrave", a1, a1 + aw, y, y + h, 0.03)
        V.proud("architrave", a0 - aw - 0.02, a1 + aw + 0.02, y + h, y + h + 0.13, 0.04)
    if step > 0:
        W.box("Step", a0 - 0.3, a1 + 0.3, y, y + 0.06, 0.0, step, "city_concrete")


## Door.HINGE_GAP / LATCH_GAP (3 mm at the hinge, 2 mm at the latch: a double door's leaves meet
## 4 mm apart) and the 5 mm under the head: the leaf door.glb builds for a slot (door_py/door_set.py).
DOOR_HINGE_GAP = 0.003
DOOR_LATCH_GAP = 0.002
DOOR_HEAD_GAP = 0.005


# Which leaf each working doorway wears (door_py/door_set.py: 0 four raised panels, 1 five lying
# panels, 2 steel service door, 3 porthole swing door), in the order the building cuts them.
DOOR_STYLES = {"gas_station": (2,), "diner": (2,), "laundromat": (0, 1), "cinema": (3, 2),
               "motel": (1, 1, 1, 1, 0), "fire_station": (2, 0, 1)}


def _door_slots(W, a0, a1, h, t, y, paint):
    """DoorSlot empties for a working doorway: one per leaf at its hinge, mid-wall at the sill, yawed
    so the leaf runs along +x from the hinge (custom props w, h, paint: the leaf's size and city
    material). building_post_import keeps them as Marker3Ds with their extras; DoorSystem builds a
    Door at each. Double doors past DOOR_DOUBLE_MIN: a leaf from each jamb, meeting in the middle."""
    mid = W.plane - W.out * t * 0.5
    leaves = [(a0, a1 - a0, 1.0)]
    if a1 - a0 >= DOOR_DOUBLE_MIN:
        leaves = [(a0, (a1 - a0) * 0.5, 1.0), (a1, (a1 - a0) * 0.5, -1.0)]
    for (hinge, w, sgn) in leaves:
        if W.axis == "x":
            c, yaw = (hinge, y, mid), (0.0 if sgn > 0 else 180.0)
        else:
            c, yaw = (mid, y, hinge), (-90.0 if sgn > 0 else 90.0)
        o = empty(_name("DoorSlot"), c, yaw)
        # The slot spans its share of the opening (no gap left round the door): Godot's Door leaves
        # DOOR_HINGE_GAP at the hinge and DOOR_LATCH_GAP at the latch, and the head DOOR_HEAD_GAP.
        o["w"], o["h"], o["paint"] = round(w, 3), round(h - DOOR_HEAD_GAP, 3), paint
        rec = [round(o["w"] - DOOR_HINGE_GAP - DOOR_LATCH_GAP, 4), o["h"], 0, 0]
        S.setdefault("door_leaves", []).append(rec)
        S.setdefault("door_slots", []).append((o, rec))


def deco_door(hinge, w, h, paint="doorpaint", yaw=0.0, pitch=0.0, roll=0.0, solid=False, centre=None, damage=1):
    """A door that is only dressing (open flat, hanging, leaning, fallen): the working door's own
    leaf, never opened. Writes a DecoDoor empty (custom props w, h, paint, solid) that
    building_post_import fills with that leaf (Door.dressing: door_py/door_set.py, built to its
    size as a working leaf is), so it is the same model as the doors players use. Frame: hinge (Godot) at the
    leaf's bottom hinge corner, mid-thickness; the leaf along local +x, turned by yaw / pitch / roll
    (lib._rot); centre (instead of hinge): where the leaf's middle goes. paint: doorpaint,
    doorpaint_red or doorpaint_green (the working doors' paints). solid: a box body round the leaf
    (ClutterCol_, as solid clutter), for one standing up where players walk. damage: the leaf's
    damage seed (door_set.py: kicked-out panels, a torn-off knob...); w x h: its doorway's own
    leaf size (a double doorway's half), so it matches the frame it came off. A leaf lying flat
    rests on its knob, its middle DOOR_DEPTH + over ZF_PLANE above the floor's top face."""
    R = _rot(yaw, pitch, roll)
    if centre is not None:
        hinge = Vector(centre) - R @ Vector((w * 0.5, h * 0.5, 0.0))
    C = Matrix(((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)))  # Godot -> Blender axes (g2b)
    o = empty(_name("DecoDoor"), tuple(hinge))
    o.matrix_world = Matrix.Translation(g2b(tuple(hinge))) @ (C @ R @ C.transposed()).to_4x4()
    o["w"], o["h"], o["paint"], o["solid"], o["damage"] = round(w, 3), round(h, 3), paint, 1 if solid else 0, damage
    S.setdefault("door_leaves", []).append([o["w"], o["h"], damage])
    return o


def glass_door(hinge, w, h, frame="chrome", yaw=0.0, pitch=0.0, roll=0.0, centre=None):
    """A glass shop door (the arcade's and corner store's kind): two stiles, three rails and a pane
    between them (the pane thinner than the frame, set mid-depth). Its frame as deco_door's: hinge
    (Godot) at its bottom hinge corner, the leaf along local +x, turned by yaw / pitch / roll;
    centre (instead of hinge) where its middle goes. A solid one: build it inside
    clutter(..., col=("hull", ("DoorFrame",)))."""
    R = _rot(yaw, pitch, roll)
    hv = Vector(centre) - R @ Vector((w * 0.5, h * 0.5, 0.0)) if centre is not None else Vector(hinge)
    P = lambda u, v: tuple(hv + R @ Vector((u, v, 0.0)))
    for (u0, u1, v0, v1) in ((0.0, 0.07, 0.0, h), (w - 0.07, w, 0.0, h), (0.07, w - 0.07, h - 0.08, h),
                             (0.07, w - 0.07, 0.0, 0.22), (0.07, w - 0.07, 0.98, 1.05)):
        obox("DoorFrame", P((u0 + u1) / 2, (v0 + v1) / 2), ((u1 - u0) / 2, (v1 - v0) / 2, 0.02), frame,
             yaw=yaw, pitch=pitch, roll=roll)
    # The pane runs into the stiles and the top and bottom rails by 1 cm (no face on a rail's plane).
    v0, v1 = 0.21, h - 0.07
    obox("DoorPane", P(w / 2, (v0 + v1) / 2), (w / 2 - 0.06, (v1 - v0) / 2, 0.005), "city_glass", yaw=yaw, pitch=pitch, roll=roll)


def door_leaf(W, a_from, a_to, h, paint="doorpaint", y=0.0, gap=0.0125, damage=1):
    """A door leaf (deco_door) standing flat against face W between a_from and a_to (hinge end at
    a_from), its deepest face decal `gap` off the face (door.glb reaches DOOR_DEPTH either side of
    its middle; its knobs go into the wall)."""
    p = Vector(W.P(a_from, y + 0.01, gap + DOOR_DEPTH))
    t = Vector(W.P(a_to, y + 0.01, gap + DOOR_DEPTH)) - p
    yaw = math.degrees(math.atan2(-t.z, t.x))
    deco_door(tuple(p), abs(a_to - a_from), h - DOOR_HEAD_GAP, paint, yaw=yaw, damage=damage)


## How far door.glb's flat face decals (kick plate, scuffs) reach from the leaf's middle plane,
## either side (its knobs reach further). A dressing door keeps them over ZF_PLANE off any surface.
DOOR_DEPTH = 0.0395


def downpipe(W, a, ytop, r=0.055, d=0.12, mk="pipe"):
    W.box("Hopper", a - 0.15, a + 0.15, ytop - 0.32, ytop - 0.08, 0.02, d + 0.12, mk)
    W.tube("Pipe", (a, ytop - 0.32, d), (a, 0.25, d), r, mk)
    W.tube("Pipe", (a, 0.25, d), (a, 0.06, d + 0.16), r, mk)
    y = ytop - 1.0
    while y > 0.6:
        W.box("Clip", a - 0.08, a + 0.08, y, y + 0.04, 0.0, d + 0.02, "pipe_dk")
        y -= 2.0


def vine(W, a, y0, height, seed, spread=0.9, leaves=3):
    """A climbing vine: a few wandering stems up the face (just off it) with leaf clusters."""
    r = rnd(seed)
    for s in range(r.randint(2, 3)):
        pa, py = a + r.uniform(-0.2, 0.2), y0
        top = y0 + height * r.uniform(0.6, 1.0)
        while py < top:
            na = pa + r.uniform(-0.3, 0.3)
            na = max(a - spread, min(a + spread, na))
            ny = py + r.uniform(0.25, 0.45)
            W.tube("Stem", (pa, py, 0.03), (na, ny, 0.03), 0.016, "stem", sides=5)
            for k in range(leaves):
                # Each leaf grows on its stem (Q1 grounding: leaves scattered up to 18 cm off the
                # stem and 11 cm off the wall floated): its middle within its own half size of a
                # point on the segment, its plane in front of the stem (front 4.6 cm).
                f = r.uniform(0.15, 1.0)
                # Depths 9 mm apart leaf to leaf on a segment (random in 4.5..6 cm, two leaves of
                # one color crossing at a near equal lean fought in Godot).
                _ld, lw, lh = r.uniform(0.045, 0.06), r.uniform(0.05, 0.08), r.uniform(0.04, 0.07)
                ld = 0.045 + 0.009 * (k % 3) + 0.003 * (s % 2)
                la = pa + (na - pa) * f + r.uniform(-0.6, 0.6) * lw
                ly = py + (ny - py) * f + r.uniform(-0.6, 0.6) * lh
                lk, lt, ln = r.choice(("leaf", "leaf2")), r.uniform(0, 90), r.uniform(-30, 30)
                ln = ln if abs(ln) >= 8.0 else math.copysign(8.0, ln)  # never near flat to a face it crosses
                W.obox("Leaf", la, ly, ld, lw, lh, 0.005, lk, tilt=lt, lean=ln)
            pa, py = na, ny


def weeds_along(W, a0, a1, seed, n=None, y=0.0):
    r = rnd(seed)
    for k in range(n if n is not None else int(abs(a1 - a0) / 1.6) + 1):
        a = r.uniform(a0, a1)
        tuft("Weeds", W.P(a, y, r.uniform(0.04, 0.18)), r.uniform(0.18, 0.45), r.randint(0, 99999))


def ragged_rects(holes, seed, ch=0.075, unit=0.11, ext=(0.1, 0.45), top_rows=(3, 6), y_from=0.45):
    """The torn-away margin round a blown-out wall hole, course by course: (a0, a1, y0, y1, left
    end outer, right end outer) strips
    of height ch, beside the hole on every course from y_from up, then a few courses over it, each
    ending a random walk of whole `unit`s (half bricks) further out, so the edge steps like
    broken brickwork. Nothing lies inside the hole (the collision opening stays as it was)."""
    r = rnd(seed)
    out = []
    eL, eR = r.uniform(*ext), r.uniform(*ext)
    top = max(h[3] for h in holes)
    y = y_from
    span = None
    while y + ch <= top + 1e-6:
        yc = y + ch / 2
        sp = [(h[0], h[1]) for h in holes if h[2] <= yc <= h[3]]
        if sp:
            span = (min(q[0] for q in sp), max(q[1] for q in sp))
            out.append((span[0] - eL, span[0], y, y + ch, True, False))
            out.append((span[1], span[1] + eR, y, y + ch, False, True))
        eL = min(max(eL + r.choice((-1, 0, 0, 1)) * unit, ext[0]), ext[1])
        eR = min(max(eR + r.choice((-1, 0, 0, 1)) * unit, ext[0]), ext[1])
        y += ch
    if span is None:
        return out
    # Over the hole: courses still hanging on, shrinking upwards; the top one in two broken pieces.
    a0, a1 = span[0] - eL, span[1] + eR
    n = r.randint(*top_rows)
    for k in range(n):
        if k == n - 1 and a1 - a0 > 4 * unit:
            m = (a0 + a1) / 2 + r.uniform(-unit, unit)
            out.append((a0, m - unit * r.randint(1, 2), y, y + ch, True, True))
            out.append((m + unit * r.randint(0, 1), a1, y, y + ch, True, True))
        else:
            out.append((a0, a1, y, y + ch, True, True))
        a0 += unit * r.randint(0, 2)
        a1 -= unit * r.randint(0, 2)
        if a1 - a0 < 2 * unit:
            break
        y += ch
    return out


def ragged_breach(W, rects, seed, kind, lip_mk, d=0.016):
    """Draws ragged_rects on face W: exposed brick courses ("brick") or lath on a dark backing
    ("lath"), a broken lip of the face's own finish along each strip's outer end, and loose
    bricks / split lath ends sticking out there. All of it on the wall face, d proud or less (the
    lips 3 cm), none in the hole."""
    r = rnd(seed)
    for (a0, a1, y0, y1, _ol, _or) in rects:
        if kind == "brick":
            W.box("ExposedBrick", a0, a1, y0, y1, 0.0, d, "city_brick")
        else:
            W.box("LathGap", a0, a1, y0, y1, 0.0, 0.008, "pipe_dk")  # 8 mm: at 6 mm it sat on the zf plane off the face
            W.box("Lath", a0, a1, y0 + (y1 - y0) * 0.2, y1 - (y1 - y0) * 0.2, 0.008, d, "city_wood")
    # The outer ends (an end on the hole's edge is the opening itself: nothing goes there).
    for (a0, a1, y0, y1, ol, orr) in rects:
        for (end, sgn, outer) in ((a0, -1, ol), (a1, 1, orr)):
            if not outer:
                continue
            # A lip of the finish torn up along the edge, just outside the strip, on the bare face.
            l0, l1 = (end, end + 0.05) if sgn > 0 else (end - 0.05, end)
            W.box("BrokenLip", l0, l1, y0 - 0.005, y1 + 0.005, 0.0, 0.03, lip_mk)
            if r.random() < 0.35:
                if kind == "brick":
                    W.obox("LooseBrick", end - sgn * 0.08, (y0 + y1) / 2, d + 0.03, 0.1, 0.032, 0.03,
                           r.choice(("brick", "brick_dk")), tilt=r.uniform(-14, 14))
                else:
                    W.obox("SplitLath", end + sgn * 0.02, (y0 + y1) / 2 + r.uniform(-0.01, 0.01), d + 0.012, 0.09, 0.012, 0.006,
                           "city_wood", tilt=sgn * r.uniform(8, 25))
    return rects


def rubble(c, rad, seed, n=8, h=0.3, mk="rubble", bricks=6, name="Rubble", separate=False):
    """A low heap of chunks and loose bricks round c (Godot), never taller than h. It is a solid
    clutter piece (task CC): a walkable low mound over its chunks (FloorClutterCol_<name>_<n>, on
    L_FLOOR); the loose bricks round it stay walk-through. separate=True keeps it its own
    Clutter_<name>_<n> mesh (the Task 6 yard and lot heaps); otherwise it joins SM_<name>."""
    with clutter(name, col=("mound", ("Rubble",), c[1]), separate=separate):
        _rubble(c, rad, seed, n, h, mk, bricks)


def _rubble(c, rad, seed, n, h, mk, bricks):
    r = rnd(seed)
    for k in range(n):
        ang, dist = r.uniform(0, 2 * math.pi), rad * math.sqrt(r.random())
        p = (c[0] + dist * math.cos(ang), c[1], c[2] + dist * math.sin(ang))
        s = r.uniform(0.12, 0.3) * (1.0 - 0.5 * dist / max(rad, 0.01))
        blob("Rubble", p, s, r.choice((mk, "concrete", "brick_dk")), r.randint(0, 99999), squash=min(0.9, h / max(s, 0.01)))
    for k in range(bricks):
        ang, dist = r.uniform(0, 2 * math.pi), rad * 1.2 * math.sqrt(r.random())
        p = (c[0] + dist * math.cos(ang), c[1] + 0.04, c[2] + dist * math.sin(ang))
        obox("Brick", p, (0.11, 0.035, 0.055), r.choice(("brick", "brick_dk")), yaw=r.uniform(0, 180), roll=r.uniform(-15, 15))


# ---------------------------------------------------------------------------- interior lights (V2)
def fixture_light(kind, c, state="on", shop=False, shadow=False, energy=None, rng=None):
    """An empty Light_<kind>_<n> at Godot c, in a fixture: building_post_import turns it into an
    OmniLight3D in tod_interior (kind "tube" a fluorescent, "bulb" a ceiling bulb or pendant,
    "lamp" a desk lamp; state "on", "flicker" (FlickerLight) or "blink" (BlinkLight, a dying
    tube); shop: also tod_shop, on by day; shadow: one of the few that cast one). A dead fixture
    gets none."""
    o = empty(_name("Light_" + kind), c)
    o["kind"], o["state"], o["shop"], o["shadow"] = kind, state, 1 if shop else 0, 1 if shadow else 0
    if energy is not None:
        o["energy"] = energy
    if rng is not None:
        o["range"] = rng
    S.setdefault("lights", []).append([kind, state, round(c[0], 3), round(c[1], 3), round(c[2], 3)])
    return o


def light_over(kind, pts, state="on", drop=0.25, **kw):
    """One light for a room's live fittings pts (Godot centres of their tops): in the fitting
    nearest their middle, `drop` under its top (in it: prop_audit's light_source wants a light
    within 0.3 m of its fixture), its range covering the room. None when pts is empty (every
    fitting dead: a dark room)."""
    if not pts:
        return None
    n = len(pts)
    m = (sum(p[0] for p in pts) / n, sum(p[2] for p in pts) / n)
    q = min(pts, key=lambda p: (p[0] - m[0]) ** 2 + (p[2] - m[1]) ** 2)
    return fixture_light(kind, (q[0], q[1] - drop, q[2]), state, **kw)


def furniture_xf(name, node):
    """The scene-local -> world map of props/buildings/<name>.tscn's Furniture child `node`
    (Godot serialises a basis by rows): a function of a point in that piece's own frame."""
    import re
    txt = open(ROOT + "props/buildings/%s.tscn" % name, encoding="utf-8").read()
    m = re.search(r'\[node name="%s" parent="Furniture"[^\]]*\]\n(?:[^\[]*?)transform = Transform3D\(([^)]*)\)' % node, txt)
    v = [float(x) for x in m.group(1).split(",")]
    ox, oy, oz = S["O"]

    def f(p):
        return (v[0] * p[0] + v[1] * p[1] + v[2] * p[2] + v[9] + ox,
                v[3] * p[0] + v[4] * p[1] + v[5] * p[2] + v[10] + oy,
                v[6] * p[0] + v[7] * p[1] + v[8] * p[2] + v[11] + oz)
    return f


def desk_lamp(xf, lx, lz, top=0.79, shade="green_paint", state="on", reach=0.2):
    """An angled desk lamp standing on a furniture top at (lx, top, lz) in that piece's frame xf
    (furniture_xf), its arm reaching +z (the kit desks' sitting side): a round base, a post, the
    arm, a conical shade with the bulb in its mouth. Visual only, under 0.5 m. Its light sits in
    the shade's mouth."""
    def P(x, y, z):
        return xf((lx + x, top + y, lz + z))
    ring = lambda r, y, z=0.0, n=10: [P(r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    _hull("LampBase", ring(0.075, 0.0) + ring(0.07, 0.022), "steel_dk", False)
    tube("LampPost", P(0.0, 0.02, 0.0), P(0.0, 0.34, 0.03), 0.009, "steel_dk", 6)
    tube("LampArm", P(0.0, 0.34, 0.03), P(0.0, 0.31, reach), 0.008, "steel_dk", 6)
    _hull("LampShade", ring(0.03, 0.33, reach, 8) + ring(0.085, 0.23, reach, 10), shade, False)
    ball("LampBulb", P(0.0, 0.255, reach), 0.028, "bulb_dead" if state == "dead" else "bulb", rings=3, sides=8)
    if state != "dead":
        fixture_light("lamp", P(0.0, 0.2, reach), state)


def tube_light(c, length, axis, seed, dead=False, hang=0.0):
    """A surface fluorescent fitting under a ceiling (c = centre of its top, Godot), along axis
    "x" or "z"; `hang` drops one end (a fitting come loose, degrees)."""
    hx, hz = (length / 2, 0.14) if axis == "x" else (0.14, length / 2)
    piv = (c[0] - hx, c[1], c[2]) if axis == "x" else (c[0], c[1], c[2] - hz)
    kw = dict(roll=-hang) if axis == "x" else dict(pitch=hang)
    obox("Fixture", (c[0], c[1] - 0.045, c[2]), (hx, 0.045, hz), "fixture", pivot=piv, **kw)
    obox("Tube", (c[0], c[1] - 0.1, c[2]), (hx * 0.92, 0.012, hz * 0.6), "bulb_dead" if dead else "tube", pivot=piv, **kw)


def ac_unit(W, a, y, seed, d0=0.0):
    """A window / wall air conditioner sticking out of the face: casing, louvres, rusty drip."""
    r = rnd(seed)
    with clutter("WindowAC", col=("box", ("AC", "ACFin")), separate=False):  # solid (task CC)
        W.box("AC", a - 0.36, a + 0.36, y, y + 0.46, d0, d0 + 0.5, "ac")
        for k in range(5):
            yy = y + 0.07 + k * 0.075
            W.box("ACFin", a - 0.3, a + 0.3, yy, yy + 0.025, d0 + 0.5, d0 + 0.52, "steel_dk")
    W.box("ACBracket", a - 0.32, a - 0.28, y - 0.25, y, 0.0, d0 + 0.42, "rust")
    W.box("ACBracket", a + 0.28, a + 0.32, y - 0.25, y, 0.0, d0 + 0.42, "rust")
    W.decal("ACDrip", a - 0.12, a + 0.12, y - 1.4 - r.uniform(0, 0.6), y - 0.02, "city_grime")


def plaque(W, a, y, w, h, mk="gold", d=0.0):
    W.box("Plaque", a - w / 2, a + w / 2, y - h / 2, y + h / 2, d, d + 0.02, mk)


def clock(W, a, y, r=0.32, d=0.0):
    pts = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        pts += [(a + r * math.cos(t), y + r * math.sin(t), d), (a + r * math.cos(t), y + r * math.sin(t), d + 0.06)]
    W.pts("Clock", pts, "white")
    pts = []
    for i in range(16):
        t = 2 * math.pi * i / 16
        pts += [(a + (r + 0.04) * math.cos(t), y + (r + 0.04) * math.sin(t), d), (a + (r + 0.04) * math.cos(t), y + (r + 0.04) * math.sin(t), d + 0.045)]
    W.pts("ClockRim", pts, "black")
    W.obox("Hand", a + 0.08, y + 0.06, d + 0.07, 0.11, 0.012, 0.004, "black", tilt=30)
    W.obox("Hand", a - 0.02, y - 0.1, d + 0.078, 0.012, 0.15, 0.004, "black", tilt=12)


def ring(base, c, r0, r1, y0, y1, mk, n=24):
    """A flat ring (a painted circle) on the ground: one mesh of n quads plus its rims (not a hull:
    the ring is concave)."""
    bm = bmesh.new()
    vs = []
    for i in range(n):
        t = 2 * math.pi * i / n
        vs.append([bm.verts.new(g2b((c[0] + r * math.cos(t), y, c[1] + r * math.sin(t)))) for (r, y) in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))])
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(base)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(mk))
    ob = bpy.data.objects.new(base, me)
    S["coll"].objects.link(ob)
    return ob


def stairs(axis, l0, l1, s0, s1, y0, y1, mk="city_concrete", nose="steel_dk", rise=0.2):
    """Visible steps over a walkable ramp (collision stays the smooth ramp): runs along axis from
    s0 (height y0) to s1 (y1), lane l0..l1 across. Each tread sits at the ramp's height at its
    middle, so feet stay within half a riser of the steps; a steel nosing on each front edge."""
    n = max(1, int(round(abs(y1 - y0) / rise)))
    lo = min(y0, y1)
    sg = 1.0 if s1 > s0 else -1.0
    for i in range(n):
        ta, tb = i / n, (i + 1) / n
        sa, sb = s0 + (s1 - s0) * ta, s0 + (s1 - s0) * tb
        top = y0 + (y1 - y0) * (ta + tb) / 2
        e0, e1 = sorted((sa - 0.012 * sg, sa + 0.04 * sg))
        a, b = min(sa, sb), max(sa, sb)
        if axis == "z":
            box("Step", l0, l1, lo, top, a, b, mk, collide=False)
            box("Nosing", l0 + 0.03, l1 - 0.03, top - 0.025, top + 0.008, e0, e1, nose, collide=False)
        else:
            box("Step", a, b, lo, top, l0, l1, mk, collide=False)
            box("Nosing", e0, e1, top - 0.025, top + 0.008, l0 + 0.03, l1 - 0.03, nose, collide=False)


def rbox(base, x0, x1, y0, y1, z0, z1, r, mk, seg=3):
    """A box with rounded edges and corners (convex: one hull)."""
    pts = []
    for (sx, cx) in ((-1, x0 + r), (1, x1 - r)):
        for (sy, cy) in ((-1, y0 + r), (1, y1 - r)):
            for (sz, cz) in ((-1, z0 + r), (1, z1 - r)):
                for a in range(seg + 1):
                    for b in range(seg + 1):
                        th, ph = (math.pi / 2) * a / seg, (math.pi / 2) * b / seg
                        pts.append((cx + sx * r * math.cos(th) * math.cos(ph), cy + sy * r * math.sin(th), cz + sz * r * math.cos(th) * math.sin(ph)))
    return _hull(base, pts, mk, False)


# ---------------------------------------------------------------------------- roof / yard clutter
class clutter:
    """Groups what is built inside `with clutter("ACUnit", col=...):` (ruling R23, task CC).
    separate=True (the Task 6 buildings) joins the group into its own Clutter_<name>_<n> mesh
    apart from SM_<name>; separate=False leaves it in SM_<name> (the school's and library's pieces,
    so their draw calls do not change). col gives the piece collision, one convex body per piece
    built from the group's finished vertices (after the z-fight pass): (kind, bases), kind "fixed"
    (bases = the box x0, x1, y0, y1, z0, z1 itself, for hand-shaped pieces that keep an old body), "box"
    (the axis-aligned box round them), "hull" (their convex hull) or "mound" (a rubble heap: the
    hull of its chunks above the ground plus their footprint at the ground, a walkable low top on
    L_FLOOR; col = ("mound", bases, ground y)); bases = the piece base names (Chimney, ChimneyCap...) the shape is made of, or None
    for all (thin bits such as pipes, brackets, arms and loose bricks are left out by naming the
    rest). The body is ClutterCol_<name>_<n>-convcolonly (L_WALL by building_post_import's name
    rule, no_wallrun by the street props' size rule) or FloorClutterCol_<name>_<n>-convcolonly for a
    mound. col=None: walk-through (smaller than CLUTTER_SOLID_MIN and nothing a player expects to
    block)."""

    def __init__(self, name, col=None, separate=True):
        self.name = name
        self.col = col
        self.separate = separate

    def __enter__(self):
        self.before = set(bpy.data.objects.keys())
        return self

    def __exit__(self, *exc):
        S.setdefault("clutter", []).append((self.name, [n for n in bpy.data.objects.keys() if n not in self.before],
                                             self.col, self.separate))
        return False


CLUTTER_SOLID_MIN = 0.5  # m, a piece's largest dimension from which it is solid (task CC)


def _base_of(nm):
    """Rubble_12 / Rubble_12.001 / V_Tank -> Rubble / Tank (the name lib._name() was given)."""
    import re
    return re.sub(r"(_\d+)?(\.\d+)?$", "", nm)


def _group_points(objs, bases):
    pts = []
    for o in objs:
        if bases is not None and _base_of(o.name) not in bases:
            continue
        for v in o.data.vertices:
            pts.append(tuple(b2g(o.matrix_world @ v.co)))
    return pts


def _clutter_collision():
    """One collision body per solid clutter piece (see clutter). Returns [(body name, kind,
    size (x, y, z), centre)] for the report."""
    out, count = [], {}
    for (nm, names, col, _sep) in S.get("clutter", []):
        objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects and bpy.data.objects[n].type == "MESH"
                and len(bpy.data.objects[n].data.polygons)]
        if not objs:
            continue
        count[nm] = count.get(nm, 0) + 1
        if col is None:
            continue
        kind, bases = col[0], col[1]
        if kind == "fixed":   # the body is given: bases = (x0, x1, y0, y1, z0, z1)
            pts = [(x, y, z) for x in bases[0:2] for y in bases[2:4] for z in bases[4:6]]
            bases = None
        else:
            pts = _group_points(objs, bases)
        if len(pts) < 4:
            raise ValueError("clutter %s_%d: no vertices for its collision (bases %s)" % (nm, count[nm], bases))
        if kind == "box":
            lo = [min(p[i] for p in pts) for i in range(3)]
            hi = [max(p[i] for p in pts) for i in range(3)]
            pts = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
        elif kind == "mound":
            # Its chunks' points above the ground, plus their footprint at the ground: a low hull
            # that rises from the floor (no lip to catch a foot) to the chunk tops.
            ground = col[2]
            pts = [p for p in pts if p[1] >= ground] + [(p[0], ground, p[2]) for p in pts]
        elif kind not in ("hull", "fixed"):
            raise ValueError("clutter %s: unknown collision kind %s" % (nm, kind))
        body = ("FloorClutterCol_%s_%d" if kind == "mound" else "ClutterCol_%s_%d") % (nm, count[nm])
        ob = hull("ClutterColTmp", pts, "ac", collide=False)
        ob.data.materials.clear()
        ob.name = body + "-convcolonly"
        ob.data.name = body
        ob.display_type = "WIRE"
        ob.hide_render = True
        xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
        size = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
        ctr = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2)
        out.append((body, kind, tuple(round(q, 2) for q in size), tuple(round(q, 2) for q in ctr)))
    return out


def _join(objs, name):
    if len(objs) > 1:
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
        with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=objs[0],
                                       selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    o = objs[0]
    o.name = name
    o.data.name = name
    for k in ("shell", "base", "hand"):
        if k in o.keys():
            del o[k]
    return o


def _clutter_groups():
    """[(Clutter_<name>_<n>, [live objects])] from S["clutter"] (pieces the z-fight pass dropped
    are skipped)."""
    out, count = [], {}
    for (nm, names, _col, separate) in S.get("clutter", []):
        objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects and bpy.data.objects[n].type == "MESH"
                and len(bpy.data.objects[n].data.polygons)]
        if not objs:
            continue
        count[nm] = count.get(nm, 0) + 1
        if separate:
            out.append(("Clutter_%s_%d" % (nm, count[nm]), objs))
    return out


# ---------------------------------------------------------------------------- finish
def finish_detail(name):
    """zf cleanup over the visible pieces, join them into SM_<name>, box UVs, save the .blend and
    export the .glb (no images). Returns the triangle count."""
    for o in bpy.data.objects:
        if o.name.endswith("colonly"):
            o.display_type = "WIRE"
            o.hide_render = True
    # Hand-shaped pieces (hand_py/bldkit.py, marked "hand") stay out of the z-fight pass, which would
    # bend their skins; hand_flush() has listed theirs.
    is_vis = lambda o: o.type == "MESH" and not o.name.endswith("colonly") and "hand" not in o.keys()
    vis = [o for o in bpy.data.objects if is_vis(o)]
    triangulate(vis)
    zf_delete_ground_faces(vis)
    if globals().get("ZF_DEBUG") == 2:
        return 0  # stop before the passes, to inspect what the generator laid flush
    # Per object, and per material within an object: Godot draws each material of the joined
    # mesh as its own surface, so two materials' flush faces fight too. (Not after the join: there
    # one material's piece spans the building, and sinking one face drags every coplanar face.)
    pushed = zf_resolve(vis, passes=20, split_materials=True, joined=True)
    for _round in range(6):
        log = []
        left = zf_resolve(vis, passes=1, log=log, split_materials=True, joined=True)
        if not left:
            break
        pushed += left
        # A nail head caught between two planks' faces 6 mm apart can move neither way: drop it.
        for nm in sorted({e.split()[1].rsplit("#", 1)[0] for e in log}):
            ob = bpy.data.objects.get(nm)
            if ob is not None and max(ob.dimensions) < 0.05:
                bpy.data.objects.remove(ob)
        vis = [o for o in bpy.data.objects if is_vis(o)]
    if left:
        # Never export a model that still fights (or whose pass gave up): fix the generator.
        msg = "%s: %d flush face pairs left after the z-fight passes (%s)" % (name, left, ", ".join(log))
        if not globals().get("ZF_UNGUARDED"):
            raise ZFError(msg)
        print("WARNING (unguarded) " + msg)
    if globals().get("ZF_DEBUG"):
        return 0  # leave the pieces unjoined for inspection
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly") and not len(o.data.polygons)]:
        bpy.data.objects.remove(o)
    S["floats"] = float_report(name)
    # Solid clutter (task CC): one convex body per piece, from its finished vertices.
    S["clutter_cols"] = _clutter_collision()
    for (bn, kind, size, ctr) in S["clutter_cols"]:
        print("CLUTTERCOL %s %s %.2f x %.2f x %.2f m (x, y, z), centre %s" % (bn, kind, size[0], size[1], size[2], ctr))
    smooth_pieces([o for o in bpy.data.objects if is_vis(o)])
    groups = _clutter_groups()
    in_clutter = {x.name for (_n, objs) in groups for x in objs}
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly") and o.name not in in_clutter]
    clutter_objs = []
    for (cn, objs) in groups:
        c = _join(objs, cn)
        flatten_colors(c)
        _box_uvs(c)
        clutter_objs.append(c)
    # V2: the glass (panes, shards) is its own mesh, Glass_<name>: building_post_import turns its
    # shadow off (light comes in through the panes) and the transparent pass sorts it apart.
    glass = [g for g in vis if len(g.data.materials) and all(m is not None and m.name.startswith("city_glass") for m in g.data.materials)]
    vis = [g for g in vis if g not in glass]
    glass_tris = 0
    if glass:
        go = _join(glass, "Glass_" + name)
        _box_uvs(go)
        glass_tris = sum(len(p.vertices) - 2 for p in go.data.polygons)
    o = _join(vis, "SM_" + name)
    flatten_colors(o)
    _box_uvs(o)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons) + glass_tris
    holes = []      # the boarded windows' openings, as boxes: solid for players, open to shots
    for (W, a0, a1, y0, y1, t) in S.get("board_gaps", ()):
        p, q = g2b(W.P(a0, y0, 0.001)), g2b(W.P(a1, y1, -t - 0.001))
        holes.append(([min(p[k], q[k]) for k in range(3)], [max(p[k], q[k]) for k in range(3)]))
    fit_bodies([o] + clutter_objs, "ClutterCol")
    shot_shapes([o] + clutter_objs + ([go] if glass else []), holes)
    tris += close_backs([o] + clutter_objs)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    S["clutter_report"] = []
    for c in clutter_objs:
        d = c.dimensions
        ct = sum(len(p.vertices) - 2 for p in c.data.polygons)
        tris += ct
        S["clutter_report"].append((c.name, round(d.x, 2), round(d.z, 2), round(d.y, 2), ct))
        print("CLUTTER %s %.2f x %.2f x %.2f m (x, y, z), %d tris, centre %s" % (c.name, d.x, d.z, d.y, ct, tuple(round(q, 2) for q in b2g(sum((c.matrix_world @ Vector(b) for b in c.bound_box), Vector()) / 8))))
    # The frame, sill, lintel and architrave fronts, for building_contract_check (Godot world
    # coordinates as built, origin S["O"]; the .glb's local space is these minus the origin).
    for (st, (so, rec)) in zip(DOOR_STYLES.get(name, ()), S.get("door_slots", [])):
        so["style"] = rec[3] = st
    import json
    pdir = ROOT + "assets/source/buildings/proud/"
    os.makedirs(pdir, exist_ok=True)
    with open(pdir + name + ".json", "w", encoding="utf-8") as fh:
        json.dump({"origin": list(S["O"]), "faces": [[q if isinstance(q, str) else round(q, 4) for q in e]
                                                     for e in S.get("proud", [])],
                   "openings": [[q if isinstance(q, str) else round(q, 4) for q in e] for e in S.get("openings", [])],
                   "lights": S.get("lights", []),
                   "door_leaves": S.get("door_leaves", []),
                   "skylights": S.get("skylights", [])},
                  fh, indent=0)
    blend = ROOT + "assets/source/buildings/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/buildings/%s.glb" % name, export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")  # vcol_flat's colors
                                  # ("MATERIAL" wrote them all white)
    check_glb(ROOT + "assets/models/buildings/%s.glb" % name)
    cols = [x for x in bpy.data.objects if x.name.endswith("colonly")]
    print("%s: %d tris, %d materials, %d collision bodies, %d z-fight pushes" % (name, tris, len(o.data.materials), len(cols), pushed))
    return tris
