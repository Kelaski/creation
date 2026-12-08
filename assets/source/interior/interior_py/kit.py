# Interior furniture kit (small-arena buildings, Task 4): twelve chunky, hand-painted, decayed TF2-style
# pieces, each saved as assets/source/interior/<name>.blend and exported to
# assets/models/interior/<name>.glb (imported with assets/models/interior/interior_post_import.gd).
# Frame: Godot coordinates (x right, y up), origin at the base center, front towards -Z.
# Materials named city_<name> are the shared res://assets/materials/city/<name>.tres (swapped in at
# import; here they get the same texture box-projected so the Blender render matches); the .glb
# carries no images. Everything else is a flat painted color (a style kit swatch, baked with its
# painted shading into vertex colors on vcol_flat: use_kit.py) or an emissive.
# Collision: invisible <Name>-convcolonly boxes (Godot drops the mesh, keeps the StaticBody3D).
# The visible pieces are joined into one mesh per piece (one draw call per material).
# Run: exec(open(".../kit.py").read()); build_all()   (or build("sofa"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
exec(open(ROOT + "assets/source/style/use_kit.py").read())  # palette names and painted shading
import os

KIT = ["lockers", "bleachers", "teacher_desk", "school_desk", "arcade_cabinet", "shelf", "counter",
       "sofa", "fridge", "wardrobe", "bookcase", "kitchen_counter", "shelf_looted",
       "teller_counter", "vault_shelf", "reading_table", "card_catalog",
       "theater_seats", "ticket_booth", "popcorn_counter",
       "mall_kiosk", "mall_bench", "mall_planter", "food_table", "clothes_rack",
       "club_bar", "dj_booth", "club_speaker", "club_booth", "club_table",
       "candy_cab", "candy_cab_pink", "candy_cab_yellow", "racer_cab", "claw_machine", "air_hockey", "prize_counter",
       "pay_station", "barrier_gate"]

# Shared city materials: texture, uv scale (tiles per meter), tint -- kept equal to the .tres files.
CITY = {
    "brick": ("brick", 0.5, (1, 1, 1)), "plaster": ("plaster", 0.5, (1, 1, 1)),
    "boards": ("boards", 0.5, (1, 1, 1)), "concrete": ("concrete", 0.5, (1, 1, 1)),
    "wood": ("boards", 0.45, (1.0, 0.95, 0.9)), "wood_dark": ("boards", 0.45, (0.55, 0.45, 0.4)),
    "metal_paint": ("concrete", 1.5, (0.55, 0.78, 0.70)), "enamel": ("plaster", 1.5, (1.0, 0.98, 0.92)),
    "fabric": ("plaster", 2.0, (0.88, 0.58, 0.24)),
    # Q2 wood family (furniture is not floor planks): grain for desks, counters, bookcases and
    # wardrobes, painted and chipped boards for cabinets and benches, plywood for backs and boarding.
    "oak": ("oak", 1.0, (1, 1, 1)), "walnut": ("walnut", 1.0, (1, 1, 1)),
    "paintwood": ("paintwood", 1.0, (1.0, 0.97, 0.9)), "paintwood_green": ("paintwood", 1.0, (0.42, 0.62, 0.45)),
    "paintwood_red": ("paintwood", 1.0, (0.85, 0.36, 0.28)), "plywood": ("plywood", 0.8, (1, 1, 1)),
    "stone": ("concrete", 0.5, (0.98, 0.88, 0.70)),
    "marble": ("marble", 0.5, (1.0, 0.98, 0.94)), "marble_green": ("marble", 0.5, (0.30, 0.46, 0.38)),  # the Roman buildings
    "vault_steel": ("steel", 0.5, (0.56, 0.62, 0.68)),
    "panel_teal": ("metal", 0.3, (0.26, 0.66, 0.68)), "panel_orange": ("metal", 0.3, (0.98, 0.52, 0.28)),  # the modern buildings
    "panel_white": ("metal", 0.3, (0.96, 0.95, 0.90)), "panel_gray": ("metal", 0.3, (0.44, 0.48, 0.53)),
    "panel_dark": ("metal", 0.3, (0.20, 0.19, 0.28)), "panel_purple": ("metal", 0.3, (0.52, 0.28, 0.72)),  # the nightclub
    "velvet": ("plaster", 2.0, (0.60, 0.16, 0.44)), "tile_black": ("tile", 1.0, (0.24, 0.22, 0.32)), "plaster_night": ("plaster", 0.5, (0.62, 0.52, 0.84)),
    "panel_blue": ("metal", 0.3, (0.20, 0.44, 0.90)), "panel_yellow": ("metal", 0.3, (1.0, 0.80, 0.20)), "panel_pink": ("metal", 0.3, (0.98, 0.40, 0.62)),  # the modern arcade
    "carpet_blue": ("plaster", 2.0, (0.25, 0.30, 0.62)),
    "doorpaint": ("doorpaint", 1.0, (1.0, 0.97, 0.9)),  # a working door's leaf: smooth paint, no plank seams
    "tile_teal": ("plaster", 1.0, (0.50, 0.78, 0.78)),  # V2: the fountain basin's lining
}
COLORS.update(roles({
    "chrome": "chrome", "rubber": "rubber", "formica": "wall_mustard", "red": "red", "orange": "orange",
    "purple": "purple", "pink": "pink", "yellow": "yellow", "blue": "blue", "green": "green",
    "beige": "wall_cream", "cream": "trim_white", "tile": "chrome", "paper": "paper", "brass": "brass",
    "book_r": "red_dk", "book_b": "denim", "book_g": "green_dk", "book_y": "brass", "book_br": "wood_dk",
    "cardboard": "cardboard", "gold_bar": "amber", "gold": "brass", "green_tin": "trim_green",
    "mould": "moss", "glass": "sky", "denim": "denim",
}))
EMIT.update(roles({
    "screen": "exit_green", "marquee": "lamp_warm", "coin": "neon_red", "fridge_light": "tube_cool",
    "register": "exit_green",
}))
# Per fixture (Q1 fix round, I5): at 3 the screen and marquee burnt out to white and hid their art.
EMIT_STRENGTH.update({"screen": 0.9, "marquee": 1.3, "coin": 1.0, "fridge_light": 1.2, "register": 1.4})
EMIT_STRENGTH.update({"neon_pink": 1.4, "neon_cyan": 1.3})
EMIT.update(roles({"screen_dark": "navy"}))  # a lit screen's empty part
EMIT_STRENGTH.update({"screen_dark": 0.6})


# Untextured shared materials (V2): city_<name> placeholders whose .tres is transparent or glossy
# (glass, water) -- here a flat preview color, alpha and roughness; swapped at import as any city_*.
PLAIN = {
    "glass": ((0.62, 0.78, 0.80), 0.25, 0.05), "glass_dirty": ((0.48, 0.56, 0.50), 0.45, 0.3),
    "glass_lit": ((1.0, 0.78, 0.45), 0.55, 0.1), "water": ((0.20, 0.42, 0.45), 0.8, 0.05),
}


def _city_mat(key):
    name = key  # "city_<name>"
    if key[5:] in PLAIN:
        c, alpha, rough = PLAIN[key[5:]]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
        bsdf.inputs["Alpha"].default_value = alpha
        bsdf.inputs["Roughness"].default_value = rough
        m.diffuse_color = (c[0], c[1], c[2], alpha)
        return m
    tex, sc, tint = CITY[key[5:]]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (sc, sc, sc)
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(ROOT + "assets/textures/city/%s.png" % tex, check_existing=True)
    im.projection = "BOX"
    im.projection_blend = 0.25
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    nt.links.new(im.outputs["Color"], mul.inputs[6])
    mul.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
    nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = (tint[0] * 0.7, tint[1] * 0.6, tint[2] * 0.5, 1.0)
    return m


_lib_mat = mat


def mat(key):
    if key.startswith("city_"):
        if key not in S["mats"]:
            S["mats"][key] = _city_mat(key)
        return S["mats"][key]
    return _lib_mat(key)


def ob(base, c, h, mkey, **kw):
    """obox, plus `spin`: the piece's own (yaw, pitch, roll) about its centre, applied before the
    yaw/pitch/roll about `pivot` (a sticker turned on a door that then swings on its hinge)."""
    spin = kw.pop("spin", None)
    if spin is None:
        return obox(base, c, h, mkey, **kw)
    R1 = _rot(*spin)
    R2 = _rot(kw.get("yaw", 0.0), kw.get("pitch", 0.0), kw.get("roll", 0.0))
    pv = Vector(kw["pivot"]) if kw.get("pivot") is not None else Vector(c)
    cv = Vector(c)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = cv + R1 @ Vector((sx * h[0], sy * h[1], sz * h[2]))
                pts.append(tuple(pv + R2 @ (q - pv)))
    return _hull(base, pts, mkey, kw.get("collide", False))


def cyl(base, x, y0, y1, z, r, mkey, sides=10):
    return tube(base, (x, y0, z), (x, y1, z), r, mkey, sides)


def colbox(i, x0, x1, y0, y1, z0, z1):
    """Invisible collision box: Collision<i>-convcolonly."""
    return colhull(i, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def colhull(i, pts):
    """Invisible convex collision body: Collision<i>-convcolonly."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(g2b(p))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    me = bpy.data.meshes.new("Collision%d" % i)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Collision%s-convcolonly" % ("" if i == 0 else str(i)), me)
    S["coll"].objects.link(o)
    return o


def rng(seed):
    return random.Random(seed)


# ------------------------------------------------------------------------------------------------
def lockers():
    """A bank of four school lockers: vents, lift handles, number plates, one door kicked ajar
    with a jacket inside, one buckled; rust at the feet, a ball and a box left on top."""
    W, H, D = 1.2, 1.9, 0.25
    ob("Plinth", (0, 0.05, 0.02), (1.17, 0.05, 0.22), "black")
    for s in (-1, 1):
        ob("Side", (s * 1.185, 1.0, 0), (0.015, 0.9, 0.25), "city_metal_paint")
    ob("Top", (0, 1.885, 0), (1.21, 0.015, 0.26), "city_metal_paint")
    ob("TopLip", (0, 1.86, -0.255), (1.2, 0.025, 0.008), "steel_dk")
    ob("Back", (0, 1.0, 0.235), (1.17, 0.9, 0.012), "city_metal_paint")
    for x in (-0.6, 0.0, 0.6):
        ob("Divider", (x, 1.0, 0.0), (0.012, 0.88, 0.23), "steel_dk")
    r = rng(3)
    for i in range(4):
        cx = -0.9 + 0.6 * i
        hinge = (cx - 0.285, 1.0, -0.24)
        yaw = 9.0 if i == 2 else 0.0
        pitch = -2.5 if i == 3 else 0.0
        kw = dict(yaw=yaw, pitch=pitch, pivot=hinge if i == 2 else (cx, 0.12, -0.24))
        ob("Door", (cx, 1.0, -0.24), (0.282, 0.88, 0.012), "city_metal_paint", **kw)
        ob("DoorPanel", (cx, 0.75, -0.256), (0.22, 0.42, 0.004), "city_metal_paint", **kw)
        for k in range(4):
            ob("Vent", (cx, 1.58 + k * 0.055, -0.256), (0.17, 0.009, 0.006), "black", **kw)
        ob("Handle", (cx + 0.21, 1.02, -0.284), (0.022, 0.075, 0.014), "chrome", **kw)
        ob("HandlePlate", (cx + 0.21, 1.02, -0.264), (0.032, 0.11, 0.004), "steel_dk", **kw)
        ob("Number", (cx, 1.48, -0.257), (0.055, 0.03, 0.003), "white", **kw)
        ob("NumberInk", (cx, 1.48, -0.262), (0.03, 0.012, 0.002), "black", **kw)
        ob("Rust", (cx + r.uniform(-0.12, 0.12), 0.24, -0.258), (r.uniform(0.06, 0.14), r.uniform(0.04, 0.08), 0.003), "rust", spin=(0, 0, r.uniform(-10, 10)), **kw)
        for hy in (0.35, 1.65):
            cyl("Hinge", cx - 0.283, hy - 0.05, hy + 0.05, -0.252, 0.012, "steel_dk", 6)
    # The open locker: dark inside, a hat shelf, a jacket on the hook, a sneaker.
    ob("Inside", (0.3, 1.0, 0.215), (0.28, 0.86, 0.005), "dark")
    ob("Shelf", (0.3, 1.62, 0.0), (0.28, 0.01, 0.22), "steel")
    _hull("Jacket", [(0.18, 1.5, 0.0), (0.42, 1.5, 0.02), (0.15, 0.95, -0.08), (0.45, 0.95, -0.05), (0.3, 1.55, 0.1), (0.3, 0.9, 0.1), (0.22, 1.2, -0.12)], "denim", False)
    tube("CoatHook", (0.3, 1.5, 0.21), (0.3, 1.56, 0.09), 0.008, "chrome", 6)  # the jacket's loop hangs on it (Q2)
    ob("Sneaker", (0.32, 0.17, -0.05), (0.06, 0.05, 0.13), "white", yaw=20)
    ob("Sole", (0.32, 0.125, -0.05), (0.072, 0.015, 0.145), "red", yaw=20)  # 1 cm proud all round (Q2: was a 5 mm chase)
    ob("Laces", (0.32, 0.225, -0.1), (0.035, 0.006, 0.05), "white", yaw=20)
    # Graffiti tag and a taped notice on the first doors; a dent on the buckled one.
    for k in range(5):
        ob("Tag", (-0.95 + k * 0.05, 1.15 + (k % 2) * 0.05, -0.258), (0.035, 0.008, 0.002), "pink", roll=40 - k * 22)
    ob("Notice", (-0.3, 1.25, -0.257), (0.1, 0.13, 0.002), "paper", roll=7)
    ob("Tape", (-0.31, 1.385, -0.26), (0.04, 0.012, 0.002), "beige", roll=7)
    ball("Dent", (0.9, 0.7, -0.24), 0.07, "steel_dk")
    # On top: a scuffed basketball and a box of lost property.
    ball("Ball", (0.75, 2.02, 0.0), 0.12, "orange", 5, 12)
    # Q2 detail: padlocks on two latches, a scuffed kick line, stickers on the top lip.
    for cx in (-0.9, 0.9):
        kw = dict(pitch=-2.5, pivot=(cx, 0.12, -0.24)) if cx > 0 else {}
        ob("LockHasp", (cx + 0.21, 0.92, -0.3), (0.012, 0.02, 0.014), "chrome", **kw)
        ob("Padlock", (cx + 0.21, 0.86, -0.305), (0.028, 0.035, 0.012), "brass", **kw)
    for k, c in enumerate(("yellow", "blue", "pink")):
        ob("Sticker", (-0.7 + k * 0.55, 1.86, -0.2725), (0.05, 0.015, 0.002), c, roll=(k - 1) * 6)  # 7 mm off the lip
    ob("Box", (-0.6, 2.0, 0.02), (0.22, 0.1, 0.16), "cardboard", yaw=8)
    ob("BoxFlap", (-0.6, 2.11, -0.17), (0.2, 0.005, 0.08), "cardboard", pitch=-60, pivot=(-0.6, 2.1, -0.14), yaw=8)
    colbox(0, -1.2, 1.2, 0.0, 1.9, -0.25, 0.25)


def bleachers():
    """A 4 m section of gym bleachers: three wooden tiers with plank seats and footboards on a
    rusty steel frame; one seat plank fallen, gum, a dropped foam finger and cups."""
    tiers = 3
    run = 2.2 / tiers
    rise = 0.72
    r = rng(5)
    for k in range(tiers):
        z0 = -1.1 + run * k
        top = rise * (k + 1) + 0.04
        # riser: the closed front of each tier, painted, scuffed
        ob("Riser", (0, (top - 0.08) * 0.5, z0 + 0.02), (1.98, (top - 0.08) * 0.5, 0.02), "city_wood_dark")
        ob("Deck", (0, top - 0.06, z0 + run * 0.5), (1.98, 0.02, run * 0.5), "city_wood_dark")
        # seat: two planks at the back of the tier; footboard at the front
        for p in range(2):
            zz = z0 + run - 0.08 - p * 0.13
            if k == tiers - 1 and p == 0:
                # broken: one half missing, it lies tilted on the tier below
                ob("Seat", (-1.0, top + 0.02, zz), (0.98, 0.025, 0.06), "city_wood")
                ob("SeatFallen", (0.9, top - rise + 0.06, z0 - run + 0.3), (0.95, 0.025, 0.06), "city_wood", yaw=6, roll=-4)
            else:
                ob("Seat", (0, top + 0.02, zz), (1.98, 0.025, 0.06), "city_wood")
        ob("Foot", (0, top - 0.02, z0 + 0.12), (1.98, 0.02, 0.1), "city_wood")
        ob("SeatEdge", (0, top + 0.02, z0 + run - 0.022), (1.99, 0.04, 0.012), "steel_dk")
        # gum and scuffs on the seats
        for g in range(4):
            # (on the top tier only over the seat half still there)
            ball("Gum", (r.uniform(-1.8, 1.8 if k < tiers - 1 else -0.1), top + 0.05, z0 + run - 0.1), 0.015, r.choice(["pink", "blue", "green"]), 2, 6)
        # frame: steel brackets under each seat at the ends and middle
        for x in (-1.9, -0.65, 0.65, 1.9):
            ob("Bracket", (x, top - 0.1, z0 + run * 0.5), (0.025, 0.02, run * 0.5 - 0.03), "steel")
            if k == 0:
                ob("Foot", (x, 0.02, 0.0), (0.06, 0.02, 1.08), "steel_dk")
    for x in (-1.97, -0.65, 0.65, 1.97):
        tube("Stringer", (x, 0.05, -1.08), (x, rise * tiers, 1.05), 0.03, "steel", 6)
        ob("RustBand", (x, 0.25, -0.9), (0.035, 0.08, 0.04), "rust", pitch=-45)
    # end guard: a low steel rail on both sides
    for s in (-1, 1):
        tube("EndRail", (s * 1.99, rise + 0.3, -1.05), (s * 1.99, rise * tiers + 0.3, 0.85), 0.025, "chrome", 6)
        for k in range(tiers):
            cyl("EndPost", s * 1.99, rise * (k + 1) + 0.03, rise * (k + 1) + 0.3, -1.05 + run * k + 0.1, 0.025, "chrome", 6)
    # litter: foam finger, cups, a programme
    # Lying on the lowest footboard (its top 0.78; the finger hung 4 cm over it: Q1 grounding).
    _hull("FoamFinger", [(-0.5, 0.78, -0.9), (-0.2, 0.78, -0.85), (-0.5, 0.82, -0.75), (-0.2, 0.82, -0.7), (-0.15, 0.8, -0.92), (-0.08, 0.8, -0.92)], "yellow", False)
    for (x, k) in ((1.2, 1), (-1.4, 0), (0.3, 2)):
        cyl("Cup", x, rise * (k + 1) + 0.04, rise * (k + 1) + 0.18, -1.1 + run * k + 0.12, 0.04, "red", 8)
    ob("Programme", (-0.9, rise * 2 + 0.065, -1.1 + run + 0.4), (0.12, 0.004, 0.16), "paper", yaw=25)
    for k in range(tiers):
        z0 = -1.1 + run * k
        colbox(k, -2.0, 2.0, 0.0, rise * (k + 1) + 0.06, z0, 1.1)


def teacher_desk():
    """A heavy wooden teacher's desk: overhanging top with an edge band, drawer pedestals (one
    drawer pulled out), modesty panel, brass pulls; an apple, papers, a mug of pencils, a bell."""
    ob("Top", (0, 0.76, 0), (0.8, 0.03, 0.4), "city_oak")
    ob("TopBand", (0, 0.725, -0.41), (0.79, 0.015, 0.008), "city_walnut")
    ob("Blotter", (0.05, 0.795, 0.02), (0.32, 0.003, 0.2), "green")
    for s in (-1, 1):
        cx = s * 0.55
        ob("Pedestal", (cx, 0.37, 0.02), (0.22, 0.35, 0.36), "city_walnut")
        ob("Kick", (cx, 0.03, 0.02), (0.2, 0.03, 0.33), "black")
    # drawers face +Z (the teacher's side); the class sees the modesty panel at -Z
    ob("Modesty", (0, 0.42, -0.3), (0.32, 0.29, 0.015), "city_walnut")
    ob("ModestyTrim", (0, 0.42, -0.322), (0.27, 0.24, 0.006), "city_oak")
    for s in (-1, 1):
        cx = s * 0.55
        for k, (y, h) in enumerate(((0.58, 0.1), (0.36, 0.1), (0.13, 0.1))):
            out = 0.08 if (s == 1 and k == 0) else 0.0
            ob("Drawer", (cx, y, 0.385 + out), (0.2, h, 0.012), "city_oak")
            ob("Pull", (cx, y + 0.02, 0.41 + out), (0.06, 0.012, 0.012), "brass")
            if out:
                ob("DrawerSide", (cx - 0.18, y, 0.385 + out * 0.5), (0.01, h * 0.8, out * 0.5), "city_oak")
                ob("DrawerSide", (cx + 0.18, y, 0.385 + out * 0.5), (0.01, h * 0.8, out * 0.5), "city_oak")
                ob("Papers", (cx, y + 0.04, 0.4 + out * 0.4), (0.15, 0.02, 0.1), "paper", yaw=8)
    # on top
    ball("Apple", (-0.55, 0.84, -0.15), 0.045, "red", 4, 8)
    cyl("Stalk", -0.55, 0.88, 0.9, -0.15, 0.005, "wood_dk", 4)
    for k in range(4):
        ob("Paper", (0.15, 0.802 + k * 0.009, 0.0), (0.105, 0.003, 0.148), "paper", yaw=-6 + k * 5)
    cyl("Mug", 0.6, 0.79, 0.9, 0.2, 0.045, "white", 10)
    for k in range(3):
        tube("Pencil", (0.6 + (k - 1) * 0.015, 0.82, 0.2), (0.6 + (k - 1) * 0.04, 0.98, 0.2 + (k - 1) * 0.02), 0.006, "yellow", 6)
    cyl("BellBase", 0.5, 0.79, 0.8, -0.22, 0.04, "steel_dk", 10)
    ball("Bell", (0.5, 0.8, -0.22), 0.035, "chrome", 3, 10)
    for k, c in enumerate(("book_r", "book_b", "book_g")):
        ob("Book", (-0.55, 0.81 + k * 0.035, 0.18), (0.11, 0.016, 0.08), c, yaw=k * 9)
    ob("Scratch", (0.4, 0.792, -0.25), (0.15, 0.002, 0.004), "wood_dk", yaw=20)
    colbox(0, -0.8, 0.8, 0.0, 0.79, -0.4, 0.4)


def school_desk():
    """A classic combo school desk: a scarred wooden top over a wire book tray, joined by a bent
    steel tube to an orange plastic chair; gum underneath, carved initials, a pencil."""
    # desk top towards -Z, chair towards +Z
    ob("Top", (0, 0.72, -0.3), (0.33, 0.018, 0.23), "city_oak", pitch=-4)
    ob("TopEdge", (0, 0.702, -0.3), (0.335, 0.008, 0.235), "black", pitch=-4)
    ob("Tray", (0, 0.6, -0.3), (0.3, 0.008, 0.2), "steel_dk")
    for s in (-1, 1):
        ob("TrayLip", (s * 0.3, 0.63, -0.3), (0.008, 0.03, 0.2), "steel_dk")
    # legs: tubes, splayed
    # The front legs run up under the top (Q1 grounding: they stopped at the tray, 10 cm short,
    # and the top floated), a cross bar under the seat joins the chair legs (the seat, 6 cm
    # inside them, touched nothing).
    for s in (-1, 1):
        tube("Leg", (s * 0.28, 0.0, -0.48), (s * 0.27, 0.684, -0.42), 0.016, "chrome", 6)  # its cap 1 cm under the bracket's top
        # Under the edge band (its bottom 4 mm under the band's was a z-fight): top on the band.
        ob("TopBracket", (s * 0.27, 0.687, -0.33), (0.012, 0.007, 0.12), "chrome", pitch=-4)
        tube("Leg", (s * 0.28, 0.0, 0.5), (s * 0.27, 0.42, 0.42), 0.016, "chrome", 6)
        tube("Runner", (s * 0.28, 0.02, -0.48), (s * 0.28, 0.02, 0.5), 0.016, "chrome", 6)
        ball("Glide", (s * 0.28, 0.012, -0.48), 0.02, "rubber", 2, 6)
        ball("Glide", (s * 0.28, 0.012, 0.5), 0.02, "rubber", 2, 6)
    tube("Spine", (0.27, 0.42, 0.42), (0.27, 0.6, -0.15), 0.018, "chrome", 6)
    tube("SeatBar", (-0.27, 0.41, 0.42), (0.27, 0.41, 0.42), 0.014, "chrome", 6)
    # chair: seat, back on two uprights
    ob("Seat", (0, 0.44, 0.3), (0.21, 0.02, 0.2), "orange", pitch=3)
    ob("SeatLip", (0, 0.425, 0.11), (0.2, 0.015, 0.012), "orange")
    for s in (-1, 1):
        tube("Upright", (s * 0.17, 0.44, 0.48), (s * 0.17, 0.82, 0.54), 0.012, "chrome", 6)
    ob("Back", (0, 0.76, 0.535), (0.2, 0.08, 0.015), "orange", pitch=-9)
    ob("BackCrack", (0.06, 0.76, 0.52), (0.003, 0.05, 0.004), "black", roll=20, pitch=-9)
    # graffiti carved in the top, gum under it, a pencil and a notebook
    for k in range(3):
        ob("Carve", (-0.15 + k * 0.05, 0.739, -0.38), (0.018, 0.0015, 0.004), "wood_dk", yaw=30 + k * 40, pitch=-4)
    for k in range(3):
        ball("Gum", (-0.2 + k * 0.17, 0.69, -0.2 - k * 0.05), 0.014, ["pink", "green", "blue"][k], 2, 6)
    tube("Pencil", (0.05, 0.745, -0.2), (0.22, 0.75, -0.26), 0.006, "yellow", 6)
    ob("Notebook", (-0.12, 0.742, -0.28), (0.1, 0.006, 0.13), "blue", yaw=-12, pitch=-4)
    # The open page lies on the cover, its top 8 mm over the cover's (zf_resolve's chase guard
    # rejected a 1 mm sheet half inside it).
    # (Inset 1.5 cm: at 5 mm its edges stood near the cover's edges, which fought on tilted desks.)
    ob("NotebookPage", (-0.12, 0.752, -0.28), (0.085, 0.004, 0.115), "paper", yaw=-12, pitch=-4)


def arcade_cabinet():
    """An upright arcade cabinet: chunky wooden carcass with pink/purple side art and black
    T-moulding, a glowing marquee, a cracked green-glowing screen, joystick and buttons, a coin door
    with lit slots; scratched, stickered and kicked in at the foot."""
    w = 0.38  # half width of the carcass
    # body pieces (each convex): base, control-panel wedge, screen box, marquee hood
    base = [(x, y, z) for x in (-w, w) for (y, z) in ((0, -0.3), (0, 0.4), (0.82, -0.3), (0.82, 0.4))]
    _hull("Base", base, "city_walnut", False)
    # (The panel block runs to the back, z 0.4: at 0.25 it left a slot right through the cabinet
    # between the base and the screen box, the user's "gap in the body".)
    cp = [(x, y, z) for x in (-w, w) for (y, z) in ((0.82, -0.3), (0.82, 0.4), (0.88, -0.4), (0.98, -0.4), (1.04, -0.18), (1.04, 0.4))]
    _hull("Panel", cp, "black", False)
    up = [(x, y, z) for x in (-w, w) for (y, z) in ((1.04, -0.18), (1.04, 0.4), (1.56, -0.06), (1.56, 0.4))]
    _hull("Upper", up, "city_walnut", False)
    hood = [(x, y, z) for x in (-w, w) for (y, z) in ((1.56, -0.06), (1.56, 0.4), (1.62, -0.24), (1.88, -0.24), (1.9, 0.4), (1.9, -0.2))]
    _hull("Hood", hood, "city_walnut", False)
    # Side panels: one 2 cm plank per side cut to the cabinet's whole profile (Q1: the side was
    # the body blocks' own faces, stepped where they met, with the side art as loose slabs on
    # them), in three convex parts: foot to control panel, the screen box, the marquee hood.
    sw = 0.02
    prof = [
        [(0.0, -0.31), (0.7, -0.31), (0.88, -0.42), (0.99, -0.42), (1.04, -0.2), (1.04, 0.42), (0.0, 0.42)],
        [(1.04, -0.2), (1.56, -0.08), (1.56, 0.42), (1.04, 0.42)],
        [(1.56, -0.08), (1.62, -0.26), (1.91, -0.26), (1.91, 0.42), (1.56, 0.42)],
    ]
    for s in (-1, 1):
        # Foot and screen-box parts painted purple: the side art's ground (the hood stays wood).
        for (pi, part) in enumerate(prof):
            _hull("SidePanel", [(s * x, y, z) for x in (w, w + sw) for (y, z) in part], "purple" if pi < 2 else "city_walnut", False)
        # T-moulding capping the panel's front edges (black), side art painted on its face.
        xo = s * (w + sw)
        edge = [(0.0, -0.31), (0.7, -0.31), (0.88, -0.42), (0.99, -0.42), (1.04, -0.2), (1.56, -0.08), (1.62, -0.26), (1.91, -0.26), (1.91, 0.42)]
        for (p0, p1) in zip(edge, edge[1:]):
            tube("TMold", (s * (w + sw * 0.5), p0[0], p0[1]), (s * (w + sw * 0.5), p1[0], p1[1]), 0.013, "black", 6)
        # Side art (Q1 fix round, I5), painted on the purple plank: a pink stripe down its front
        # edge, a ringed yellow planet, sparkles, and the game's title in block letters up the
        # screen box. One layer of 1 mm cards 7 mm off the plank (the z-fight guard's plane
        # tolerance is 6 mm), none overlapping: rows stand 4 cm apart, so the art keeps within
        # 1.8 cm of each side and never meets the neighbor's.
        x = xo + s * 0.007

        def card(base, yz, mk):
            _hull(base, [(x + s * dx, y, z) for (y, z) in yz for dx in (0.0, 0.001)], mk, False)

        card("ArtStripe", [(0.1, -0.25), (0.1, -0.19), (0.66, -0.19), (0.66, -0.25)], "pink")
        disc = [(0.6 + 0.15 * math.sin(math.radians(a)), 0.1 + 0.15 * math.cos(math.radians(a))) for a in range(0, 360, 30)]
        card("ArtPlanet", disc, "yellow")
        for e in (-1, 1):  # the ring's two ends out past the planet's rim
            card("ArtRing", [(0.6 + e * 0.012, 0.1 + e * 0.16), (0.6 + e * 0.04, 0.1 + e * 0.16), (0.6 + e * 0.045, 0.1 + e * 0.29), (0.6 + e * 0.03, 0.1 + e * 0.29)], "orange")
        for (sy, sz, r) in ((0.3, -0.1, 0.05), (1.0, 0.25, 0.04), (0.95, -0.12, 0.03)):
            card("ArtSparkle", [(sy + r, sz), (sy, sz + r * 0.4), (sy - r, sz), (sy, sz - r * 0.4)], "yellow")
        for k in range(4):
            z0 = -0.03 + k * 0.09
            card("ArtLetter", [(1.22, z0), (1.22, z0 + 0.06), (1.36, z0 + 0.06), (1.36, z0)], ["yellow", "pink", "yellow", "pink"][k])
        # A key scratch through the paint to the wood: a card in the art's own layer (Q2: it was a
        # loose sliver a centimeter off the plank).
        ca, sa = math.cos(math.radians(25)), math.sin(math.radians(25))
        card("Scratch", [(0.3 + dy * ca - dz * sa, 0.2 + dy * sa + dz * ca) for (dy, dz) in ((-0.004, -0.08), (0.004, -0.08), (0.004, 0.08), (-0.004, 0.08))], "wood")
    # screen: black bezel, the glowing tube behind glass, a crack
    _hull("Bezel", [(x, y, z) for x in (-w + 0.02, w - 0.02) for (y, z) in ((1.06, -0.2), (1.54, -0.08), (1.06, -0.17), (1.54, -0.05))], "black", False)
    _hull("Screen", [(x, y, z) for x in (-0.28, 0.28) for (y, z) in ((1.12, -0.205), (1.49, -0.115))], "screen", False)
    # Stickers and cracks lie on the screen's own sloped plane (Q1: built with pitch -14 they
    # tipped the other way and stood through the glass at 28 degrees, the "rotated image").
    s0, s1 = Vector((0.0, 1.12, -0.205)), Vector((0.0, 1.49, -0.115))
    st = (s1 - s0).normalized()
    sn = Vector((0.0, st.z, -st.y))  # out of the glass (towards -Z, a little up)

    def on_screen(base, cx, ct, hx, ht, d0, d1, mk, roll=0.0):
        c = s0 + st * ct
        ca, sa = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        pts = []
        for (px, pt) in ((-hx, -ht), (hx, -ht), (hx, ht), (-hx, ht)):
            rx, rt = px * ca - pt * sa, px * sa + pt * ca
            for d in (d0, d1):
                q = c + st * rt + sn * d
                pts.append((cx + rx, q.y, q.z))
        return _hull(base, pts, mk, False)

    # The game on the screen, dark on the glow, so its way up reads: a score bar along the top, a
    # row of invaders, the player's ship at the bottom (Q1 fix round, I5).
    on_screen("ScreenScore", -0.15, 0.345, 0.08, 0.008, 0.003, 0.005, "black")
    for k in range(4):
        on_screen("ScreenInvader", -0.18 + k * 0.12, 0.29, 0.025, 0.015, 0.003, 0.005, "black")
    on_screen("ScreenShip", 0.05, 0.06, 0.03, 0.01, 0.003, 0.005, "black")
    on_screen("ScreenGun", 0.05, 0.078, 0.008, 0.01, 0.003, 0.005, "black")
    for a in (30, -50, 110):
        on_screen("Crack", 0.08, 0.22, 0.09, 0.003, 0.007, 0.01, "white", roll=a)
    # marquee: lit panel under the hood lip, with title stripes
    _hull("Marquee", [(x, y, z) for x in (-0.34, 0.34) for (y, z) in ((1.65, -0.25), (1.86, -0.25))], "marquee", False)
    for k in range(3):
        ob("MarqueeArt", (-0.18 + k * 0.18, 1.755, -0.258), (0.07, 0.05, 0.0005), ["pink", "purple", "red"][k], roll=k * 10 - 10)
    # controls: joystick, buttons, start buttons
    tube("Stick", (-0.15, 0.99, -0.3), (-0.15, 1.09, -0.31), 0.012, "chrome", 6)
    ball("Knob", (-0.15, 1.1, -0.31), 0.035, "red", 3, 8)
    ob("StickPlate", (-0.15, 0.99, -0.3), (0.05, 0.004, 0.05), "steel_dk", pitch=-24)
    for k, c in enumerate(("yellow", "blue", "green")):
        cyl("Button", 0.04 + k * 0.08, 0.985 - k * 0.0, 1.01, -0.3 + k * 0.02, 0.022, c, 8)
    cyl("Start", 0.25, 1.0, 1.02, -0.2, 0.015, "white", 8)
    # coin door: plate, two lit slots, return buttons, lock
    ob("CoinDoor", (0, 0.5, -0.305), (0.17, 0.2, 0.008), "steel")
    for s in (-1, 1):
        ob("CoinSlot", (s * 0.07, 0.58, -0.316), (0.03, 0.04, 0.006), "coin")
        ob("SlotSlit", (s * 0.07, 0.58, -0.322), (0.004, 0.025, 0.002), "black")
        ob("Return", (s * 0.07, 0.45, -0.316), (0.025, 0.02, 0.005), "steel_dk")
    ball("Lock", (0, 0.36, -0.315), 0.018, "chrome", 2, 8)
    ob("Kick", (0, 0.1, -0.304), (0.36, 0.1, 0.005), "black")
    ball("KickDent", (0.15, 0.12, -0.3), 0.06, "wood_dk")
    ob("Sticker", (-0.2, 0.75, -0.306), (0.06, 0.04, 0.002), "yellow", roll=-12)
    on_screen("OutOfOrder", 0.0, 0.18, 0.12, 0.05, 0.017, 0.02, "paper", roll=6)
    for s in (-1, 1):
        cyl("Leveler", s * 0.33, 0.0, 0.02, -0.26, 0.025, "rubber", 6)
    ob("Vent", (0, 0.25, 0.405), (0.2, 0.06, 0.004), "black")
    # The finished back (Task 6 fix round 1: rows stand with their backs to an aisle): a painted
    # panel in a black T-moulded frame, a service door with lock and hinges, a vent grille, the
    # serial plate and warning stickers, and the power cord dropping to its plug on the floor.
    ob("BackPanel", (0, 1.1, 0.41), (0.33, 0.7, 0.004), "purple")
    for (cy, hy, hx) in ((0.4, 0.012, 0.35), (1.8, 0.012, 0.35)):
        ob("BackFrame", (0, cy, 0.42), (hx, hy, 0.006), "black")
    for sx in (-1, 1):
        ob("BackFrame", (sx * 0.338, 1.1, 0.42), (0.012, 0.69, 0.006), "black")
    ob("BackStripe", (0, 1.25, 0.418), (0.31, 0.03, 0.002), "pink")
    ob("ServiceDoor", (-0.08, 0.75, 0.43), (0.15, 0.22, 0.004), "steel")
    ball("ServiceLock", (0.03, 0.75, 0.436), 0.015, "chrome", 2, 6)
    for hy in (0.6, 0.9):
        ob("Hinge", (-0.235, hy, 0.438), (0.01, 0.025, 0.004), "steel_dk")
    for k in range(5):
        ob("Grille", (0, 1.55 + k * 0.045, 0.432), (0.22, 0.01, 0.004), "black")
    ob("SerialPlate", (0.2, 1.05, 0.43), (0.06, 0.03, 0.004), "chrome")
    ob("Warning", (0.2, 0.75, 0.43), (0.07, 0.05, 0.004), "yellow", roll=4)
    ob("WarningBolt", (0.2, 0.75, 0.436), (0.01, 0.035, 0.002), "black", roll=24)
    ob("NoMoney", (-0.12, 1.4, 0.43), (0.1, 0.035, 0.004), "paper", roll=-3)
    # (Kept within 7 cm of the back: rows stand 6 cm off a wall.)
    tube("Cord", (0.25, 0.45, 0.42), (0.27, 0.05, 0.45), 0.008, "rubber", 6)
    tube("Cord", (0.27, 0.05, 0.45), (0.19, 0.012, 0.455), 0.008, "rubber", 6)
    ob("Plug", (0.16, 0.02, 0.455), (0.03, 0.02, 0.015), "rubber")
    colbox(0, -0.38, 0.38, 0.0, 1.9, -0.4, 0.4)


def _can(x, y, z, c, r=0.035, h=0.11):
    cyl("Can", x, y, y + h, z, r, c, 8)
    cyl("CanLabel", x, y + h * 0.3, y + h * 0.75, z, r + 0.002, "paper" if c != "paper" else "red", 8)


def shelf():
    """A double-sided store gondola: kick plates, a pegboard spine, four sagging shelves a side
    with price strips; cans, cereal boxes and bottles, picked over -- gaps, a toppled box, one
    shelf collapsed at an angle."""
    W, H = 0.85, 1.8
    ob("Spine", (0, 0.95, 0), (W - 0.02, 0.85, 0.02), "city_metal_paint")
    for k in range(10):
        for j in range(6):
            ob("Peg", (-0.7 + k * 0.155, 0.4 + j * 0.25, -0.022), (0.006, 0.006, 0.002), "black")
    for s in (-1, 1):
        ob("Upright", (s * (W - 0.02), 0.9, 0), (0.02, 0.9, 0.03), "steel_dk")
        ob("EndPanel", (s * (W - 0.005), 0.9, 0), (0.005, 0.88, 0.28), "city_metal_paint")
    ob("Header", (0, 1.82, 0), (W, 0.025, 0.06), "red")
    ob("HeaderSign", (0, 1.88, 0), (0.4, 0.05, 0.01), "yellow")
    r = rng(17)
    for side in (-1, 1):
        ob("Kick", (0, 0.07, side * 0.27), (W - 0.02, 0.07, 0.01), "black")
        ob("Base", (0, 0.13, side * 0.15), (W - 0.04, 0.01, 0.13), "steel")
        for k, y in enumerate((0.13, 0.55, 0.95, 1.35)):
            collapsed = side == -1 and k == 2
            kw = dict(roll=-12, pivot=(-W, y, 0)) if collapsed else {}
            if k:
                ob("Shelf", (0, y, side * 0.15), (W - 0.04, 0.012, 0.13), "steel", **kw)
            ob("Price", (0, y - 0.02, side * 0.285), (W - 0.06, 0.02, 0.004), "white", **kw)
            for t in range(6):
                ob("Tag", (-0.7 + t * 0.28, y - 0.02, side * 0.29), (0.03, 0.012, 0.002), "yellow", **kw)
            # products, picked over
            x = -W + 0.1
            while x < W - 0.12:
                kind = r.random()
                if kind < 0.18:
                    x += r.uniform(0.12, 0.3)  # gap
                    continue
                if collapsed:
                    break  # its products slid off into the heap on the floor
                if side == -1 and k == 0 and x > 0.35:
                    break  # the heap from the collapsed shelf lies here (Q2: stock stood inside it)
                if kind < 0.55:
                    for row in range(2):
                        _can_up(x, y + 0.012, side * (0.08 + row * 0.12), r.choice(["red", "green", "blue", "yellow"]))
                    x += 0.08
                elif kind < 0.85:
                    c = r.choice(["yellow", "orange", "blue", "pink"])
                    ob("Cereal", (x + 0.05, y + 0.012 + 0.15, side * 0.15), (0.05, 0.15, 0.1), c, **(kw if collapsed else {"roll": r.choice([0, 0, 0, 8])}))
                    ob("CerealFace", (x + 0.05, y + 0.18, side * 0.252), (0.035, 0.05, 0.002), "white")
                    x += 0.11
                else:
                    cyl("Bottle", x, y + 0.012, y + 0.2, side * 0.12, 0.04, "city_glass", 8)
                    cyl("Neck", x, y + 0.2, y + 0.27, side * 0.12, 0.015, "city_glass", 6)
                    cyl("Cap", x, y + 0.27, y + 0.29, side * 0.12, 0.018, "red", 6)
                    x += 0.09
    # the heap at the foot of the collapsed shelf, a toppled box on the floor
    for k in range(5):
        _can_up(0.5 + k * 0.065, 0.14, -0.2 + (k % 2) * 0.05, ["red", "green", "blue"][k % 3])
    ob("Toppled", (0.55, 0.19, 0.2), (0.15, 0.05, 0.1), "cardboard", yaw=20)
    colbox(0, -0.85, 0.85, 0.0, 1.8, -0.3, 0.3)


def _can3(base, a, b, r, c):
    """A can from a to b in three bands -- tin, label, tin -- of one radius: the stocked shelf's
    label sleeve (2 mm proud) lies inside the z-fight plane of the can it wraps."""
    seg = lambda t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    tube(base, a, seg(0.3), r, c, 8)
    tube(base + "Label", seg(0.3), seg(0.75), r, "paper" if c != "paper" else "red", 8)
    tube(base, seg(0.75), b, r, c, 8)


def _can_up(x, y, z, c, r=0.035, h=0.11):
    _can3("Can", (x, y, z), (x, y + h, z), r, c)


def _can_lying(x, y, z, c, yaw=0.0, r=0.035, h=0.11):
    """A can knocked over, lying on its side along yaw (degrees about y) at height y."""
    a = math.radians(yaw)
    dx, dz = math.cos(a) * h / 2, -math.sin(a) * h / 2
    _can3("CanDown", (x - dx, y + r, z - dz), (x + dx, y + r, z + dz), r, c)


def shelf_looted():
    """The store gondola after the looting (Task 6 fix round 1): the same frame and collision as
    shelf(), but stripped -- bare shelves with the price strips left, a few cans standing or knocked
    over, a torn cereal box, a shelf board snapped in the middle, tags hanging off, a little heap on
    the floor. About a fifth of the stocked shelf's triangles."""
    W, H = 0.85, 1.8
    ob("Spine", (0, 0.95, 0), (W - 0.02, 0.85, 0.02), "city_metal_paint")
    for k in range(6):
        for j in range(2):
            ob("Peg", (-0.62 + k * 0.25, 0.75 + j * 0.4, -0.022), (0.006, 0.006, 0.002), "black")
    for s in (-1, 1):
        ob("Upright", (s * (W - 0.02), 0.9, 0), (0.02, 0.9, 0.03), "steel_dk")
        ob("EndPanel", (s * (W - 0.005), 0.9, 0), (0.005, 0.88, 0.28), "city_metal_paint")
    ob("Header", (0, 1.82, 0), (W, 0.025, 0.06), "red")
    ob("HeaderSign", (0, 1.88, 0), (0.4, 0.05, 0.01), "yellow", roll=-9, pivot=(-0.4, 1.88, 0))  # one screw gone
    r = rng(23)
    for side in (-1, 1):
        ob("Kick", (0, 0.07, side * 0.27), (W - 0.02, 0.07, 0.01), "black")
        ob("Base", (0, 0.13, side * 0.15), (W - 0.04, 0.01, 0.13), "steel")
        for k, y in enumerate((0.13, 0.55, 0.95, 1.35)):
            snapped = side == 1 and k == 2
            if k and not snapped:
                ob("Shelf", (0, y, side * 0.15), (W - 0.04, 0.012, 0.13), "steel")
            if snapped:
                # Snapped in the middle: both halves hang from their uprights in a V.
                ob("Shelf", (-W / 2 + 0.01, y, side * 0.15), (W / 2 - 0.03, 0.012, 0.13), "steel", roll=-14, pivot=(-W + 0.04, y, 0))
                ob("Shelf", (W / 2 - 0.01, y, side * 0.15), (W / 2 - 0.03, 0.012, 0.13), "steel", roll=17, pivot=(W - 0.04, y, 0))
                continue
            ob("Price", (0, y - 0.02, side * 0.285), (W - 0.06, 0.02, 0.004), "white")
            for t in range(3):
                if r.random() < 0.35:  # torn off, hanging by a corner
                    ob("Tag", (-0.55 + t * 0.55, y - 0.05, side * 0.292), (0.03, 0.012, 0.002), "yellow", roll=r.choice((-1, 1)) * r.uniform(35, 70))
                else:
                    ob("Tag", (-0.55 + t * 0.55, y - 0.02, side * 0.29), (0.03, 0.012, 0.002), "yellow")
            # What the looters left: one or two things per shelf, often knocked over.
            for _q in range(r.choice((0, 1, 1, 2))):
                x = r.uniform(-W + 0.15, W - 0.15)
                kind = r.random()
                c = r.choice(["red", "green", "blue", "yellow"])
                if kind < 0.35:
                    _can_up(x, y + 0.012, side * r.uniform(0.08, 0.22), c)
                elif kind < 0.7:
                    _can_lying(x, y + 0.012, side * r.uniform(0.1, 0.2), c, yaw=r.uniform(-60, 60))
                else:
                    cc = r.choice(["yellow", "orange", "pink"])
                    # A cereal box knocked flat on its back, torn open.
                    ob("Cereal", (x, y + 0.012 + 0.05, side * 0.15), (0.15, 0.05, 0.1), cc, yaw=r.uniform(-20, 20))
                    ob("CerealFlap", (x + 0.12, y + 0.075, side * 0.15), (0.03, 0.004, 0.09), cc, roll=-40, pivot=(x + 0.15, y + 0.112, 0))
    # On the floor: a couple of cans that rolled off the snapped board and a flattened box.
    # (Kept within 15 cm of the kick plate: the piece keeps the stocked shelf's footprint.)
    _can_lying(0.45, 0.0, 0.36, "red", yaw=20)
    _can_lying(0.2, 0.0, 0.38, "green", yaw=-10)
    ob("Flattened", (-0.4, 0.008, 0.35), (0.18, 0.008, 0.07), "cardboard", yaw=8)
    colbox(0, -0.85, 0.85, 0.0, 1.8, -0.3, 0.3)


def counter():
    """A corner-store counter: wood panelled customer front, a worn formica top, a cash register
    with a green display and the drawer hanging open, a candy rack, a newspaper and a bell."""
    ob("Body", (0, 0.45, 0.02), (0.98, 0.45, 0.36), "city_oak")
    for k in range(4):
        ob("Panel", (-0.735 + k * 0.49, 0.47, -0.345), (0.2, 0.32, 0.008), "city_walnut")
        ob("PanelInner", (-0.735 + k * 0.49, 0.47, -0.355), (0.16, 0.28, 0.004), "city_oak")
    ob("Kick", (0, 0.05, -0.33), (0.97, 0.05, 0.02), "black")
    ob("TopSlab", (0, 0.915, 0), (1.0, 0.025, 0.4), "formica")
    ob("TopEdge", (0, 0.915, -0.404), (1.012, 0.035, 0.006), "chrome")  # 1 cm proud of the slab every way (Q2: was a 2 mm chase)
    ob("Worn", (0.3, 0.941, -0.05), (0.25, 0.002, 0.15), "beige")
    ob("Burn", (-0.6, 0.941, 0.1), (0.04, 0.002, 0.03), "black")
    # register (cashier side +Z, display facing the customer)
    _hull("Register", [(x, y, z) for x in (-0.2, 0.2) for (y, z) in ((0.94, -0.18), (0.94, 0.22), (1.06, -0.18), (1.1, 0.22))], "beige", False)
    _hull("Keys", [(x, y, z) for x in (-0.17, 0.17) for (y, z) in ((1.1, 0.2), (1.07, 0.0), (1.13, 0.2), (1.1, 0.0))], "steel_dk", False)
    for i in range(4):
        for j in range(3):
            ob("Key", (-0.12 + i * 0.08, 1.11 - j * 0.0, 0.05 + j * 0.05), (0.022, 0.012, 0.018), "cream")
    ob("Tower", (0, 1.13, -0.12), (0.09, 0.07, 0.03), "beige")
    ob("Display", (0, 1.14, -0.152), (0.07, 0.025, 0.003), "register")
    ob("Drawer", (0, 0.97, 0.36), (0.18, 0.03, 0.16), "steel")
    ob("Bills", (0, 1.0, 0.36), (0.15, 0.003, 0.1), "green")
    # candy rack at the customer edge
    ob("Rack", (-0.6, 1.0, -0.3), (0.22, 0.06, 0.07), "red")
    r = rng(29)
    for i in range(8):
        ob("Candy", (-0.76 + i * 0.045, 1.07, -0.3), (0.018, 0.02, 0.05), r.choice(["yellow", "pink", "blue", "orange", "green"]), roll=r.uniform(-8, 8))
    ob("Newspaper", (0.6, 0.95, -0.1), (0.18, 0.012, 0.12), "paper", yaw=-15)
    ob("Headline", (0.6, 0.963, -0.1), (0.14, 0.002, 0.025), "black", yaw=-15)
    cyl("BellBase", 0.75, 0.94, 0.95, -0.3, 0.04, "steel_dk", 10)
    ball("Bell", (0.75, 0.95, -0.3), 0.035, "chrome", 3, 10)
    cyl("Jar", -0.25, 0.94, 1.12, -0.25, 0.07, "city_glass", 10)
    for k in range(5):
        tube("Lolly", (-0.25 + (k - 2) * 0.02, 1.0, -0.25), (-0.25 + (k - 2) * 0.05, 1.18, -0.25 + (k % 2) * 0.03), 0.004, "white", 4)
        ball("LollyTop", (-0.25 + (k - 2) * 0.05, 1.19, -0.25 + (k % 2) * 0.03), 0.02, ["red", "yellow", "green", "pink", "orange"][k], 2, 6)
    colbox(0, -1.0, 1.0, 0.0, 0.94, -0.4, 0.4)


def _cushion(base, c, h, mkey, sag=0.03, **kw):
    """A chunky cushion: a box with the top middle sagging and the corners rounded off."""
    x, y, z = c
    a, b, d = h
    pts = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            pts.append((x + sx * a, y - b, z + sz * d))
            pts.append((x + sx * (a - 0.03), y + b, z + sz * (d - 0.03)))
            pts.append((x + sx * a, y + b - 0.03, z + sz * d))
    pts.append((x, y + b - sag, z))
    o = _hull(base, pts, mkey, False)
    if kw:
        R = _rot(kw.get("yaw", 0), kw.get("pitch", 0), kw.get("roll", 0))
        pv = Vector(kw.get("pivot", c))
        for v in o.data.vertices:
            g = Vector((v.co.x, v.co.z, -v.co.y))
            g = pv + R @ (g - pv)
            v.co = Vector((g.x, -g.z, g.y))
    return o


def sofa():
    """A sagging three-seat sofa in mustard fabric: rolled arms, slumped back cushions, one seat
    cushion torn with stuffing and a spring poking out; wooden feet, a stain, a lost remote."""
    ob("Base", (0, 0.23, 0.02), (0.96, 0.13, 0.42), "city_fabric")
    ob("Skirt", (0, 0.13, -0.405), (0.94, 0.05, 0.01), "city_fabric")
    ob("BackFrame", (0, 0.58, 0.34), (0.96, 0.3, 0.1), "city_fabric")
    for s in (-1, 1):
        ob("Arm", (s * 0.88, 0.42, 0.0), (0.1, 0.2, 0.44), "city_fabric")
        tube("ArmRoll", (s * 0.88, 0.63, -0.44), (s * 0.88, 0.63, 0.42), 0.11, "city_fabric", 10)
        ob("ArmPatch", (s * 0.98, 0.42, -0.1), (0.003, 0.08, 0.1), "beige")
    for i in range(3):
        cx = -0.52 + i * 0.52
        torn = i == 2
        _cushion("Seat", (cx, 0.41, -0.06), (0.255, 0.06, 0.33), "city_fabric", sag=0.06 if i == 1 else 0.03)
        _cushion("BackCushion", (cx, 0.66, 0.22), (0.25, 0.2, 0.08), "city_fabric", pitch=-12 - i * 4, pivot=(cx, 0.46, 0.22), roll=(3 if i == 0 else -2))
        if torn:
            blob("Stuffing", (cx + 0.05, 0.47, -0.1), 0.11, "fabric", 7, squash=0.6)
            tube("Spring", (cx - 0.05, 0.42, -0.12), (cx - 0.08, 0.56, -0.16), 0.012, "steel", 5)
            ob("Rip", (cx + 0.05, 0.472, -0.1), (0.13, 0.002, 0.08), "dark", yaw=20)
    ob("Stain", (-0.5, 0.473, -0.15), (0.1, 0.002, 0.07), "wood_dk", yaw=-10)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cyl("Foot", sx * 0.88, 0.0, 0.1, sz * 0.36, 0.03, "wood_dk", 6)
    ob("Remote", (0.1, 0.475, 0.05), (0.025, 0.012, 0.08), "black", yaw=30)
    for k in range(3):
        ob("RemoteBtn", (0.1, 0.489, 0.03 + k * 0.03), (0.008, 0.003, 0.006), "red", yaw=30)
    colbox(0, -0.98, 0.98, 0.0, 0.88, -0.44, 0.44)


def fridge():
    """A rounded 1950s fridge in chipped cream enamel: freezer and main doors with chrome lever
    handles, the main door hanging ajar on a lit interior (bottles, a mouldy tub), magnets and a
    child's drawing, a vent grille, rust creeping up from the floor."""
    w, d = 0.4, 0.33
    pts = []
    for (y, k) in ((0.08, 0.0), (1.66, 0.0), (1.74, 0.05), (1.8, 0.12)):
        for sx in (-1, 1):
            for sz in (-1, 1):
                pts.append((sx * (w - k), y, sz * (d - k * 0.6)))
    # body: shell walls only around a lit interior (front open); the doors cover it
    _hull("Top", [p for p in pts if p[1] > 1.6], "city_enamel", False)
    ob("Side", (-w + 0.02, 0.9, 0.02), (0.02, 0.82, d), "city_enamel")
    ob("Side", (w - 0.02, 0.9, 0.02), (0.02, 0.82, d), "city_enamel")
    ob("BackWall", (0, 0.9, d - 0.02), (w - 0.04, 0.82, 0.02), "city_enamel")  # between the sides (Q2)
    ob("Floor", (0, 0.12, 0.0), (w - 0.04, 0.04, d - 0.04), "city_enamel")
    ob("Divider", (0, 1.3, 0.0), (w - 0.04, 0.02, d - 0.02), "city_enamel")
    ob("Liner", (0, 0.72, 0.28), (w - 0.05, 0.56, 0.005), "white")
    ob("Kick", (0, 0.045, 0.0), (w - 0.03, 0.045, d - 0.03), "black")
    for k in range(5):
        ob("Grille", (0, 0.03 + k * 0.016, -d + 0.02), (w - 0.06, 0.004, 0.004), "chrome")
    # interior: shelves, a bulb (lit), bottles, a mouldy tub
    for y in (0.5, 0.88):
        ob("Shelf", (0, y, 0.02), (w - 0.05, 0.006, d - 0.05), "city_glass")
    ball("Bulb", (0.25, 1.2, 0.2), 0.035, "fridge_light", 3, 8)
    tube("BulbSocket", (0.25, 1.2, 0.276), (0.25, 1.2, 0.225), 0.022, "steel", 8)  # bulb in its socket on the liner (Q2)
    for k in range(3):
        cyl("Bottle", -0.25 + k * 0.1, 0.89, 1.12, 0.15, 0.035, ["city_glass", "green", "city_glass"][k], 8)
    cyl("Tub", 0.15, 0.51, 0.6, 0.0, 0.08, "white", 10)
    blob("Mould", (0.15, 0.6, 0.0), 0.07, "mould", 3, squash=0.3)
    ob("Milk", (-0.2, 0.62, -0.05), (0.05, 0.11, 0.05), "white")
    ob("MilkCap", (-0.2, 0.74, -0.05), (0.02, 0.012, 0.02), "blue")
    # doors: freezer (closed) and main (ajar, hinged on +X so it swings towards -Z)
    ob("Freezer", (0, 1.52, -d - 0.02), (w, 0.2, 0.025), "city_enamel")
    ob("FreezerHandle", (-0.3, 1.45, -d - 0.07), (0.05, 0.015, 0.02), "chrome")
    hinge = (w, 0.0, -d - 0.02)
    dk = dict(yaw=-5, pivot=hinge)
    ob("Door", (0, 0.78, -d - 0.025), (w, 0.52, 0.03), "city_enamel", **dk)
    ob("DoorGasket", (0, 0.78, -d + 0.01), (w - 0.03, 0.5, 0.006), "rubber", **dk)
    ob("HandleBar", (-0.33, 1.05, -d - 0.075), (0.018, 0.12, 0.015), "chrome", **dk)
    ob("HandleFoot", (-0.33, 1.15, -d - 0.065), (0.02, 0.02, 0.012), "chrome", **dk)
    ob("Badge", (0.0, 1.22, -d - 0.057), (0.09, 0.018, 0.003), "chrome", **dk)
    ob("Drawing", (0.05, 0.85, -d - 0.057), (0.12, 0.15, 0.002), "paper", spin=(0, 0, 5), **dk)
    for k, c in enumerate(("red", "blue", "yellow", "green")):
        # one stroke per row, never overlapping (Q2: crossed strokes on one plane chased each other)
        ob("Scribble", (0.05 + (k % 2) * 0.02, 0.76 + k * 0.045, -d - 0.0635), (0.045, 0.006, 0.002), c, spin=(0, 0, (k % 2) * 14 - 7), **dk)
    for k, c in enumerate(("red", "yellow", "blue")):
        ball("Magnet", (-0.2 + k * 0.07, 0.55 + k * 0.05, -d - 0.06), 0.02, c, 2, 6)
    for k in range(4):
        ob("Chip", (-0.3 + k * 0.17, 0.35 + (k % 2) * 0.4, -d - 0.057), (0.02, 0.015, 0.002), "black", spin=(0, 0, k * 30), **dk)
    # (Q2: the rust patches on the sides met the next fridge's in a row of them; RustFront stays)
    ob("RustFront", (0, 0.32, -d - 0.057), (0.25, 0.04, 0.002), "rust", **dk)
    colbox(0, -0.4, 0.4, 0.0, 1.8, -0.35, 0.35)


def wardrobe():
    """A tall dark-wood wardrobe: crown moulding, two raised-panel doors (one ajar on hanging
    clothes), keyhole plates, a bottom drawer, bun feet, a suitcase on top, peeling veneer."""
    ob("Carcass", (0, 1.04, 0.0), (0.78, 0.94, 0.28), "city_walnut")
    ob("Crown", (0, 1.99, 0.0), (0.8, 0.03, 0.3), "city_walnut")
    ob("CrownLip", (0, 1.955, -0.295), (0.79, 0.02, 0.012), "city_oak")
    ob("Plinth", (0, 0.13, 0.0), (0.8, 0.04, 0.3), "city_walnut")
    for sx in (-1, 1):
        for sz in (-1, 1):
            ball("Bun", (sx * 0.7, 0.05, sz * 0.22), 0.06, "wood_dk", 3, 8)
    ob("Drawer", (0, 0.3, -0.285), (0.74, 0.11, 0.012), "city_oak")
    for s in (-1, 1):
        ob("DrawerPull", (s * 0.35, 0.3, -0.305), (0.06, 0.012, 0.012), "brass")
    # doors: left closed, right ajar (hinged on +X)
    for s in (-1, 1):
        cx = s * 0.385
        kw = dict(yaw=-10, pivot=(0.77, 1.15, -0.285)) if s == 1 else {}
        ob("Door", (cx, 1.15, -0.285), (0.375, 0.72, 0.014), "city_oak", **kw)
        for y in (0.82, 1.48):
            ob("Raised", (cx, y, -0.302), (0.28, 0.26, 0.006), "city_walnut", **kw)
            ob("RaisedFace", (cx, y, -0.31), (0.24, 0.22, 0.004), "city_oak", **kw)
        ob("Escutcheon", (cx - s * 0.33, 1.15, -0.305), (0.018, 0.035, 0.004), "brass", **kw)
        ob("Keyhole", (cx - s * 0.33, 1.15, -0.31), (0.004, 0.012, 0.002), "black", **kw)
    ob("Peel", (-0.5, 1.65, -0.315), (0.08, 0.05, 0.002), "beige", roll=12)
    ob("Peel", (0.6, 0.5, -0.29), (0.04, 0.07, 0.002), "beige", roll=-8)
    # inside behind the ajar door: rail, hangers and clothes
    ob("Inside", (0.4, 1.15, 0.25), (0.36, 0.7, 0.005), "dark")
    tube("Rail", (0.05, 1.7, 0.0), (0.75, 1.7, 0.0), 0.012, "chrome", 6)
    for k, c in enumerate(("red", "denim", "green")):
        x = 0.25 + k * 0.17
        _hull("Coat", [(x - 0.05, 1.66, -0.2), (x + 0.05, 1.66, 0.2), (x - 0.06, 1.0, -0.18), (x + 0.06, 1.0, 0.18), (x, 1.68, 0.0)], c, False)
    # suitcase on top
    ob("Suitcase", (-0.2, 2.13, 0.02), (0.36, 0.11, 0.22), "book_br", yaw=-6)
    ob("Strap", (-0.2, 2.13, 0.02), (0.37, 0.115, 0.03), "wood_dk", yaw=-6)
    ob("SuitHandle", (-0.2, 2.26, 0.02), (0.07, 0.02, 0.015), "black", yaw=-6)
    colbox(0, -0.8, 0.8, 0.0, 2.0, -0.3, 0.3)


def bookcase():
    """A double-sided library stack: end panels with a call-number card, a centre divider, five
    shelves a side packed with books of mixed heights and colours, some leaning, gaps, a couple
    fallen open on the floor."""
    W = 0.75
    for s in (-1, 1):
        ob("End", (s * (W - 0.02), 0.9, 0), (0.02, 0.88, 0.3), "city_oak")
        ob("CardHolder", (s * (W + 0.004), 1.5, 0), (0.004, 0.07, 0.1), "brass")
        ob("Card", (s * (W + 0.012), 1.5, 0), (0.004, 0.055, 0.085), "paper")
        for y in (0.3, 1.0, 1.6):
            ob("Scuff", (s * (W + 0.003), y, -0.2), (0.003, 0.04, 0.05), "beige")
    # Q2: the top overhangs ends and back 1.5 cm (it was flush with both: a chase), a crown on it.
    ob("Top", (0, 1.795, -0.0125), (W + 0.015, 0.015, 0.3025), "city_walnut")  # 1 cm short of the back: bookcases stand against walls
    # The crown steps back 1 cm from the top's front edge: nothing passes z -0.315, where the
    # library's stacks meet the wall (a bead out at -0.338 had its back face on the wall's).
    ob("Crown", (0, 1.83, -0.293), (W + 0.005, 0.02, 0.012), "city_walnut")
    ob("Divider", (0, 0.92, 0), (W - 0.04, 0.86, 0.01), "city_walnut")
    ob("Kick", (0, 0.05, 0), (W - 0.04, 0.05, 0.28), "black")
    r = rng(41)
    cols = ["book_r", "book_b", "book_g", "book_y", "book_br"]
    for side in (-1, 1):
        for k, y in enumerate((0.1, 0.44, 0.78, 1.12, 1.46)):
            ob("Shelf", (0, y, side * 0.15), (W - 0.04, 0.012, 0.14), "city_oak")
            x = -W + 0.06
            lean = 0.0
            while x < W - 0.08:
                if r.random() < 0.08:
                    x += r.uniform(0.06, 0.15)
                    lean = r.choice([0, 12, -12])
                    continue
                t = r.uniform(0.022, 0.045)
                h = r.uniform(0.2, 0.3)
                c = r.choice(cols)
                dpt = r.uniform(0.09, 0.12)
                zc = side * (0.03 + dpt)
                if lean:
                    ob("Book", (x + t, y + 0.012 + h / 2, zc), (t, h / 2, dpt), c, roll=lean, pivot=(x, y + 0.012, zc))
                    lean = 0.0
                    x += t * 2 + h * 0.2
                else:
                    ob("Book", (x + t, y + 0.012 + h / 2, zc), (t, h / 2, dpt), c)
                    if r.random() < 0.4:
                        ob("Band", (x + t, y + 0.012 + h * 0.8, side * (0.03 + dpt * 2) + side * 0.001), (t * 0.9, 0.008, 0.001), "yellow")
                    x += t * 2 + 0.003
    # books fallen open on the floor at the -Z face
    for k in range(2):
        x = -0.3 + k * 0.45
        ob("OpenPage", (x - 0.06, 0.015, -0.24), (0.06, 0.004, 0.09), "paper", roll=8, yaw=20 + k * 50)
        ob("OpenPage", (x + 0.06, 0.015, -0.24), (0.06, 0.004, 0.09), "paper", roll=-8, yaw=20 + k * 50)
        ob("Cover", (x, 0.006, -0.24), (0.13, 0.004, 0.1), cols[k], yaw=20 + k * 50)
    colbox(0, -0.75, 0.75, 0.0, 1.8, -0.3, 0.3)


def kitchen_counter():
    """A run of kitchen base units: painted doors and drawers (one door gone, pipes inside), a
    chipped formica worktop, a steel sink full of dirty dishes, a chrome tap, a tiled upstand,
    a dented toaster and a kettle."""
    L = 1.3
    ob("Carcass", (0, 0.47, 0.03), (L - 0.02, 0.4, 0.32), "city_paintwood")
    ob("Toe", (0, 0.045, 0.0), (L - 0.04, 0.045, 0.28), "black")
    ob("Top", (0, 0.91, 0.0), (L, 0.025, 0.35), "formica")
    ob("TopEdge", (0, 0.905, -0.356), (L, 0.025, 0.004), "chrome")
    for k, x in enumerate((-1.15, 0.2, 0.45, 0.8, 1.15)):
        ob("Chip", (x, 0.94, -0.3 + (k % 2) * 0.1), (0.03, 0.002, 0.02), "wood")
    ob("Upstand", (0, 1.0, 0.325), (L - 0.01, 0.07, 0.015), "tile")
    for k in range(17):
        ob("Grout", (-L + 0.15 * k + 0.07, 1.0, 0.304), (0.004, 0.068, 0.002), "beige")
    # units: 4 bays; bay 1 door missing
    for i in range(4):
        cx = -0.975 + i * 0.65
        ob("DrawerFront", (cx, 0.78, -0.3), (0.29, 0.07, 0.012), "city_paintwood_green")
        ob("DrawerPull", (cx, 0.78, -0.318), (0.08, 0.01, 0.012), "chrome")
        if i == 1:
            ob("Void", (cx, 0.39, 0.0), (0.29, 0.3, 0.28), "dark")
            ob("ShelfIn", (cx, 0.36, -0.05), (0.28, 0.01, 0.22), "city_plywood")
            tube("Pipe", (cx - 0.1, 0.1, 0.25), (cx - 0.1, 0.65, 0.25), 0.025, "chrome", 6)
            tube("Trap", (cx - 0.1, 0.65, 0.25), (cx + 0.05, 0.6, 0.1), 0.03, "steel", 6)
            cyl("Bucket", cx + 0.1, 0.1, 0.3, -0.08, 0.1, "red", 10)
            ob("Hinge", (cx - 0.3, 0.55, -0.31), (0.01, 0.03, 0.01), "steel_dk")
            continue
        ob("Door", (cx, 0.39, -0.305), (0.29, 0.29, 0.014), "city_paintwood_green", roll=(3 if i == 3 else 0))
        ob("DoorPanel", (cx, 0.39, -0.322), (0.24, 0.24, 0.004), "city_paintwood", roll=(3 if i == 3 else 0))
        ob("Knob", (cx + 0.2, 0.6, -0.338), (0.015, 0.015, 0.012), "chrome")
    # sink over bay 1, with tap and dishes
    sx = -0.325
    ob("SinkRim", (sx, 0.94, 0.0), (0.32, 0.006, 0.24), "chrome")
    ob("Basin", (sx, 0.85, 0.0), (0.28, 0.07, 0.2), "steel_dk")
    tube("Tap", (sx, 0.94, 0.27), (sx, 1.12, 0.27), 0.015, "chrome", 6)
    tube("Spout", (sx, 1.12, 0.27), (sx, 1.1, 0.12), 0.014, "chrome", 6)
    for s in (-1, 1):
        cyl("TapHead", sx + s * 0.1, 0.94, 0.99, 0.27, 0.02, "chrome", 6)
    for k in range(4):
        cyl("Plate", sx - 0.05, 0.952 + k * 0.012, 0.96 + k * 0.012, 0.0 + k * 0.01, 0.1, "white", 10)
    cyl("Cup", sx + 0.15, 0.952, 1.02, -0.08, 0.035, "blue", 8)
    # toaster and kettle
    ob("Toaster", (0.55, 1.02, 0.1), (0.13, 0.085, 0.08), "chrome", yaw=-10)
    ob("Slots", (0.55, 1.109, 0.1), (0.09, 0.003, 0.05), "black", yaw=-10)
    ball("ToasterDent", (0.62, 1.03, 0.02), 0.04, "steel_dk")
    cyl("Kettle", 1.0, 0.935, 1.1, 0.15, 0.09, "red", 10)
    ball("KettleLid", (1.0, 1.1, 0.15), 0.06, "red", 2, 10)
    tube("KettleSpout", (0.92, 1.0, 0.15), (0.84, 1.08, 0.15), 0.015, "red", 6)
    colbox(0, -1.3, 1.3, 0.0, 0.94, -0.35, 0.35)


DOOR_STILE = 0.12  # stile width: the same on every leaf, whatever its size (no stretching)
DOOR_T = 0.0225  # half the leaf's thickness (4.5 cm)


def _cash(x, y, z, r, yaw=0.0):
    """A banded bundle of bills lying at height y."""
    ob("Cash", (x, y + 0.025, z), (0.08, 0.025, 0.036), "green", yaw=yaw)
    ob("CashBand", (x, y + 0.025, z), (0.018, 0.033, 0.044), "paper", yaw=yaw)


def _coin_bag(x, y, z, s, seed):
    """A tied canvas money bag, s its radius, standing at height y."""
    n = 10
    _hull("CoinBag", [(x + q * math.cos(2 * math.pi * i / n), y + h, z + q * 0.85 * math.sin(2 * math.pi * i / n))
                      for (q, h) in ((s * 0.8, 0.0), (s, s * 0.5), (s * 0.9, s * 1.05), (s * 0.35, s * 1.6)) for i in range(n)], "fabric", False)
    cyl("BagTie", x, y + s * 1.52, y + s * 1.68, z, s * 0.4, "brass", 8)
    _hull("BagNeck", [(x + q * math.cos(2 * math.pi * i / 8), y + h, z + q * math.sin(2 * math.pi * i / 8))
                      for (q, h) in ((s * 0.3, s * 1.6), (s * 0.55, s * 2.0)) for i in range(8)], "fabric", False)


def _gold_bar(x, y, z, yaw=0.0):
    R = _rot(yaw)
    pts = [(sx * a, h, sz * b) for (a, b, h) in ((0.1, 0.042, 0.0), (0.085, 0.028, 0.05)) for sx in (-1, 1) for sz in (-1, 1)]
    _hull("GoldBar", [tuple(Vector((x, y, z)) + R @ Vector(p)) for p in pts], "gold_bar", False)


def teller_counter():
    """A bank teller's counter: a panelled walnut front between marble piers, a green marble top,
    a brass cage with an arched pay window (one bar wrenched aside), the teller's drawer, cash,
    coins, stamp, scales and a bell. Customers stand at -Z."""
    ob("Body", (0, 0.45, 0.02), (0.96, 0.45, 0.35), "city_walnut")
    ob("Kick", (0, 0.06, -0.345), (0.95, 0.06, 0.02), "city_marble_green")
    for x in (-0.91, 0.0, 0.91):
        ob("Pier", (x, 0.44, -0.35), (0.075, 0.44, 0.035), "city_marble")
        ob("PierCap", (x, 0.85, -0.355), (0.09, 0.03, 0.05), "city_marble")
    for x in (-0.455, 0.455):
        ob("Panel", (x, 0.49, -0.335), (0.3, 0.29, 0.012), "city_oak")
        ob("PanelField", (x, 0.49, -0.35), (0.22, 0.21, 0.012), "city_walnut")
        tube("Medallion", (x, 0.49, -0.355), (x, 0.49, -0.375), 0.11, "brass", 16)
        ob("MedallionBar", (x, 0.49, -0.38), (0.018, 0.075, 0.006), "city_walnut")
    ob("TopSlab", (0, 0.91, 0), (1.0, 0.03, 0.4), "city_marble_green")
    ob("TopEdge", (0, 0.865, -0.375), (0.97, 0.012, 0.018), "brass")
    # the cage, over the front edge of the top
    zc = -0.22
    for x in (-0.96, -0.32, 0.32, 0.96):
        ob("Post", (x, 1.46, zc), (0.025, 0.52, 0.025), "brass")
        ob("PostFoot", (x, 0.96, zc), (0.045, 0.022, 0.045), "brass")
        ball("Finial", (x, 2.02, zc), 0.045, "brass", 5, 10)
    ob("RailTop", (0, 1.93, zc), (0.985, 0.028, 0.034), "brass")
    for (x0, x1) in ((-0.96, -0.32), (0.32, 0.96)):
        ob("RailLow", ((x0 + x1) / 2, 1.06, zc), ((x1 - x0) / 2, 0.016, 0.02), "brass")
        for k in range(1, 6):
            x = x0 + (x1 - x0) * k / 6.0
            if x0 > 0 and k == 3:  # wrenched aside
                tube("Bar", (x, 1.06, zc), (x + 0.07, 1.42, zc - 0.05), 0.011, "brass", 6)
                tube("Bar", (x + 0.07, 1.42, zc - 0.05), (x, 1.92, zc), 0.011, "brass", 6)
            else:
                tube("Bar", (x, 1.06, zc), (x, 1.92, zc), 0.011, "brass", 6)
    # the pay window: an arch between the middle posts, short bars over it
    arch = [(0.3 * math.cos(math.pi * i / 10), 1.42 + 0.2 * math.sin(math.pi * i / 10)) for i in range(11)]
    for (p, q) in zip(arch, arch[1:]):
        tube("Arch", (p[0], p[1], zc), (q[0], q[1], zc), 0.014, "brass", 6)
    for k in range(1, 6):
        x = -0.3 + 0.1 * k
        tube("Bar", (x, 1.42 + 0.2 * math.sqrt(max(0.0, 1 - (x / 0.3) ** 2)), zc), (x, 1.92, zc), 0.011, "brass", 6)
    ob("Plate", (0, 1.83, zc - 0.045), (0.24, 0.06, 0.012), "city_walnut")
    for (x, w) in ((-0.16, 0.018), (-0.1, 0.025), (-0.04, 0.018), (0.02, 0.018), (0.08, 0.025), (0.15, 0.018)):
        ob("PlateLetter", (x, 1.83, zc - 0.061), (w, 0.028, 0.004), "brass")
    # on the top
    ob("Tray", (0, 0.952, -0.2), (0.2, 0.012, 0.1), "steel")
    for (x, z, yaw) in ((-0.62, 0.1, 10), (-0.6, 0.2, -14), (-0.42, 0.14, 70)):
        _cash(x, 0.94, z, 0, yaw)
    _cash(-0.61, 0.99, 0.14, 0, 35)
    for (x, n) in ((0.2, 5), (0.27, 3), (0.34, 7)):
        cyl("Coins", x, 0.94, 0.94 + 0.012 * n, 0.18, 0.026, "gold", 12)
    ob("Ledger", (0.62, 0.953, 0.12), (0.16, 0.013, 0.12), "book_r", yaw=12)
    ob("LedgerPage", (0.62, 0.971, 0.12), (0.145, 0.006, 0.108), "paper", yaw=12)
    cyl("StampBase", -0.18, 0.94, 0.965, 0.2, 0.035, "black", 10)
    cyl("StampGrip", -0.18, 0.965, 1.05, 0.2, 0.014, "city_walnut", 8)
    ball("StampKnob", (-0.18, 1.06, 0.2), 0.024, "city_walnut", 4, 8)
    cyl("BellBase", -0.2, 0.94, 0.952, -0.34, 0.04, "steel_dk", 10)
    ball("Bell", (-0.2, 0.952, -0.34), 0.034, "chrome", 3, 10)
    ob("Drawer", (0.45, 0.74, 0.385), (0.24, 0.07, 0.05), "city_oak")
    ob("DrawerPull", (0.45, 0.74, 0.442), (0.06, 0.012, 0.01), "brass")
    colbox(0, -1.0, 1.0, 0.0, 0.94, -0.4, 0.4)
    colbox(1, -1.0, 1.0, 0.94, 2.0, zc - 0.05, zc + 0.05)


def vault_shelf():
    """A bolted steel vault rack: four shelves of cash bundles, canvas coin bags and gold bars,
    half cleaned out, the second shelf knocked askew. Front towards -Z."""
    for x in (-0.81, 0.81):
        for z in (-0.21, 0.21):
            ob("Upright", (x, 0.9, z), (0.03, 0.9, 0.03), "city_vault_steel")
        ob("Foot", (x, 0.02, 0), (0.05, 0.02, 0.25), "steel_dk")
        tube("Brace", (x, 0.15, -0.2), (x, 1.65, 0.2), 0.012, "steel_dk", 6)
    ob("Back", (0, 0.95, 0.228), (0.79, 0.8, 0.008), "steel_dk")
    ys = (0.2, 0.68, 1.16, 1.7)
    for (i, y) in enumerate(ys):
        ob("Shelf", (0, y, 0), (0.8, 0.018, 0.22), "city_vault_steel", roll=0.0)
        ob("ShelfLip", (0, y + 0.004, -0.226), (0.785, 0.03, 0.01), "rust" if i == 1 else "steel")
        for x in (-0.81, 0.81):
            cyl("Bolt", x, y - 0.012, y + 0.012, -0.245, 0.012, "brass", 6)
    r = rng(877)
    y = ys[0] + 0.018
    for (x, s, sd) in ((-0.55, 0.14, 1), (-0.22, 0.12, 2), (0.5, 0.15, 3)):
        _coin_bag(x, y, 0.0, s, sd)
    y = ys[1] + 0.018
    for k in range(4):
        _gold_bar(-0.62 + 0.105 * k, y, 0.0, 90)
    for k in range(3):
        _gold_bar(-0.57 + 0.105 * k, y + 0.05, 0.0, 90)
    _gold_bar(0.25, y, -0.05, 24)
    y = ys[2] + 0.018
    for i in range(3):
        for j in range(2):
            for k in range(r.randint(1, 4)):
                _cash(-0.62 + 0.19 * i, y + 0.052 * k, -0.07 + 0.12 * j, r, r.uniform(-4, 4))
    _cash(0.32, y, -0.03, r, 38)
    ob("CashBox", (0.58, y + 0.07, 0.02), (0.13, 0.07, 0.09), "green_tin")
    ob("CashBoxGrip", (0.58, y + 0.148, 0.02), (0.05, 0.008, 0.012), "brass")
    y = ys[3] + 0.018
    ob("Crate", (-0.4, y + 0.04, 0.0), (0.28, 0.04, 0.16), "city_plywood")
    colbox(0, -0.84, 0.84, 0.0, 1.72, -0.25, 0.24)


def _door_panels(w, h):
    """The four panels (x0, x1, y0, y1) of a w x h leaf: stiles DOOR_STILE wide, an 8 cm middle
    stile, a 30 cm bottom rail, the lock rail at 1.0-1.18 m, an 18 cm top rail."""
    m = w * 0.5
    return [(DOOR_STILE, m - 0.04, 1.18, h - 0.18), (m + 0.04, w - DOOR_STILE, 1.18, h - 0.18),
            (DOOR_STILE, m - 0.04, 0.3, 1.0), (m + 0.04, w - DOOR_STILE, 0.3, 1.0)]


def _door_chips(w, h, rc, n, big):
    """n paint chips (cx, cy, half x, half y, roll) on a w x h leaf's face, on its stiles and rails
    only (where paint chips on a panel door): each inside one strip, clear of the hinges, the knob's
    grime and rose, the kick plate and the panel beads, and of each other (a chip on a panel, or on
    another chip, shares its plane: z-fighting)."""
    m = w * 0.5
    zones = [(0.02, DOOR_STILE - 0.005, 0.22, h - 0.01),  # hinge stile
             (w - DOOR_STILE + 0.005, w - 0.02, 0.22, 0.84), (w - DOOR_STILE + 0.005, w - 0.02, 1.28, h - 0.01),  # latch stile
             (m - 0.035, m + 0.035, 0.3, 1.0), (m - 0.035, m + 0.035, 1.18, h - 0.18),  # middle stile
             (DOOR_STILE, w - DOOR_STILE, 0.21, 0.27),  # bottom rail, over the kick plate
             (DOOR_STILE, w - 0.24, 1.03, 1.15),  # lock rail, short of the grime
             (DOOR_STILE, w - DOOR_STILE, h - 0.15, h - 0.01)]  # top rail
    areas = [(z[1] - z[0]) * (z[3] - z[2]) for z in zones]
    out = []
    for _try in range(n * 30):
        if len(out) == n:
            break
        z = rc.choices(zones, weights=areas)[0]
        hx = min(rc.uniform(0.015, 0.04) * big, (z[1] - z[0]) * 0.5 - 0.003)
        hy = min(rc.uniform(0.01, 0.03) * big, (z[3] - z[2]) * 0.5 - 0.003)
        rl = rc.uniform(-8, 8)
        # Its turned extent, kept inside the strip.
        ex = hx * abs(math.cos(math.radians(rl))) + hy * abs(math.sin(math.radians(rl)))
        ey = hx * abs(math.sin(math.radians(rl))) + hy * abs(math.cos(math.radians(rl)))
        if z[1] - z[0] < 2 * ex + 0.002 or z[3] - z[2] < 2 * ey + 0.002:
            continue
        cx, cy = rc.uniform(z[0] + ex, z[1] - ex), rc.uniform(z[2] + ey, z[3] - ey)
        if any(abs(cx - o[0]) < ex + o[5] + 0.01 and abs(cy - o[1]) < ey + o[6] + 0.01 for o in out):
            continue
        out.append((cx, cy, hx, hy, rl, ex, ey))
    return [o[:5] for o in out]


FONT35 = {
    "A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "111 100 100 100 111", "E": "111 100 110 100 111",
    "F": "111 100 110 100 100", "G": "111 100 101 101 111", "H": "101 101 111 101 101", "I": "111 010 010 010 111",
    "K": "101 101 110 101 101", "L": "100 100 100 100 111", "N": "111 101 101 101 101", "O": "111 101 101 101 111",
    "P": "111 101 111 100 100", "R": "111 101 110 101 101", "S": "111 100 111 001 111", "T": "111 010 010 010 010",
    "U": "101 101 101 101 111", "W": "101 101 101 111 101", " ": "000 000 000 000 000",
    "D": "110 101 101 101 110", "J": "001 001 001 101 111", "M": "101 111 111 101 101", "Q": "111 101 101 111 001",
    "V": "101 101 101 101 010", "X": "101 101 010 101 101", "Y": "101 101 010 010 010", "Z": "111 001 010 100 111",
    "0": "111 101 101 101 111", "5": "111 100 111 001 111", "9": "111 101 111 001 111",
}


def block_text(put, text, a, y, u, right=1):
    """Block letters (3 x 5 cells of u) centered on (a, y): put(a0, a1, y0, y1) per run of cells.
    right: +1 / -1, which way along a the reader's right is."""
    x = -(4 * len(text) - 1) * u / 2
    for ch in text:
        for (j, row) in enumerate(FONT35[ch].split()):
            i = 0
            while i < 3:
                k = i
                while k < 3 and row[k] == "1":
                    k += 1
                if k > i:
                    e0, e1 = sorted((a + right * (x + i * u), a + right * (x + k * u)))
                    put(e0, e1, y + (1.5 - j) * u, y + (2.5 - j) * u)
                i = k + 1
        x += 4 * u


COLORS.update(roles({"leaf": "leaf", "leaf2": "leaf_lt", "stem": "wood_dk"}))
COLORS.update(roles({"velvet": "red_dk", "velvet_dk": "maroon", "popcorn": "bulb"}))


def theater_seats():
    """Four theater seats in a row on iron standards: walnut shells, buttoned velvet, most seats
    tipped up, one down with a bucket of popcorn, one torn out. Front towards -Z."""
    xs = (-0.84, -0.28, 0.28, 0.84)
    for k in range(5):
        x = -1.12 + 0.56 * k
        ob("Standard", (x, 0.31, 0.06), (0.018, 0.29, 0.035), "steel_dk")
        ob("StandardFoot", (x, 0.012, 0.06), (0.03, 0.012, 0.2), "steel_dk")
        ob("StandardArm", (x, 0.58, -0.05), (0.016, 0.02, 0.2), "steel_dk")
        ob("Armrest", (x, 0.615, -0.05), (0.03, 0.016, 0.22), "city_oak")
    H2 = lambda base, x, hw, pts, mk: _hull(base, [(x + e * hw, y, z) for e in (-1, 1) for (y, z) in pts], mk, False)
    for (k, x) in enumerate(xs):
        H2("BackShell", x, 0.25, ((0.4, 0.2), (0.4, 0.225), (0.98, 0.33), (0.98, 0.36)), "city_walnut")
        H2("BackPad", x, 0.215, ((0.45, 0.14), (0.45, 0.205), (0.93, 0.25), (0.93, 0.32)), "velvet")
        for (dx, t) in ((-0.1, 0.35), (0.1, 0.35), (0.0, 0.6), (-0.1, 0.85), (0.1, 0.85)):
            ob("Button", (x + dx, 0.45 + 0.48 * t, 0.139 + 0.11 * t), (0.013, 0.013, 0.008), "gold")
        ob("SeatNumber", (x, 0.9, 0.357), (0.04, 0.022, 0.012), "brass")
        if k == 1:  # down
            ob("SeatPan", (x, 0.405, -0.1), (0.235, 0.018, 0.22), "city_walnut")
            ob("SeatPad", (x, 0.458, -0.1), (0.225, 0.035, 0.21), "velvet")
            lo, hi = (0.07, 0.493), (0.1, 0.69)
            _hull("Bucket", [(x + q * math.cos(t), y, -0.12 + q * math.sin(t)) for (q, y) in (lo, hi) for t in [2 * math.pi * i / 10 for i in range(10)]], "red", False)
            g = rng(631)
            for _i in range(9):
                ob("Popcorn", (x + g.uniform(-0.06, 0.06), 0.7 + g.uniform(0.0, 0.02), -0.12 + g.uniform(-0.06, 0.06)), (0.018, 0.016, 0.018), "popcorn", yaw=g.uniform(0, 90), roll=g.uniform(0, 45))
        elif k != 3:  # tipped up
            H2("SeatPan", x, 0.235, ((0.43, 0.035), (0.43, 0.065), (0.83, 0.1), (0.83, 0.13)), "city_walnut")
            H2("SeatPad", x, 0.222, ((0.45, 0.072), (0.45, 0.12), (0.81, 0.137), (0.81, 0.18)), "velvet_dk")
        else:  # torn out: the bare hinge bar, stuffing coming out of the back
            ob("HingeBar", (x, 0.42, 0.1), (0.262, 0.012, 0.012), "steel_dk")
            ob("Stuffing", (x - 0.06, 0.62, 0.17), (0.07, 0.05, 0.025), "cream", roll=24)
            ob("Stuffing", (x + 0.05, 0.69, 0.185), (0.045, 0.04, 0.025), "cream", roll=-15)
    # The backs' top falls 60 degrees to the front (as lib.CREST): a row is no place to stand and look out from.
    colhull(0, [(x, y, z) for x in (-1.15, 1.15) for (y, z) in ((0.0, 0.1), (0.0, 0.36), (0.53, 0.1), (0.98, 0.36))])
    colbox(1, -1.15, 1.15, 0.0, 0.5, -0.32, 0.1)


def ticket_booth():
    """A lobby ticket booth: a panelled walnut base, a brass-barred window, a lit TICKETS board with
    bulbs round it. Front towards -Z (the clerk's light hangs in ticket_booth.tscn)."""
    ob("Plinth", (0, 0.06, 0), (0.78, 0.06, 0.58), "black")
    ob("Base", (0, 0.555, 0), (0.75, 0.435, 0.55), "city_walnut")
    for x in (-0.49, 0.0, 0.49):
        ob("PanelRim", (x, 0.56, -0.56), (0.215, 0.33, 0.012), "city_oak")
        ob("PanelField", (x, 0.56, -0.575), (0.165, 0.28, 0.008), "velvet")
    for s in (-1, 1):
        ob("SideRim", (s * 0.76, 0.56, 0), (0.012, 0.33, 0.45), "city_oak")
        ob("SideField", (s * 0.775, 0.56, 0), (0.008, 0.28, 0.4), "velvet")
    ob("Sill", (0, 1.02, 0), (0.8, 0.03, 0.6), "city_marble")
    for x in (-0.7, 0.7):
        for z in (-0.5, 0.5):
            ob("Post", (x, 1.525, z), (0.05, 0.475, 0.05), "city_walnut")
            ob("PostCap", (x, 1.95, z), (0.065, 0.025, 0.065), "gold")
    ob("BackWall", (0, 1.525, 0.5), (0.65, 0.475, 0.03), "city_walnut")
    for k in range(7):
        ob("BackCurtain", (-0.54 + 0.18 * k, 1.5, 0.45), (0.07, 0.42, 0.018), "velvet" if k % 2 else "velvet_dk")
    for k in range(8):  # the brass bars, a gap in the middle to pass the tickets
        x = -0.56 + 0.16 * k
        y0 = 1.32 if k in (3, 4) else 1.05
        cyl("Bar", x, y0, 2.0, -0.5, 0.011, "brass", 6)
    ob("BarRail", (0, 1.32, -0.5), (0.65, 0.014, 0.016), "brass")
    for s in (-1, 1):
        ob("SidePane", (s * 0.7, 1.5, 0), (0.005, 0.43, 0.45), "city_glass")
    ob("Roll", (0.3, 1.1, -0.15), (0.07, 0.05, 0.05), "red")
    ob("TicketStrip", (0.3, 1.054, -0.33), (0.03, 0.003, 0.13), "yellow", yaw=8)
    ob("CashBox", (-0.3, 1.11, 0.1), (0.15, 0.06, 0.11), "green_tin")
    ob("Roof", (0, 2.04, 0), (0.8, 0.04, 0.6), "city_walnut")
    ob("Board", (0, 2.23, -0.02), (0.72, 0.15, 0.5), "velvet")
    ob("BoardLit", (0, 2.23, -0.528), (0.6, 0.105, 0.008), "marquee")
    block_text(lambda a0, a1, y0, y1: ob("Letter", ((a0 + a1) / 2, (y0 + y1) / 2, -0.541), ((a1 - a0) / 2, (y1 - y0) / 2, 0.005), "black"),
               "TICKETS", 0.0, 2.23, 0.034, -1)
    for k in range(9):
        for y in (2.1, 2.36):
            ball("Bulb", (-0.66 + 0.165 * k, y, -0.53), 0.018, "bulb", 3, 6)
    colbox(0, -0.8, 0.8, 0.0, 2.4, -0.6, 0.6)


def popcorn_counter():
    """A concession counter with a popcorn machine on it: striped front, glass case half full, a
    kettle, buckets, a spill. Front towards -Z."""
    ob("Kick", (0, 0.05, 0.02), (0.95, 0.05, 0.34), "black")
    ob("Body", (0, 0.52, 0.01), (0.97, 0.42, 0.36), "city_walnut")
    for k in range(12):
        ob("Stripe", (-0.88 + 0.16 * k, 0.52, -0.358), (0.08, 0.36, 0.008), "red" if k % 2 else "cream")
    for y in (0.14, 0.9):
        ob("FrontRail", (0, y, -0.365), (0.97, 0.025, 0.018), "brass")
    ob("Top", (0, 0.97, 0), (1.0, 0.03, 0.4), "city_marble")
    X = -0.42
    ob("MachineBase", (X, 1.06, 0.02), (0.33, 0.06, 0.28), "red")
    for dx in (-0.3, 0.3):
        for z in (-0.23, 0.27):
            ob("MachinePost", (X + dx, 1.37, z), (0.018, 0.25, 0.018), "brass")
    for (c, h) in (((X, 1.37, -0.23), (0.28, 0.25, 0.004)), ((X, 1.37, 0.27), (0.28, 0.25, 0.004)), ((X - 0.3, 1.37, 0.02), (0.004, 0.25, 0.23)), ((X + 0.3, 1.37, 0.02), (0.004, 0.25, 0.23))):
        ob("MachinePane", c, h, "city_glass")
    g = rng(641)
    _hull("PopcornHeap", [(X + dx, y, 0.02 + dz) for (dx, dz, y) in ((-0.27, -0.2, 1.122), (0.27, -0.2, 1.122), (-0.27, 0.2, 1.122), (0.27, 0.2, 1.122), (-0.27, 0.2, 1.24), (0.0, 0.1, 1.3), (0.27, -0.1, 1.2))], "popcorn", False)
    for _i in range(16):
        ob("Popcorn", (X + g.uniform(-0.2, 0.2), 1.27 + g.uniform(-0.03, 0.04), 0.06 + g.uniform(-0.1, 0.1)), (0.02, 0.018, 0.02), "popcorn", yaw=g.uniform(0, 90), roll=g.uniform(0, 45))
    cyl("Kettle", X, 1.42, 1.54, 0.05, 0.09, "chrome", 12)
    cyl("KettleRod", X, 1.54, 1.63, 0.05, 0.012, "steel_dk", 6)
    ob("MachineRoof", (X, 1.66, 0.02), (0.35, 0.04, 0.3), "red")
    ob("MachineSign", (X, 1.79, 0.02), (0.3, 0.09, 0.03), "marquee")
    block_text(lambda a0, a1, y0, y1: ob("Letter", ((a0 + a1) / 2, (y0 + y1) / 2, -0.018), ((a1 - a0) / 2, (y1 - y0) / 2, 0.005), "black"),
               "POPCORN", X, 1.79, 0.019, -1)
    for (x, z, n) in ((0.25, 0.1, 4), (0.5, 0.15, 2)):
        for i in range(n):
            y = 1.0 + 0.045 * i
            _hull("Bucket", [(x + q * math.cos(t), yy, z + q * math.sin(t)) for (q, yy) in ((0.065, y), (0.09, y + 0.16)) for t in [2 * math.pi * j / 10 for j in range(10)]], "red" if i % 2 == 0 else "cream", False)
    for _i in range(14):
        ob("Popcorn", (g.uniform(0.0, 0.85), 1.016, g.uniform(-0.33, -0.08)), (0.016, 0.014, 0.016), "popcorn", yaw=g.uniform(0, 90))
    colbox(0, -1.0, 1.0, 0.0, 1.0, -0.4, 0.4)
    colbox(1, -0.77, -0.07, 1.0, 1.7, -0.28, 0.32)


def _ring_hull(base, cx, cz, prof, mk, n=14):
    """One hull per step of a round profile [(y, r), ...]."""
    for (a, b) in zip(prof, prof[1:]):
        _hull(base, [(cx + r_ * math.cos(2 * math.pi * i / n), y, cz + r_ * math.sin(2 * math.pi * i / n)) for (y, r_) in (a, b) for i in range(n)], mk, False)


def mall_kiosk():
    """A mall cart selling phone cases and sunglasses: a wheeled base, shelves of stock, a pegboard
    spine, a striped canopy on slim posts with a lit DEALS board. Front towards -Z."""
    ob("Base", (0, 0.47, 0), (0.86, 0.35, 0.5), "city_panel_orange")
    ob("Kick", (0, 0.09, 0), (0.8, 0.05, 0.44), "black")
    for x in (-0.68, 0.68):
        for z in (-0.4, 0.4):
            _hull("Wheel", [(x + e, 0.07 + 0.07 * math.cos(t), z + 0.07 * math.sin(t)) for e in (-0.025, 0.025) for t in [2 * math.pi * i / 10 for i in range(10)]], "rubber", False)
    for s in (-1, 1):
        for x in (-0.56, 0.0, 0.56):
            ob("Drawer", (x, 0.48, s * 0.507), (0.255, 0.28, 0.01), "cream")
            ob("DrawerPull", (x, 0.66, s * 0.526), (0.09, 0.012, 0.012), "chrome")
    ob("Top", (0, 0.845, 0), (0.9, 0.025, 0.54), "city_oak")
    ob("Spine", (0, 1.3, 0), (0.78, 0.43, 0.025), "city_plywood")
    g = rng(701)
    cols = ("pink", "yellow", "blue", "green", "orange", "purple", "red")
    for s in (-1, 1):
        for j in range(3):  # phone cases on their pegs, a few gone
            for i in range(9):
                if g.random() < 0.2:
                    continue
                x, y = -0.64 + 0.16 * i, 1.08 + 0.21 * j
                ob("Case", (x, y, s * 0.045), (0.042, 0.075, 0.007), g.choice(cols), roll=g.uniform(-7, 7))
                ob("Peg", (x, y + 0.088, s * 0.052), (0.005, 0.005, 0.027), "chrome")
        ob("Tray", (0, 0.885, s * 0.3), (0.8, 0.015, 0.17), "black")
        for i in range(7):  # sunglasses laid out
            if i == 4:
                continue
            x, c = -0.66 + 0.22 * i, g.choice(cols)
            for e in (-1, 1):
                ob("Lens", (x + e * 0.036, 0.923, s * 0.33), (0.029, 0.019, 0.005), "black")
                ob("Arm", (x + e * 0.069, 0.921, s * 0.28), (0.004, 0.006, 0.055), c)
            ob("Bridge", (x, 0.931, s * 0.331), (0.07, 0.005, 0.008), c)
    for x in (-0.82, 0.82):
        for z in (-0.46, 0.46):
            ob("Post", (x, 1.49, z), (0.018, 0.62, 0.018), "steel_dk")
    for k in range(10):  # the canopy: a striped ridge roof
        x = -0.95 + 0.19 * k
        for s in (-1, 1):
            _hull("Canopy", [(x + e, y + t, z) for e in (0.0, 0.19) for (y, z) in ((2.08, s * 0.62), (2.36, 0.0)) for t in (0.0, 0.03)], "red" if k % 2 else "cream", False)
    for s in (-1, 1):
        ob("Board", (0, 1.96, s * 0.49), (0.81, 0.125, 0.025), "black")
        ob("BoardLit", (0, 1.96, s * 0.521), (0.74, 0.095, 0.008), "marquee")
        block_text(lambda a0, a1, y0, y1: ob("Letter", ((a0 + a1) / 2, (y0 + y1) / 2, s * 0.534), ((a1 - a0) / 2, (y1 - y0) / 2, 0.005), "black"), "DEALS", 0.0, 1.96, 0.032, s)
    colbox(0, -0.9, 0.9, 0.0, 0.88, -0.54, 0.54)
    colhull(1, [(x, y, z) for x in (-0.95, 0.95) for (y, z) in ((0.88, -0.5), (0.88, 0.5), (1.4, -0.5), (1.4, 0.5), (2.39, 0.0))])


def mall_bench():
    """A mall bench: oak slats on two bent steel frames, one slat gone, a forgotten shopping bag and
    cup. Front towards -Z."""
    for x in (-0.72, 0.72):
        ob("Foot", (x, 0.015, 0), (0.035, 0.015, 0.25), "steel_dk")
        ob("Leg", (x, 0.21, -0.2), (0.03, 0.18, 0.018), "steel_dk")
        ob("Leg", (x, 0.21, 0.2), (0.03, 0.18, 0.018), "steel_dk")
        ob("Beam", (x, 0.41, 0), (0.03, 0.022, 0.25), "steel_dk")
        _hull("BackArm", [(x + e, y, z) for e in (-0.03, 0.03) for (y, z) in ((0.39, 0.2), (0.39, 0.245), (0.84, 0.32), (0.84, 0.345))], "steel_dk", False)
    for k in range(5):
        if k != 2:
            ob("Slat", (0, 0.45, -0.2 + 0.095 * k), (0.95, 0.018, 0.04), "city_oak")
    ob("SlatBroken", (-0.55, 0.45, -0.01), (0.4, 0.018, 0.04), "city_oak")
    for (y, z) in ((0.58, 0.213), (0.7, 0.233), (0.81, 0.252)):
        ob("BackSlat", (0, y, z), (0.95, 0.045, 0.015), "city_oak", pitch=9)
    _hull("Bag", [(0.55 + x, y, -0.06 + z) for (y, hx, hz) in ((0.468, 0.15, 0.07), (0.8, 0.165, 0.05)) for x in (-hx, hx) for z in (-hz, hz)], "pink", False)
    ob("BagMark", (0.55, 0.63, -0.128), (0.07, 0.07, 0.008), "cream", pitch=-3)
    for e in (-0.06, 0.06):
        tube("BagHandle", (0.55 + e, 0.795, -0.06), (0.55 + e * 0.5, 0.9, -0.06), 0.006, "cream", 6)
    tube("BagHandle", (0.52, 0.9, -0.06), (0.58, 0.9, -0.06), 0.006, "cream", 6)
    _ring_hull("Cup", -0.72, -0.13, [(0.468, 0.032), (0.6, 0.043)], "red", 10)
    _ring_hull("CupLid", -0.72, -0.13, [(0.6, 0.047), (0.615, 0.042)], "cream", 10)
    tube("Straw", (-0.72, 0.61, -0.13), (-0.7, 0.71, -0.13), 0.006, "yellow", 6)
    colhull(0, [(x, y, z) for x in (-0.95, 0.95) for (y, z) in ((0.0, -0.25), (0.0, 0.3), (0.47, -0.25), (0.47, 0.2), (0.86, 0.345))])


def mall_planter():
    """A square concrete planter with an oak rim seat: an overgrown palm that outlived the mall, its
    old fronds brown, ferns and weeds over the edge. Origin at the base's middle."""
    ob("Plinth", (0, 0.05, 0), (0.66, 0.05, 0.66), "black")
    ob("Body", (0, 0.3, 0), (0.72, 0.2, 0.72), "city_concrete")
    for (x, z, hx, hz) in ((0, -0.69, 0.8, 0.11), (0, 0.69, 0.8, 0.11), (-0.69, 0, 0.11, 0.58), (0.69, 0, 0.11, 0.58)):
        ob("Rim", (x, 0.525, z), (hx, 0.025, hz), "city_oak")
    ob("Soil", (0, 0.505, 0), (0.57, 0.02, 0.57), "dirt")
    g = rng(711)
    p = [(0.0, 0.5, 0.0), (0.05, 1.05, 0.03), (0.03, 1.6, 0.08), (0.1, 2.15, 0.1)]
    for (k, (a, b)) in enumerate(zip(p, p[1:])):
        tube("Trunk", a, b, 0.1 - 0.018 * k, "wood", 9)
        tube("TrunkRing", (b[0], b[1] - 0.04, b[2]), (b[0], b[1] + 0.02, b[2]), 0.108 - 0.018 * k, "wood_dk", 9)
    top = p[-1]
    for k in range(13):  # fronds: three bent leaf segments each
        t = 2 * math.pi * k / 13 + g.uniform(-0.15, 0.15)
        dead = k % 4 == 1
        L, up = g.uniform(0.75, 1.0), (0.05 if dead else g.uniform(0.25, 0.6))
        mk = "stem" if dead else g.choice(("leaf", "leaf2"))
        u, v = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        spine = [(0.0, 0.0, 0.03), (0.35 * L, up * 0.7, 0.13), (0.7 * L, up * 0.5 - (0.45 if dead else 0.1), 0.11), (L, up * 0.1 - (0.9 if dead else 0.35), 0.015)]
        for (q0, q1) in zip(spine, spine[1:]):
            _hull("Frond", [(top[0] + u[0] * d + v[0] * e * w, top[1] + y + c, top[2] + u[1] * d + v[1] * e * w) for (d, y, w) in (q0, q1) for (e, c) in ((-1, -0.05 * w / 0.13), (1, -0.05 * w / 0.13), (0, 0.012))], mk, False)
    for k in range(9):
        tuft("Weeds", (g.uniform(-0.48, 0.48), 0.525, g.uniform(-0.48, 0.48)), g.uniform(0.25, 0.5), 720 + k)
    for (x, z, c) in ((0.3, -0.35, "red"), (-0.38, 0.2, "blue")):
        _can_lying(x, 0.56, z, c, yaw=g.uniform(0, 90))
    colbox(0, -0.8, 0.8, 0.0, 0.55, -0.8, 0.8)
    colhull(1, [(x, y, z) for (y, e) in ((0.55, 0.12), (1.9, 0.1)) for x in (0.03 - e, 0.03 + e) for z in (0.05 - e, 0.05 + e)] + [(0.1, 2.3, 0.1)])  # the trunk, to a point


def food_table():
    """A food-court table: a round laminate top on a steel post with four fixed stools, trays and
    a spilled lunch on it, one stool snapped off."""
    _ring_hull("Foot", 0, 0, [(0.0, 0.3), (0.03, 0.28)], "steel_dk", 16)
    cyl("Post", 0, 0.03, 0.71, 0, 0.045, "chrome", 12)
    _ring_hull("TopEdge", 0, 0, [(0.71, 0.49), (0.745, 0.5)], "chrome", 24)
    _ring_hull("Top", 0, 0, [(0.745, 0.485), (0.755, 0.48)], "city_enamel", 24)
    for k in range(4):
        t = math.pi / 4 + math.pi / 2 * k
        u = (math.cos(t), math.sin(t))
        X = lambda d, y: (d * u[0], y, d * u[1])
        tube("Arm", X(0.04, 0.2), X(0.72, 0.2), 0.024, "steel_dk", 8)
        tube("StoolPost", X(0.72, 0.18), X(0.72, 0.4 if k != 2 else 0.29), 0.024, "chrome", 8)
        if k != 2:
            _ring_hull("Stool", 0.72 * u[0], 0.72 * u[1], [(0.4, 0.15), (0.425, 0.175), (0.46, 0.165)], "orange" if k % 2 else "city_tile_teal", 14)
    ob("Tray", (-0.16, 0.766, -0.12), (0.19, 0.01, 0.13), "red", yaw=17)
    ob("Tray", (0.2, 0.766, 0.2), (0.19, 0.01, 0.13), "blue", yaw=-38)
    _ring_hull("Bun", -0.21, -0.1, [(0.777, 0.05), (0.8, 0.055)], "beige", 10)
    _ring_hull("Patty", -0.21, -0.1, [(0.8, 0.058), (0.815, 0.058)], "wood_dk", 10)
    _ring_hull("Bun", -0.21, -0.1, [(0.815, 0.055), (0.838, 0.045), (0.85, 0.02)], "beige", 10)
    g = rng(731)
    _hull("FryBox", [(-0.06 + x, y, -0.16 + z) for (y, hx, hz) in ((0.777, 0.03, 0.02), (0.84, 0.042, 0.025)) for x in (-hx, hx) for z in (-hz, hz)], "red", False)
    for _k in range(7):
        ob("Fry", (-0.06 + g.uniform(-0.025, 0.025), 0.855, -0.16 + g.uniform(-0.012, 0.012)), (0.005, 0.03, 0.005), "yellow", roll=g.uniform(-14, 14), pitch=g.uniform(-9, 9))
    _ring_hull("Cup", 0.16, 0.22, [(0.777, 0.03), (0.89, 0.042)], "cream", 10)
    _ring_hull("CupLid", 0.16, 0.22, [(0.89, 0.046), (0.903, 0.04)], "red", 10)
    _hull("Spill", [(0.2 + 0.09 * math.cos(t) * (1.0 + 0.3 * math.sin(3 * t)), y, -0.17 + 0.07 * math.sin(t)) for t in [2 * math.pi * i / 12 for i in range(12)] for y in (0.755, 0.763)], "wood_dk", False)
    n = 12
    colhull(0, [(0.5 * math.cos(2 * math.pi * i / n), y, 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n) for y in (0.0, 0.76)])
    i = 1
    for k in (0, 1, 3):
        t = math.pi / 4 + math.pi / 2 * k
        x, z = 0.72 * math.cos(t), 0.72 * math.sin(t)
        colbox(i, x - 0.15, x + 0.15, 0.0, 0.46, z - 0.15, z + 0.15)
        i += 1


def clothes_rack():
    """A double clothes rail, half looted: shirts and coats on hangers, a SALE card, a heap on the
    floor. Front towards -Z."""
    for x in (-0.8, 0.8):
        ob("Foot", (x, 0.02, 0), (0.025, 0.02, 0.28), "chrome")
        ob("Upright", (x, 0.74, 0), (0.018, 0.7, 0.018), "chrome")
    tube("Rail", (-0.82, 1.42, 0), (0.82, 1.42, 0), 0.016, "chrome", 8)
    tube("LowRail", (-0.8, 0.22, 0), (0.8, 0.22, 0), 0.012, "chrome", 8)
    g = rng(741)
    cols = ("pink", "yellow", "blue", "green", "orange", "purple", "red", "cream", "denim")
    for k in range(17):
        if k in (4, 5, 9, 13, 14):
            if k % 2:
                x = -0.72 + 0.09 * k
                tube("Hanger", (x, 1.34, -0.17), (x, 1.4, 0.0), 0.006, "steel", 6)
                tube("Hanger", (x, 1.34, 0.17), (x, 1.4, 0.0), 0.006, "steel", 6)
            continue
        x, c, L, tw = -0.72 + 0.09 * k, g.choice(cols), g.uniform(0.6, 0.85), g.uniform(-5, 5)
        dx = math.tan(math.radians(tw))
        _hull("Garment", [(x + e + dx * z, y, z) for e in (-0.022, 0.022) for (y, z) in ((1.37, -0.05), (1.37, 0.05), (1.3, -0.21), (1.3, 0.21), (1.36 - L, -0.19), (1.36 - L, 0.19))], c, False)
        for s in (-1, 1):
            _hull("Sleeve", [(x + e + dx * z * s, y, s * z) for e in (-0.018, 0.018) for (y, z) in ((1.31, 0.17), (1.2, 0.19), (0.98, 0.27), (1.0, 0.2))], c, False)
        tube("Hook", (x, 1.365, 0), (x, 1.437, 0), 0.005, "steel", 6)
    ob("SaleCard", (0.0, 1.61, 0), (0.24, 0.12, 0.008), "red")
    ob("CardStem", (0.0, 1.46, 0), (0.008, 0.04, 0.006), "chrome")
    for s in (-1, 1):
        block_text(lambda a0, a1, y0, y1: ob("Letter", ((a0 + a1) / 2, (y0 + y1) / 2, s * 0.011), ((a1 - a0) / 2, (y1 - y0) / 2, 0.004), "cream"), "SALE", 0.0, 1.61, 0.026, s)
    for (k, (x, z)) in enumerate(((-0.35, -0.12), (-0.1, 0.05), (-0.48, 0.1))):
        blob("Heap", (x, 0.0, z), 0.17, ("denim", "yellow", "pink")[k], 750 + k, squash=0.5)
    ob("Shelf", (0, 0.245, 0), (0.79, 0.012, 0.14), "city_plywood")
    colhull(0, [(x, y, z) for x in (-0.82, 0.82) for (y, z) in ((0.0, -0.25), (0.0, 0.25), (1.0, -0.25), (1.0, 0.25), (1.45, 0.0))])


def _move_z(dz):
    """Slides everything built so far along Z: pieces stand centered on their origin."""
    for o in S["coll"].objects:
        if o.type == "MESH":
            o.data.transform(Matrix.Translation((0.0, -dz, 0.0)))


def _disc_f(base, x, y, r, z0, z1, mk, n=16, r1=None):
    """A round plate on a front (facing -Z): radius r at depth z0, r1 at z1."""
    r1 = r if r1 is None else r1
    _hull(base, [(x + q * math.cos(t), y + q * math.sin(t), z) for (q, z) in ((r, z0), (r1, z1)) for t in [2 * math.pi * i / n for i in range(n)]], mk, False)


def _glass(x, y, z, drink, fallen=False):
    if fallen:
        tube("Tumbler", (x - 0.05, y + 0.032, z), (x + 0.05, y + 0.032, z + 0.02), 0.03, "city_glass", 10)
        return
    _ring_hull("Tumbler", x, z, [(y, 0.026), (y + 0.11, 0.036)], "city_glass", 10)
    _ring_hull("Drink", x, z, [(y + 0.026, 0.016), (y + 0.075, 0.021)], drink, 10)


def _bottle(x, y, z, c, h=0.3):
    _ring_hull("Bottle", x, z, [(y, 0.038), (y + h * 0.62, 0.038), (y + h * 0.74, 0.016)], c, 10)
    _ring_hull("BottleNeck", x, z, [(y + h * 0.7, 0.015), (y + h, 0.015)], c, 8)
    _ring_hull("BottleCap", x, z, [(y + h, 0.018), (y + h + 0.02, 0.018)], "brass", 8)
    ob("BottleLabel", (x, y + h * 0.34, z - 0.0385), (0.022, 0.04, 0.003), "cream")


def club_bar():
    """Two meters of nightclub bar: a leaning quilted front between two light lines, a black top with a
    chrome rail, taps, bottles and abandoned drinks, two stools. Front towards -Z."""
    ob("Kick", (0, 0.06, 0.05), (0.98, 0.06, 0.22), "black")
    _hull("Body", [(x, y, z) for x in (-1.0, 1.0) for (y, z) in ((0.12, -0.16), (0.12, 0.3), (1.02, -0.26), (1.02, 0.3))], "city_panel_dark", False)
    lean = lambda y: -0.16 - 0.1 * (y - 0.12) / 0.9
    for i in range(6):  # tufted velvet
        for j in range(3):
            x, y = -0.82 + 0.328 * i, 0.31 + 0.25 * j
            _hull("Tuft", [(x + a, y + b, lean(y + b) - d) for (a, b, d) in ((-0.155, 0, 0), (0.155, 0, 0), (0, -0.115, 0), (0, 0.115, 0), (-0.06, -0.04, 0.035), (0.06, -0.04, 0.035), (-0.06, 0.04, 0.035), (0.06, 0.04, 0.035))], "city_velvet", False)
    ob("GlowLow", (0, 0.145, -0.178), (0.96, 0.014, 0.012), "neon_cyan")
    ob("GlowHigh", (0, 0.985, -0.272), (0.96, 0.016, 0.014), "neon_pink")
    ob("Top", (0, 1.05, -0.02), (1.0, 0.03, 0.36), "black")
    tube("Rail", (-0.99, 1.05, -0.41), (0.99, 1.05, -0.41), 0.022, "chrome", 10)
    for x in (-0.8, 0.0, 0.8):
        ob("RailArm", (x, 1.05, -0.39), (0.012, 0.012, 0.02), "chrome")
    tube("FootRail", (-0.99, 0.26, -0.34), (0.99, 0.26, -0.34), 0.02, "brass", 10)
    for x in (-0.85, 0.85):
        ob("FootArm", (x, 0.26, -0.255), (0.012, 0.012, 0.09), "brass")
    ob("TapPost", (-0.1, 1.2, 0.08), (0.03, 0.12, 0.03), "chrome")
    ob("TapBar", (-0.1, 1.34, 0.08), (0.24, 0.035, 0.035), "chrome")
    for (x, c) in ((-0.27, "red"), (-0.1, "yellow"), (0.07, "green")):
        ob("TapSpout", (x, 1.31, 0.02), (0.01, 0.03, 0.03), "chrome")
        _hull("TapHandle", [(x + a, y, 0.08 + b) for (y, q) in ((1.375, 0.012), (1.53, 0.024)) for a in (-q, q) for b in (-q, q)], c, False)
    ob("DripTray", (-0.1, 1.086, -0.05), (0.24, 0.006, 0.07), "steel")
    for (x, z, c, h) in ((0.5, 0.16, "green", 0.3), (0.62, 0.2, "book_br", 0.27), (0.74, 0.14, "blue", 0.32)):
        _bottle(x, 1.08, z, c, h)
    for (x, z, c) in ((-0.72, -0.14, "orange"), (0.34, -0.2, "pink")):
        _glass(x, 1.08, z, c)
    _glass(-0.52, 1.08, -0.02, "orange", True)
    ob("Napkin", (0.6, 1.084, -0.16), (0.06, 0.004, 0.06), "paper", yaw=20)
    for x in (-0.5, 0.5):
        _ring_hull("StoolBase", x, -0.82, [(0.0, 0.2), (0.025, 0.2), (0.05, 0.05)], "chrome", 14)
        _ring_hull("StoolPost", x, -0.82, [(0.04, 0.028), (0.66, 0.028)], "chrome", 10)
        _ring_hull("StoolSeat", x, -0.82, [(0.65, 0.17), (0.69, 0.2), (0.75, 0.19), (0.77, 0.14)], "city_velvet", 14)
        _ring_hull("StoolBand", x, -0.82, [(0.675, 0.205), (0.695, 0.207)], "chrome", 14)
        tube("StoolRing", (x - 0.15, 0.27, -0.82), (x + 0.15, 0.27, -0.82), 0.012, "chrome", 8)
    colbox(0, -1.0, 1.0, 0.0, 1.08, -0.42, 0.34)
    for (k, x) in enumerate((-0.5, 0.5)):
        colbox(k + 1, x - 0.19, x + 0.19, 0.0, 0.77, -1.01, -0.63)
    _move_z(0.341)


def dj_booth():
    """A DJ booth: a faceted dark front with a lit equalizer, two decks and a mixer on top, a laptop,
    headphones, a crate of records behind. Front towards -Z."""
    _hull("Body", [(x * s, y, z) for s in (-1, 1) for (x, y, z) in ((0.95, 0.0, -0.22), (1.2, 1.0, -0.42), (1.05, 0.0, 0.36), (1.2, 1.0, 0.36))], "city_panel_dark", False)
    F = lambda x, y, d: (x, y, -0.22 - 0.2 * y - d)
    g = rng(801)
    for i in range(15):  # the equalizer
        x = -0.84 + 0.12 * i
        n = 2 + int(5.4 * abs(math.sin(i * 0.9 + 0.6)) + g.random())
        for j in range(8):
            y = 0.14 + 0.1 * j
            on = j < n
            mk = ("register" if j < 4 else ("marquee" if j < 6 else "coin")) if on else "black"
            if abs(x) + 0.05 < 0.95 + 0.25 * y:
                _hull("Led", [F(x + a, y + b, d) for a in (-0.047, 0.047) for b in (-0.036, 0.036) for d in (0.0, 0.012)], mk, False)
    ob("Desk", (0, 1.025, -0.03), (1.24, 0.025, 0.42), "city_panel_purple")
    ob("EdgeGlow", (0, 1.025, -0.458), (1.2, 0.012, 0.009), "neon_pink")
    for s in (-1, 1):  # the decks
        x = s * 0.66
        ob("Deck", (x, 1.085, -0.06), (0.27, 0.035, 0.24), "black")
        _ring_hull("Platter", x - 0.04, -0.06, [(1.12, 0.185), (1.14, 0.18)], "chrome", 20)
        _ring_hull("Record", x - 0.04, -0.06, [(1.14, 0.165), (1.146, 0.165)], "rubber", 20)
        _ring_hull("RecordLabel", x - 0.04, -0.06, [(1.146, 0.055), (1.152, 0.055)], "pink" if s > 0 else "yellow", 14)
        _ring_hull("ArmPivot", x + 0.2, 0.1, [(1.12, 0.03), (1.17, 0.03)], "chrome", 10)
        tube("ToneArm", (x + 0.2, 1.165, 0.1), (x + 0.06, 1.158, -0.1), 0.007, "chrome", 6)
        ob("PitchFader", (x + 0.22, 1.125, -0.15), (0.012, 0.007, 0.07), "steel")
    ob("Mixer", (0, 1.085, -0.08), (0.22, 0.035, 0.2), "steel_dk")
    for i in range(4):
        for j in range(3):
            _ring_hull("Knob", -0.15 + 0.1 * i, 0.06 - 0.07 * j, [(1.12, 0.016), (1.145, 0.013)], ("chrome", "red", "cream")[j], 8)
        ob("FaderSlot", (-0.15 + 0.1 * i, 1.122, -0.19), (0.006, 0.003, 0.05), "black")
        ob("Fader", (-0.15 + 0.1 * i, 1.132, -0.17 - 0.015 * i), (0.018, 0.012, 0.01), "cream")
    ob("LaptopBase", (0.0, 1.06, 0.25), (0.17, 0.01, 0.11), "steel")
    ob("LaptopLid", (0.0, 1.17, 0.145), (0.17, 0.11, 0.008), "steel", pitch=10)
    for k in range(2):
        ob("HeadphoneCup", (0.36 + 0.14 * k, 1.09, 0.24), (0.03, 0.04, 0.045), "red")
    tube("HeadphoneBand", (0.36, 1.12, 0.24), (0.5, 1.12, 0.24), 0.012, "black", 8)
    ob("RecordCrate", (-0.6, 0.2, 0.52), (0.2, 0.17, 0.15), "city_plywood")
    for k in range(8):
        ob("Sleeve", (-0.6, 0.33, 0.4 + 0.033 * k), (0.16, 0.15, 0.005), g.choice(("pink", "yellow", "blue", "orange", "cream", "purple")), pitch=g.uniform(-3, 3))
    colhull(0, [(x * s, y, z) for s in (-1, 1) for (x, y, z) in ((0.95, 0.0, -0.22), (1.24, 1.05, -0.46), (1.05, 0.0, 0.36), (1.24, 1.05, 0.39))])
    colbox(1, -0.8, -0.4, 0.0, 0.45, 0.37, 0.67)
    colbox(2, -0.95, 0.95, 1.05, 1.15, -0.3, 0.3)
    _move_z(-0.102)


def club_speaker():
    """A speaker stack: two bass bins and a horn top, steel corners, one cone kicked in. The top is a
    ridge, so nobody stands on it. Front towards -Z."""
    for (k, (y0, y1)) in enumerate(((0.06, 0.84), (0.86, 1.64))):
        yc = (y0 + y1) / 2
        ob("Bin", (0, yc, 0.02), (0.5, (y1 - y0) / 2, 0.38), "city_panel_dark")
        _disc_f("ConeRing", 0, yc, 0.34, -0.36, -0.395, "chrome", 24)
        _disc_f("ConeEdge", 0, yc, 0.31, -0.395, -0.403, "rubber", 24)
        _disc_f("Cone", 0, yc, 0.26, -0.403, -0.409, "purple" if k else "steel_dk", 24)
        _disc_f("ConeCap", 0, yc, 0.1, -0.409, -0.437, "black", 16, 0.05)
        for i in range(8):
            t = 2 * math.pi * i / 8 + 0.2
            _disc_f("ConeBolt", 0.325 * math.cos(t), yc + 0.325 * math.sin(t), 0.012, -0.395, -0.404, "steel_dk", 6)
        for sx in (-1, 1):
            for yy in (y0 + 0.045, y1 - 0.045):
                ob("Corner", (sx * 0.47, yy, -0.365), (0.036, 0.048, 0.012), "steel")
            ob("Handle", (sx * 0.507, yc, 0.05), (0.01, 0.025, 0.1), "steel")
    for i in range(3):  # the kicked-in cone's tears
        ob("Tear", (-0.18 + 0.18 * i, (0.5, 0.62, 0.5)[i], -0.413), (0.007, 0.05, 0.004), "cream", roll=(-35, 0, 35)[i])
    for x in (-0.4, 0.4):
        for z in (-0.28, 0.32):
            ob("Foot", (x, 0.03, z), (0.05, 0.03, 0.05), "rubber")
    _hull("Top", [(x, y, z) for x in (-0.46, 0.46) for (y, z) in ((1.66, -0.3), (1.66, 0.34), (2.02, -0.34), (2.02, 0.2))], "city_panel_dark", False)
    _hull("Ridge", [(x, y, z) for x in (-0.46, 0.46) for (y, z) in ((2.02, -0.34), (2.02, 0.2), (2.36, -0.07))], "city_panel_purple", False)
    _hull("Horn", [(x, y, z) for (hx, hy, z) in ((0.36, 0.12, -0.365), (0.3, 0.09, -0.3)) for x in (-hx, hx) for y in (1.84 - hy, 1.84 + hy)], "steel_dk", False)
    ob("HornMouth", (0, 1.84, -0.369), (0.31, 0.085, 0.006), "black")
    for x in (-0.2, -0.07, 0.07, 0.2):
        ob("HornVane", (x, 1.84, -0.378), (0.006, 0.085, 0.006), "steel")
    ob("PowerLed", (0.4, 0.91, -0.364), (0.012, 0.012, 0.006), "coin")
    colbox(0, -0.51, 0.51, 0.0, 1.65, -0.42, 0.4)
    colhull(1, [(x, y, z) for x in (-0.46, 0.46) for (y, z) in ((1.65, -0.37), (1.65, 0.34), (2.02, -0.37), (2.02, 0.2), (2.37, -0.07))])


def club_booth():
    """A velvet club sofa: channel-tufted back, deep seat, a light line round its plinth, one cushion
    slashed. Front towards -Z."""
    ob("Plinth", (0, 0.07, 0.02), (0.97, 0.07, 0.33), "black")
    ob("PlinthGlow", (0, 0.1, -0.316), (0.94, 0.013, 0.008), "neon_pink")
    ob("Base", (0, 0.22, 0.0), (1.0, 0.08, 0.38), "city_panel_dark")
    for x in (-0.505, 0.505):
        _cushion("Seat", (x, 0.38, -0.07), (0.48, 0.08, 0.32), "city_velvet")
    _hull("BackShell", [(x, y, z) for x in (-1.0, 1.0) for (y, z) in ((0.3, 0.27), (0.3, 0.38), (1.1, 0.35), (1.1, 0.42))], "city_panel_dark", False)
    for i in range(10):
        x = -0.9 + 0.2 * i
        tube("Channel", (x, 0.42, 0.235), (x, 1.06, 0.325), 0.098, "city_velvet", 12)
    tube("BackTrim", (-1.0, 1.125, 0.38), (1.0, 1.125, 0.38), 0.026, "brass", 10)
    for s in (-1, 1):
        ob("Slash", (0.45 + 0.03 * s, 0.467, -0.12), (0.006, 0.006, 0.12), "cream", yaw=24 * s)
    colhull(0, [(x, y, z) for x in (-1.0, 1.0) for (y, z) in ((0.0, -0.39), (0.0, 0.42), (0.46, -0.39), (0.46, 0.15), (1.15, 0.4))])


def club_table():
    """A tall bar table: chrome post, black top with a lit rim, a lamp, two drinks nobody finished."""
    _ring_hull("Base", 0, 0, [(0.0, 0.28), (0.02, 0.28), (0.06, 0.05)], "chrome", 18)
    _ring_hull("Post", 0, 0, [(0.05, 0.035), (1.0, 0.035)], "chrome", 12)
    _ring_hull("Top", 0, 0, [(1.0, 0.36), (1.02, 0.4), (1.05, 0.4)], "black", 22)
    _ring_hull("TopRim", 0, 0, [(1.022, 0.408), (1.04, 0.408)], "neon_cyan", 22)
    _ring_hull("LampFoot", 0.05, 0.08, [(1.05, 0.05), (1.07, 0.05)], "brass", 12)
    _ring_hull("LampGlow", 0.05, 0.08, [(1.07, 0.035), (1.13, 0.045), (1.19, 0.02)], "marquee", 12)
    _glass(-0.17, 1.05, -0.12, "pink")
    _glass(0.2, 1.05, -0.17, "orange")
    _bottle(-0.14, 1.05, 0.17, "green", 0.26)
    ob("Coaster", (-0.05, 1.053, -0.24), (0.045, 0.003, 0.045), "cardboard", yaw=15)
    colbox(0, -0.36, 0.36, 0.94, 1.05, -0.36, 0.36)
    colbox(1, -0.2, 0.2, 0.0, 0.94, -0.2, 0.2)


def _pixels(base, put, rows, u, colors):
    """Pixel art: rows of characters, top first, centered; put(a0, a1, y0, y1, material) per run."""
    n, m = len(rows[0]), len(rows)
    for (j, row) in enumerate(rows):
        i = 0
        while i < n:
            k = i
            while k < n and row[k] == row[i]:
                k += 1
            if row[i] in colors:
                put(base, (i - n / 2) * u, (k - n / 2) * u, (m / 2 - j - 1) * u, (m / 2 - j) * u, colors[row[i]])
            i = k


CANDY_ART = (
    ("R.........R", ".R..RRR..R.", "..RRRRRRR..", ".RYYRRRYYR.", "R.RRRRRRR.R", ".RRRR.RRRR.", "R.RRR.RRR.R", "..RRRRRRR..", ".R..RRR..R.", "R.........R", "..........."),
    ("BBBB...BBBB", "...........", "..Y.....G..", "...........", ".PP..PP..PP", ".PP..PP..PP", "...........", "....Y......", "...........", "GGGG.GGGGGG", "GGGG.GGGGGG"),
    ("...........", ".PP.....PP.", "PPPP...PPPP", "PPPPP.PPPPP", "PPPPPPPPPPP", ".PPPPPPPPP.", "..PPPPPPP..", "...PPPPP...", "....PPP....", ".....P.....", "..........."),
)
CANDY_INK = {"R": "coin", "Y": "marquee", "G": "register", "B": "neon_cyan", "P": "neon_pink"}


def _candy(k, title, side, stripe, seat):
    """A sit-down candy cab: a smooth shell leaning back round a big tilted screen, a wide deck with
    two sticks, a lit title over it and a round stool. Front towards -Z."""
    w = 0.37
    P = lambda base, prof, mk, x0=-w, x1=w: _hull(base, [(x, y, z) for x in (x0, x1) for (y, z) in prof], mk, False)
    P("Foot", ((0.0, -0.02), (0.0, 0.58), (0.1, -0.06), (0.1, 0.6)), "black")
    P("Pedestal", ((0.1, -0.06), (0.1, 0.6), (0.68, -0.12), (0.68, 0.6)), side)
    P("Deck", ((0.68, -0.2), (0.68, 0.6), (0.74, -0.34), (0.8, -0.34), (0.88, 0.02), (0.88, 0.6)), "city_panel_white", -w - 0.03, w + 0.03)
    P("Head", ((0.88, 0.02), (0.88, 0.6), (1.42, 0.22), (1.42, 0.56)), side)
    P("TitleBox", ((1.42, 0.12), (1.42, 0.58), (1.6, 0.1), (1.6, 0.5), (1.66, 0.2)), "city_panel_white")
    ob("TitleLit", (0, 1.51, 0.1), (w - 0.05, 0.066, 0.012), "marquee")
    block_text(lambda a0, a1, y0, y1: _hull("TitleInk", [(a, y, z) for a in (a0, a1) for y in (y0, y1) for z in (0.078, 0.09)], "black", False), title, 0.0, 1.51, 0.019, -1)
    # the screen: a black bezel up the leaning face, the glass, the game's pixels on it
    o, v = Vector((0.0, 1.15, 0.12)), Vector((0.0, 0.54, 0.2)).normalized()
    nrm = Vector((0.0, v.z, -v.y))
    F = lambda a, y, d: tuple(o + v * y + nrm * d + Vector((a, 0.0, 0.0)))
    B = lambda base, a0, a1, y0, y1, d0, d1, mk: _hull(base, [F(a, y, d) for a in (a0, a1) for y in (y0, y1) for d in (d0, d1)], mk, False)
    B("Bezel", -w + 0.02, w - 0.02, -0.27, 0.27, -0.02, 0.014, "black")
    B("ScreenGlass", -0.3, 0.3, -0.24, 0.24, 0.014, 0.022, "screen_dark")
    _pixels("ScreenPixel", lambda b, a0, a1, y0, y1, mk: B(b, a0, a1, y0, y1, 0.022, 0.029, mk), CANDY_ART[k], 0.04, CANDY_INK)
    # the deck: two sticks, two sets of buttons, start lamps
    D = lambda x, t, h: (x, 0.8 + 0.08 * t + h, -0.34 + 0.36 * t)
    for (s, c) in ((-1, stripe), (1, "yellow")):
        tube("Stick", D(s * 0.2 - 0.06, 0.45, -0.01), D(s * 0.2 - 0.06, 0.45, 0.1), 0.008, "chrome", 8)
        ball("StickKnob", D(s * 0.2 - 0.06, 0.45, 0.115), 0.026, "red" if s < 0 else "blue", 5, 10)
        for i in range(4):
            tube("Button", D(s * 0.2 + 0.04 + 0.055 * (i % 2), 0.38 + 0.18 * (i // 2), -0.01), D(s * 0.2 + 0.04 + 0.055 * (i % 2), 0.38 + 0.18 * (i // 2), 0.02), 0.019, c, 10)
        ob("StartLamp", D(s * 0.05, 0.8, 0.006), (0.018, 0.008, 0.014), "coin")
    ob("CoinDoor", (0, 0.4, -0.1), (0.13, 0.18, 0.02), "steel_dk")
    for s in (-1, 1):
        ob("CoinSlot", (s * 0.055, 0.49, -0.123), (0.022, 0.03, 0.006), "coin")
        x = s * w
        for (i, z) in enumerate((0.16, 0.3)):  # stripes round the pedestal's flanks
            _hull("SideStripe", [(x + s * d, y, z + zz) for d in (0.0, 0.008) for (y, zz) in ((0.16, 0.0), (0.16, 0.08), (0.64, 0.1), (0.64, 0.18))], stripe if i else "yellow", False)
        _hull("HeadStripe", [(x + s * d, y, z) for d in (0.0, 0.008) for (y, z) in ((0.94, 0.3), (0.94, 0.42), (1.36, 0.38), (1.36, 0.5))], stripe, False)
    _ring_hull("StoolBase", 0, -0.62, [(0.0, 0.17), (0.03, 0.17), (0.05, 0.05)], "steel_dk", 14)
    _ring_hull("StoolPost", 0, -0.62, [(0.04, 0.03), (0.4, 0.03)], "chrome", 10)
    _ring_hull("StoolSeat", 0, -0.62, [(0.4, 0.17), (0.43, 0.19), (0.48, 0.18), (0.5, 0.14)], seat, 14)
    colhull(0, [(x, y, z) for x in (-w - 0.03, w + 0.03) for (y, z) in ((0.0, -0.06), (0.0, 0.6), (0.74, -0.34), (0.82, -0.34), (0.88, 0.6))])
    colhull(1, [(x, y, z) for x in (-w, w) for (y, z) in ((0.82, 0.0), (0.82, 0.6), (1.6, 0.1), (1.6, 0.5), (1.67, 0.2))])
    colbox(2, -0.17, 0.17, 0.0, 0.5, -0.79, -0.45)
    _move_z(0.105)


def candy_cab():
    _candy(0, "BUG OFF", "city_panel_blue", "pink", "red")


def candy_cab_pink():
    _candy(1, "CLOG IT", "city_panel_pink", "blue", "blue")


def candy_cab_yellow():
    _candy(2, "HEARTS", "city_panel_yellow", "purple", "purple")


def racer_cab():
    """A sit-down racing game: a bucket seat on a sled, wheel and pedals, a wide screen with a road
    on it, a winged roof. Front (the seat's back) towards -Z."""
    P = lambda base, prof, mk, x0, x1: _hull(base, [(x, y, z) for x in (x0, x1) for (y, z) in prof], mk, False)
    P("Sled", ((0.0, -0.86), (0.0, 0.86), (0.14, -0.8), (0.14, 0.86)), "city_panel_dark", -0.46, 0.46)
    for s in (-1, 1):
        P("SledFlank", ((0.04, -0.82), (0.04, 0.1), (0.2, -0.78), (0.34, 0.1)), "city_panel_yellow", *sorted((s * 0.46, s * 0.5)))
        P("SledGlow", ((0.1, -0.7), (0.1, 0.06), (0.13, -0.7), (0.13, 0.06)), "neon_cyan", *sorted((s * 0.5, s * 0.512)))
    P("SeatBase", ((0.14, -0.62), (0.14, -0.14), (0.36, -0.66), (0.42, -0.12)), "black", -0.24, 0.24)
    P("SeatPad", ((0.36, -0.6), (0.42, -0.12), (0.46, -0.58), (0.5, -0.14)), "red", -0.22, 0.22)
    P("SeatBack", ((0.36, -0.76), (0.4, -0.6), (1.12, -0.84), (1.12, -0.74)), "black", -0.24, 0.24)
    P("SeatBackPad", ((0.48, -0.605), (0.5, -0.56), (1.08, -0.742), (1.06, -0.69)), "red", -0.17, 0.17)
    for s in (-1, 1):
        P("SeatWing", ((0.5, -0.7), (0.5, -0.5), (0.96, -0.79), (0.96, -0.64)), "red", *sorted((s * 0.18, s * 0.25)))
    ob("SeatNumber", (0, 0.86, -0.805), (0.13, 0.13, 0.012), "paper", pitch=8.0)
    P("Tower", ((0.14, 0.34), (0.14, 0.86), (0.86, 0.26), (0.86, 0.86)), "city_panel_yellow", -0.5, 0.5)
    P("Dash", ((0.72, 0.06), (0.6, 0.32), (0.86, 0.12), (0.92, 0.42), (0.6, 0.42)), "black", -0.48, 0.48)
    P("ScreenHead", ((0.86, 0.46), (0.86, 0.86), (1.56, 0.52), (1.56, 0.84)), "city_panel_dark", -0.56, 0.56)
    P("Roof", ((1.56, 0.1), (1.6, 0.06), (1.56, 0.84), (1.78, 0.12), (1.92, 0.6), (1.72, 0.84)), "city_panel_yellow", -0.56, 0.56)
    ob("RoofLit", (0, 1.69, 0.066), (0.46, 0.06, 0.016), "marquee", pitch=-17.0)
    F = lambda a, y, d: (a, 1.21 + y, 0.49 + 0.0857 * y - d)
    B = lambda base, pts, d0, d1, mk: _hull(base, [F(a, y, d) for (a, y) in pts for d in (d0, d1)], mk, False)
    R = lambda a0, a1, y0, y1: ((a0, y0), (a1, y0), (a0, y1), (a1, y1))
    B("Bezel", R(-0.52, 0.52, -0.31, 0.31), -0.02, 0.012, "black")
    B("ScreenSky", R(-0.48, 0.48, 0.03, 0.27), 0.012, 0.02, "neon_cyan")
    B("ScreenGrass", R(-0.48, 0.48, -0.27, 0.025), 0.012, 0.02, "register")
    B("ScreenRoad", ((-0.4, -0.265), (0.4, -0.265), (-0.04, 0.02), (0.04, 0.02)), 0.02, 0.027, "steel_dk")
    for (y0, y1) in ((-0.25, -0.16), (-0.12, -0.07), (-0.04, -0.015)):
        B("ScreenDash", R(-0.014, 0.014, y0, y1), 0.027, 0.033, "marquee")
    B("ScreenSun", [(0.26 + 0.07 * math.cos(math.pi * i / 6), 0.05 + 0.12 * math.sin(math.pi * i / 6)) for i in range(7)], 0.02, 0.027, "marquee")
    B("ScreenCar", R(-0.2, -0.06, -0.21, -0.13), 0.027, 0.034, "coin")
    n = 14
    ring = [(0.16 * math.cos(2 * math.pi * i / n), 0.96 + 0.15 * math.sin(2 * math.pi * i / n), 0.06 + 0.05 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for (a, b) in zip(ring, ring[1:] + ring[:1]):
        tube("Wheel", a, b, 0.018, "rubber", 8)
    tube("WheelColumn", (0, 0.96, 0.06), (0, 0.84, 0.24), 0.03, "steel_dk", 8)
    ob("WheelSpoke", (0, 0.96, 0.06), (0.15, 0.018, 0.01), "chrome")
    ball("WheelHub", (0, 0.965, 0.05), 0.035, "yellow", 5, 10)
    for (x, mk) in ((-0.1, "steel"), (0.1, "chrome")):
        ob("Pedal", (x, 0.27, 0.3), (0.045, 0.08, 0.012), mk, pitch=-20.0)
    for s in (-1, 1):
        ob("Speaker", (s * 0.36, 0.5, 0.31), (0.08, 0.1, 0.02), "steel_dk")
    colbox(0, -0.5, 0.5, 0.0, 0.34, -0.86, 0.86)
    colhull(1, [(x, y, z) for x in (-0.25, 0.25) for (y, z) in ((0.34, -0.76), (0.34, -0.14), (0.5, -0.14), (1.12, -0.86), (1.12, -0.74))])
    colbox(2, -0.5, 0.5, 0.34, 1.0, 0.06, 0.86)
    colhull(3, [(x, y, z) for x in (-0.56, 0.56) for (y, z) in ((1.0, 0.44), (1.0, 0.86), (1.56, 0.06), (1.78, 0.1), (1.94, 0.6), (1.72, 0.86))])


def claw_machine():
    """A claw machine: a striped base with a prize chute, a lit glass box heaped with plush, a chrome
    claw on its rail, a lit header under a ridge. Front towards -Z."""
    g = rng(811)
    ob("Base", (0, 0.43, 0), (0.5, 0.37, 0.48), "city_panel_pink")
    ob("Kick", (0, 0.03, 0), (0.46, 0.03, 0.44), "black")
    for i in range(5):
        ob("BaseStripe", (-0.4 + 0.2 * i, 0.22, -0.484), (0.05, 0.12, 0.006), "cream" if i % 2 else "yellow")
    ob("ChuteFrame", (-0.24, 0.54, -0.487), (0.17, 0.15, 0.012), "chrome")
    ob("ChuteFlap", (-0.24, 0.54, -0.503), (0.14, 0.12, 0.006), "city_panel_dark")
    _hull("Deck", [(x, y, z) for x in (-0.5, 0.5) for (y, z) in ((0.72, -0.48), (0.8, -0.48), (0.76, -0.64), (0.7, -0.62))], "city_panel_dark", False)
    tube("Stick", (0.16, 0.77, -0.57), (0.16, 0.88, -0.58), 0.009, "chrome", 8)
    ball("StickKnob", (0.16, 0.9, -0.58), 0.032, "red", 5, 10)
    tube("GrabButton", (0.33, 0.765, -0.57), (0.33, 0.8, -0.572), 0.035, "coin", 12)
    ob("Floor", (0, 0.82, 0), (0.48, 0.02, 0.46), "city_panel_white")
    for sx in (-1, 1):
        for sz in (-1, 1):
            ob("Post", (sx * 0.475, 1.28, sz * 0.455), (0.025, 0.5, 0.025), "chrome")
        ob("GlassSide", (sx * 0.478, 1.32, 0), (0.006, 0.46, 0.43), "city_glass")
    ob("GlassFront", (0, 1.32, -0.458), (0.45, 0.46, 0.006), "city_glass")
    ob("Back", (0, 1.31, 0.45), (0.45, 0.47, 0.014), "city_panel_blue")
    for i in range(16):  # the plush: round bodies with ears and eyes
        x, z = -0.34 + 0.226 * (i % 4) + g.uniform(-0.02, 0.02), -0.32 + 0.21 * (i // 4) + g.uniform(-0.02, 0.02)
        r_, c = g.uniform(0.09, 0.115), g.choice(("yellow", "pink", "blue", "green", "orange", "book_br", "cream"))
        y = 0.83 + r_ + 0.05 * (i // 4)
        ball("Plush", (x, y, z), r_, c, 6, 10)
        for s in (-1, 1):
            ball("PlushEar", (x + s * r_ * 0.65, y + r_ * 0.8, z), r_ * 0.32, c, 4, 8)
            ball("PlushEye", (x + s * r_ * 0.36, y + r_ * 0.3, z - r_ * 0.84), 0.015, "black", 4, 6)
    for x in (-0.3, 0.3):
        tube("GantryRail", (x, 1.72, -0.43), (x, 1.72, 0.43), 0.014, "steel", 8)
    tube("GantryBar", (-0.3, 1.7, -0.06), (0.3, 1.7, -0.06), 0.016, "steel", 8)
    ob("Trolley", (0.08, 1.68, -0.06), (0.06, 0.035, 0.06), "steel_dk")
    tube("ClawCable", (0.08, 1.66, -0.06), (0.08, 1.44, -0.06), 0.008, "black", 6)
    _ring_hull("ClawHub", 0.08, -0.06, [(1.36, 0.03), (1.4, 0.05), (1.45, 0.03)], "chrome", 12)
    for k in range(3):
        t = 2 * math.pi * k / 3 + 0.5
        cx, cz = math.cos(t), math.sin(t)
        tube("ClawArm", (0.08 + 0.03 * cx, 1.38, -0.06 + 0.03 * cz), (0.08 + 0.13 * cx, 1.3, -0.06 + 0.13 * cz), 0.01, "chrome", 6)
        tube("ClawArm", (0.08 + 0.13 * cx, 1.3, -0.06 + 0.13 * cz), (0.08 + 0.07 * cx, 1.19, -0.06 + 0.07 * cz), 0.01, "chrome", 6)
    ob("Header", (0, 1.9, 0), (0.52, 0.12, 0.5), "city_panel_yellow")
    ob("HeaderLit", (0, 1.9, -0.505), (0.47, 0.09, 0.01), "marquee")
    block_text(lambda a0, a1, y0, y1: _hull("HeaderInk", [(a, y, z) for a in (a0, a1) for y in (y0, y1) for z in (-0.524, -0.514)], "red", False), "GRAB IT", 0.0, 1.9, 0.026, -1)
    _hull("Ridge", [(x, y, z) for x in (-0.52, 0.52) for (y, z) in ((2.02, -0.5), (2.02, 0.5), (2.6, 0.0))], "city_panel_pink", False)
    for s in (-1, 1):
        _hull("RidgeStar", [(s * (0.52 + d), 2.2 + 0.1 * math.sin(math.pi * i / 4), 0.1 * math.cos(math.pi * i / 4)) for i in range(8) for d in (0.0, 0.01)], "yellow", False)
    colbox(0, -0.5, 0.5, 0.0, 0.8, -0.64, 0.48)
    colbox(1, -0.5, 0.5, 0.8, 1.78, -0.48, 0.48)
    colhull(2, [(x, y, z) for x in (-0.52, 0.52) for (y, z) in ((1.78, -0.5), (1.78, 0.5), (2.02, -0.5), (2.02, 0.5), (2.6, 0.0))])
    _move_z(0.07)


def air_hockey():
    """An air hockey table, 2.4 x 1.3 m: a lit rim, rink markings, slotted goals, two mallets and the
    puck, a score box over the middle on chrome posts. Its long side faces -Z."""
    ob("Leg", (-0.8, 0.28, 0), (0.12, 0.28, 0.42), "city_panel_dark")
    ob("Leg", (0.8, 0.28, 0), (0.12, 0.28, 0.42), "city_panel_dark")
    _hull("Body", [(x, y, z) for (y, hx, hz) in ((0.5, 1.02, 0.5), (0.76, 1.2, 0.65)) for x in (-hx, hx) for z in (-hz, hz)], "city_panel_blue", False)
    ob("Rink", (0, 0.77, 0), (1.14, 0.012, 0.59), "paper")
    for s in (-1, 1):
        ob("RimLong", (0, 0.81, s * 0.62), (1.2, 0.05, 0.03), "city_panel_yellow")
        ob("RimGlow", (0, 0.865, s * 0.62), (1.16, 0.006, 0.012), "neon_pink")
        for t in (-1, 1):
            ob("RimEnd", (s * 1.17, 0.81, t * 0.385), (0.03, 0.05, 0.205), "city_panel_yellow")
        ob("Goal", (s * 1.176, 0.79, 0), (0.02, 0.016, 0.18), "black")
        ob("GoalLip", (s * 1.175, 0.84, 0), (0.025, 0.02, 0.18), "red")
        ob("BlueLine", (s * 0.42, 0.785, 0), (0.015, 0.004, 0.57), "blue")
        _ring_hull("Mallet", s * 0.86, s * 0.12, [(0.785, 0.055), (0.81, 0.055), (0.82, 0.025), (0.86, 0.028)], "red" if s > 0 else "green", 14)
    ob("CenterLine", (0, 0.785, 0), (0.012, 0.004, 0.57), "red")
    _ring_hull("Puck", 0.26, -0.2, [(0.785, 0.04), (0.797, 0.04)], "orange", 14)
    for s in (-1, 1):
        tube("ScorePost", (0, 0.72, s * 0.665), (0, 1.66, s * 0.665), 0.022, "chrome", 10)
    ob("ScoreBox", (0, 1.66, 0), (0.16, 0.12, 0.72), "city_panel_dark")
    _hull("ScoreRidge", [(x, y, z) for (x, y) in ((-0.16, 1.78), (0.16, 1.78), (0.0, 2.0)) for z in (-0.72, 0.72)], "city_panel_yellow", False)
    for s in (-1, 1):
        for (k, t) in enumerate((-1, 1)):
            block_text(lambda a0, a1, y0, y1: _hull("ScoreDigit", [(s * x, y, a) for a in (a0, a1) for y in (y0, y1) for x in (0.16, 0.17)], "coin" if k else "register", False), "I", t * 0.3, 1.66, 0.032, s)
        ob("ScoreBar", (s * 0.165, 1.66, 0), (0.006, 0.07, 0.01), "cream")
    colhull(0, [(x, y, z) for (y, hx, hz) in ((0.0, 0.95, 0.45), (0.5, 1.02, 0.5), (0.76, 1.2, 0.66), (0.87, 1.2, 0.66)) for x in (-hx, hx) for z in (-hz, hz)])
    colhull(1, [(x, y, z) for (x, y) in ((-0.16, 1.54), (0.16, 1.54), (-0.16, 1.78), (0.16, 1.78), (0.0, 2.0)) for z in (-0.72, 0.72)])
    colbox(2, -0.03, 0.03, 0.87, 1.54, -0.71, -0.65)
    colbox(3, -0.03, 0.03, 0.87, 1.54, 0.65, 0.71)


def prize_counter():
    """Two meters of prize counter: a glass case of trinkets lit from inside, a ticket eater, a jar of
    sweets, loose tickets. Front towards -Z."""
    g = rng(821)
    ob("Kick", (0, 0.05, 0.03), (0.97, 0.05, 0.29), "black")
    ob("Base", (0, 0.24, 0.0), (1.0, 0.14, 0.34), "city_panel_yellow")
    for i in range(10):
        ob("BaseCheck", (-0.9 + 0.2 * i, 0.31 if i % 2 else 0.19, -0.344), (0.09, 0.055, 0.006), "black")
    ob("CaseBack", (0, 0.7, 0.32), (0.97, 0.3, 0.015), "city_panel_blue")
    for x in (-0.98, 0.0, 0.98):
        ob("CasePost", (x, 0.69, -0.32), (0.018, 0.31, 0.018), "chrome")
    for s in (-1, 1):
        ob("CaseEnd", (s * 0.98, 0.69, 0.02), (0.015, 0.31, 0.3), "city_panel_yellow")
        ob("CaseGlass", (s * 0.49, 0.69, -0.325), (0.465, 0.3, 0.005), "city_glass")
    ob("CaseShelf", (0, 0.68, 0.04), (0.955, 0.008, 0.25), "city_glass")
    ob("CaseLamp", (0, 0.975, -0.27), (0.94, 0.012, 0.02), "marquee")
    for (y, n) in ((0.385, 9), (0.69, 8)):
        for i in range(n):
            x, z = -0.86 + 1.72 * i / (n - 1), g.uniform(-0.08, 0.1)
            c = g.choice(("red", "blue", "green", "pink", "orange", "purple", "yellow"))
            k = (i + n) % 4
            if k == 0:
                ball("Toy", (x, y + 0.062, z), 0.06, c, 6, 10)
            elif k == 1:
                ob("Toy", (x, y + 0.072, z), (0.055, 0.07, 0.04), c, yaw=g.uniform(-30, 30))
            elif k == 2:
                _ring_hull("Toy", x, z, [(y + 0.002, 0.055), (y + 0.05, 0.06), (y + 0.1, 0.012)], c, 12)
            else:
                tube("Toy", (x - 0.05, y + 0.037, z), (x + 0.05, y + 0.037, z), 0.034, c, 10)
    ob("Top", (0, 1.02, 0.0), (1.02, 0.025, 0.37), "city_panel_white")
    ob("TicketEater", (0.62, 1.2, 0.08), (0.16, 0.155, 0.14), "city_panel_pink")
    ob("EaterMouth", (0.62, 1.2, -0.064), (0.09, 0.02, 0.006), "black")
    ob("EaterLit", (0.62, 1.29, -0.064), (0.11, 0.03, 0.006), "register")
    for k in range(5):  # tickets spilling over
        ob("Ticket", (0.3 - 0.1 * k, 1.051, -0.12 + 0.04 * (k % 2)), (0.045, 0.003, 0.02), "orange", yaw=-12.0 + 24.0 * (k % 2))
    _ring_hull("Jar", -0.62, 0.02, [(1.045, 0.1), (1.24, 0.1), (1.27, 0.07)], "city_glass", 14)
    _ring_hull("JarLid", -0.62, 0.02, [(1.272, 0.078), (1.3, 0.078)], "red", 14)
    for k in range(9):
        t = 2.4 * k
        ball("Gum", (-0.62 + 0.05 * math.cos(t), 1.085 + 0.016 * k, 0.02 + 0.05 * math.sin(t)), 0.027, g.choice(("red", "blue", "yellow", "green", "pink")), 4, 8)
    colbox(0, -1.02, 1.02, 0.0, 1.045, -0.37, 0.37)


def pay_station():
    """A parking pay machine: a raked steel cabinet on a plinth, a lit PAY HERE head under a pent
    hood, screen, keypad, slots, a ticket sticking out, kicked-in foot. Front towards -Z."""
    P = lambda base, prof, mk, x0, x1: _hull(base, [(x, y, z) for x in (x0, x1) for (y, z) in prof], mk, False)
    P("Plinth", ((0.0, -0.3), (0.0, 0.3), (0.14, -0.28), (0.14, 0.3)), "concrete", -0.4, 0.4)
    P("Cabinet", ((0.14, -0.24), (0.14, 0.28), (1.0, -0.26), (1.46, -0.1), (1.46, 0.28)), "city_panel_blue", -0.36, 0.36)
    P("Head", ((1.46, -0.2), (1.46, 0.28), (1.78, -0.2), (1.78, 0.28)), "city_panel_dark", -0.38, 0.38)
    P("Hood", ((1.78, -0.3), (1.78, 0.3), (1.82, -0.3), (1.96, 0.3)), "city_panel_yellow", -0.42, 0.42)
    box("HeadLit", -0.34, 0.34, 1.51, 1.74, -0.215, -0.2, "marquee", collide=False)
    block_text(lambda a0, a1, y0, y1: box("HeadLetter", a0, a1, y0, y1, -0.223, -0.215, "black", collide=False), "PAY", 0.0, 1.625, 0.032, -1)
    # the raked face: a = across, t = up it, d = out
    (ya, za, yb, zb) = (1.0, -0.26, 1.46, -0.1)
    ln = math.hypot(yb - ya, zb - za)
    F = lambda a, t, d: (a, ya + (yb - ya) * t / ln - d * (za - zb) / ln, za + (zb - za) * t / ln - d * (yb - ya) / ln)
    B = lambda base, a0, a1, t0, t1, d0, d1, mk: _hull(base, [F(a, t, d) for a in (a0, a1) for t in (t0, t1) for d in (d0, d1)], mk, False)
    B("Bezel", -0.28, 0.1, 0.1, 0.4, -0.005, 0.014, "black")
    B("PayScreen", -0.25, 0.07, 0.13, 0.37, 0.014, 0.02, "screen")
    for (k, w) in enumerate((0.24, 0.16, 0.2)):
        B("ScreenRow", -0.22, -0.22 + w, 0.31 - 0.07 * k, 0.335 - 0.07 * k, 0.02, 0.026, "black")
    B("KeyPlate", 0.14, 0.31, 0.12, 0.38, -0.005, 0.01, "chrome")
    for i in range(3):
        for j in range(4):
            B("Key", 0.155 + 0.05 * i, 0.19 + 0.05 * i, 0.14 + 0.058 * j, 0.175 + 0.058 * j, 0.01, 0.022, "cream" if (i, j) != (2, 0) else "green")
    Z = lambda y: -0.24 - 0.02 * (y - 0.14) / 0.86
    for (x0, x1, y0, y1, mk) in ((-0.28, -0.08, 0.82, 0.92, "chrome"), (0.04, 0.28, 0.82, 0.92, "chrome"), (-0.2, 0.2, 0.46, 0.64, "steel_dk")):
        box("SlotPlate", x0, x1, y0, y1, Z(y1) - 0.012, Z(y0) + 0.01, mk, collide=False)
    box("CoinSlot", -0.19, -0.17, 0.835, 0.905, Z(0.9) - 0.018, Z(0.9), "black", collide=False)
    box("TicketSlot", 0.07, 0.25, 0.862, 0.878, Z(0.9) - 0.018, Z(0.9), "black", collide=False)
    ob("Ticket", (0.16, 0.85, -0.3), (0.05, 0.002, 0.05), "paper", pitch=-22.0)
    box("ChangeTray", -0.17, 0.17, 0.49, 0.6, Z(0.6) - 0.02, Z(0.6), "black", collide=False)
    for (x, y) in ((-0.3, 0.2), (0.3, 0.2), (-0.3, 0.74), (0.3, 0.74)):
        tube("Bolt", (x, y, Z(y) + 0.01), (x, y, Z(y) - 0.014), 0.016, "steel", 8)
    ob("Dent", (0.18, 0.3, -0.246), (0.1, 0.07, 0.006), "blue", roll=20.0)
    for s in (-1, 1):
        P("SideStripe", ((0.3, -0.2), (0.3, 0.24), (0.44, -0.2), (0.44, 0.24)), "city_panel_yellow", *sorted((s * 0.36, s * 0.372)))
    colbox(0, -0.38, 0.38, 0.0, 1.46, -0.28, 0.3)
    colhull(1, [(x, y, z) for x in (-0.42, 0.42) for (y, z) in ((1.46, -0.22), (1.46, 0.3), (1.82, -0.3), (1.96, 0.3))])


def barrier_gate():
    """A parking barrier stuck open: a striped drive box with a pent lid, its arm snapped short and
    pointing at the ceiling, a lit beacon. Front towards -Z."""
    P = lambda base, prof, mk, x0, x1: _hull(base, [(x, y, z) for x in (x0, x1) for (y, z) in prof], mk, False)
    box("Foot", -0.26, 0.26, 0.0, 0.08, -0.24, 0.24, "concrete", collide=False)
    box("DriveBox", -0.2, 0.2, 0.08, 1.0, -0.18, 0.18, "city_panel_yellow", collide=False)
    P("Lid", ((1.0, -0.22), (1.0, 0.22), (1.04, -0.22), (1.14, 0.22)), "city_panel_dark", -0.23, 0.23)
    for k in range(3):
        y = 0.2 + 0.26 * k
        for s in (-1, 1):
            _hull("Stripe", [(x, y + (0.1 if x > 0 else 0.0) + h, z) for x in (-0.19, 0.19) for h in (0.0, 0.11) for z in (s * 0.18, s * 0.19)], "black", False)
    tube("Axle", (0.0, 0.88, -0.19), (0.0, 0.88, -0.27), 0.07, "steel", 12)
    box("ArmClamp", -0.07, 0.07, 0.72, 1.12, -0.31, -0.25, "steel_dk", collide=False)
    for k in range(6):  # the arm, red and white, broken off ragged
        y = 0.8 + 0.34 * k
        if k < 5:
            box("Arm", -0.045, 0.045, y, y + 0.34, -0.295, -0.265, "red" if k % 2 == 0 else "paper", collide=False)
        else:
            _hull("Arm", [(x, yy, z) for z in (-0.295, -0.265) for (x, yy) in ((-0.045, y), (0.045, y), (-0.045, y + 0.22), (0.0, y + 0.06), (0.045, y + 0.12))], "paper", False)
    box("CounterArm", -0.05, 0.05, 0.5, 0.8, -0.295, -0.265, "steel_dk", collide=False)
    box("Counterweight", -0.1, 0.1, 0.34, 0.5, -0.31, -0.25, "black", collide=False)
    tube("BeaconBase", (0.0, 1.05, 0.06), (0.0, 1.14, 0.06), 0.06, "black", 10)
    tube("Beacon", (0.0, 1.14, 0.06), (0.0, 1.25, 0.06), 0.05, "marquee", 12)
    tube("BeaconCap", (0.0, 1.25, 0.06), (0.0, 1.27, 0.06), 0.04, "black", 10)
    box("Balance", -0.05, 0.05, 0.0, 0.06, 0.24, 0.31, "concrete", collide=False)
    colbox(0, -0.24, 0.24, 0.0, 1.12, -0.31, 0.24)
    colbox(1, -0.05, 0.05, 1.12, 2.6, -0.3, -0.26)


def door(w=1.0, h=2.2, damage=0, x0=0.0, paint="city_doorpaint", leaf="Leaf"):
    """A door leaf (2026-12-01 doors) built to its real size, w x h, 4.5 cm thick: hinge edge on
    x = x0, the leaf along +x, centred on z = 0. Four raised panels each face, a brass knob and rose
    both sides, three chrome hinges, a scuffed kick plate, chipped paint and grime round the knob.
    Stiles, rails, knob and hinges keep their real sizes on every leaf (door_set builds one per
    doorway size; nothing is scaled in Godot). No collision (Godot's Door builds the body).
    damage (a seed, dressing doors only): one or two panels kicked out with splinters round the
    hole, the knob torn off (rose left: odd seeds only), a hinge torn away, heavy chipping and a
    boot print."""
    T = DOOR_T
    X = lambda x: x + x0
    r = rng(1000 + damage) if damage else None
    panels = _door_panels(w, h)
    kicked, knob, hinges = [], True, [0.25, h * 0.5, h - 0.25]
    if damage:
        kicked = [r.choice((2, 3))]
        if r.random() < 0.35:
            kicked.append(r.choice((0, 1)))
        knob = damage % 2 == 0  # odd seeds lose the knob; a leaf lying flat rests on it (even)
        if r.random() < 0.6:
            torn = r.choice((0, 2))
            hinges = [y for k, y in enumerate(hinges) if k != torn]
    # The slab, with a hole where a panel was kicked out.
    for (a0, a1, b0, b1) in rect_minus(0.0, w, 0.0, h, [panels[k] for k in kicked]):
        ob(leaf, (X((a0 + a1) / 2), (b0 + b1) / 2, 0), ((a1 - a0) / 2, (b1 - b0) / 2, T), paint)
    for k in kicked:
        x0p, x1p, y0p, y1p = panels[k]
        # Splinters: slivers of bare wood standing into the hole from its edges.
        for (ex, ey, inx, iny) in ((x0p, None, 1, 0), (x1p, None, -1, 0), (None, y0p, 0, 1), (None, y1p, 0, -1)):
            for _s in range(r.randint(1, 3)):
                t = r.uniform(0.15, 0.85)
                px = ex if ex is not None else x0p + t * (x1p - x0p)
                py = ey if ey is not None else y0p + t * (y1p - y0p)
                ang = (0.0 if inx else 90.0) + r.uniform(-25, 25)
                ln_s = r.uniform(0.03, 0.07)
                ob("Splinter", (X(px + inx * ln_s * 0.5), py + iny * ln_s * 0.5, r.uniform(-T * 0.5, T * 0.5)),
                   (ln_s * 0.5 + 0.01, 0.007, 0.005), "city_oak", roll=ang)
    for s in (-1, 1):
        # Stiles and rails stand proud, panels sit back between them: four panels a face.
        for k, (x0p, x1p, y0p, y1p) in enumerate(panels):
            if k in kicked:
                continue
            ob("Panel", (X((x0p + x1p) / 2), (y0p + y1p) / 2, s * (T + 0.004)), ((x1p - x0p) / 2, (y1p - y0p) / 2, 0.004), paint)
            # Beads over and under each panel, 3 mm clear of it (no shared faces).
            ob("PanelBead", (X((x0p + x1p) / 2), y1p + 0.015, s * (T + 0.006)), ((x1p - x0p) / 2, 0.012, 0.006), paint)
            ob("PanelBead", (X((x0p + x1p) / 2), y0p - 0.015, s * (T + 0.006)), ((x1p - x0p) / 2, 0.012, 0.006), paint)
        ob("KickPlate", (X(w / 2), 0.11, s * (T + 0.003)), (w / 2 - 0.04, 0.09, 0.003), "chrome")
        ob("KickScuff", (X(w * 0.32), 0.12, s * (T + 0.0065)), (0.09, 0.03, 0.0005), "rubber", roll=8)
        ob("KickScuff", (X(w * 0.66), 0.07, s * (T + 0.0065)), (0.06, 0.02, 0.0005), "rubber", roll=-5)
        # Knob: a rose on the face, a neck, a fat round-ish knob (TF2 chunky), 10 cm from the edge.
        kx = w - 0.1
        tube("Rose", (X(kx), 1.0, s * (T - 0.003)), (X(kx), 1.0, s * (T + 0.01)), 0.035, "brass", 12)
        if knob:
            tube("KnobNeck", (X(kx), 1.0, s * (T + 0.006)), (X(kx), 1.0, s * (T + 0.05)), 0.012, "brass", 8)
            tube("Knob", (X(kx), 1.0, s * (T + 0.044)), (X(kx), 1.0, s * (T + 0.075)), 0.03, "brass", 12)
        ob("Keyhole", (X(kx), 0.9, s * (T + 0.0035)), (0.006, 0.012, 0.0035), "black")
        ob("Grime", (X(kx - 0.06), 1.16, s * (T + 0.0005)), (0.07, 0.07, 0.0005), "beige")
        # Chipped paint showing bare wood (a battered dressing door: many more, and bigger).
        rc = rng((77 if s > 0 else 78) + 31 * damage)
        for (cx, cy, hx, hy, rl) in _door_chips(w, h, rc, 14 if damage else 5, 2.0 if damage else 1.0):
            ob("Chip", (X(cx), cy, s * (T + 0.0005)), (hx, hy, 0.0005), "city_oak", roll=rl)
        if damage and s == 1:
            # A boot print on a panel that is still there.
            k = next((k for k in (3, 2, 1, 0) if k not in kicked), None)
            if k is not None:
                x0p, x1p, y0p, y1p = panels[k]
                ob("BootPrint", (X((x0p + x1p) / 2), (y0p + y1p) / 2, T + 0.0085), (0.05, 0.12, 0.0005), "rubber",
                   roll=r.uniform(-20, 20))
    for y in hinges:
        ob("Hinge", (X(0.0), y, 0.0), (0.012, 0.05, T + 0.004), "chrome")
        tube("HingePin", (X(0.0), y - 0.055, 0.0), (X(0.0), y + 0.055, 0.0), 0.008, "chrome", 8)


def reading_table():
    """A library reading table with a bench along each side: a walnut-edged oak top on turned legs,
    open books, a stack, loose notes, a tipped inkwell. The ends (x +-0.6) stay clear for the lamps
    the building puts there (detail.py desk_lamp: they carry real lights)."""
    ob("Top", (0, 0.765, 0), (0.97, 0.025, 0.42), "city_oak")
    for s in (-1, 1):
        ob("TopEdge", (0, 0.757, s * 0.435), (1.0, 0.022, 0.015), "city_walnut")
        ob("TopEdge", (s * 0.985, 0.757, 0), (0.015, 0.022, 0.42), "city_walnut")
        ob("Apron", (0, 0.68, s * 0.36), (0.86, 0.055, 0.014), "city_walnut")
        ob("Apron", (s * 0.88, 0.68, 0), (0.014, 0.055, 0.34), "city_walnut")
        ob("EndStretcher", (s * 0.88, 0.17, 0), (0.025, 0.03, 0.33), "city_walnut")
        for z in (-0.36, 0.36):
            ob("LegBlock", (s * 0.88, 0.67, z), (0.048, 0.065, 0.048), "city_walnut")
            for (y0, y1, r_) in ((0.0, 0.05, 0.045), (0.05, 0.22, 0.034), (0.22, 0.27, 0.05), (0.27, 0.5, 0.04), (0.5, 0.605, 0.03)):
                cyl("Leg", s * 0.88, y0, y1, z, r_, "city_walnut", 10)
        # the bench
        zb = s * 0.74
        ob("BenchSeat", (0, 0.435, zb), (0.92, 0.022, 0.15), "city_oak")
        ob("BenchRail", (0, 0.375, zb), (0.78, 0.035, 0.018), "city_walnut")
        for x in (-0.74, 0.74):
            ob("BenchEnd", (x, 0.205, zb), (0.028, 0.205, 0.12), "city_walnut")
            ob("BenchFoot", (x, 0.025, zb), (0.04, 0.025, 0.145), "city_walnut")
    ob("Stretcher", (0, 0.17, 0), (0.85, 0.022, 0.035), "city_walnut")
    r = rng(611)
    for (x, z, yaw, mk) in ((-0.18, -0.2, 6, "book_r"), (0.2, 0.22, 186, "book_b")):  # open books
        R = _rot(yaw)
        ob("BookCover", (x, 0.795, z), (0.17, 0.004, 0.125), mk, yaw=yaw)
        for s in (-1, 1):
            c = Vector((x, 0.799, z))
            _hull("BookPages", [tuple(c + R @ Vector((s * px, h, pz))) for (px, h) in ((0.004, 0.0), (0.004, 0.012), (0.06, 0.026), (0.155, 0.01), (0.155, 0.0)) for pz in (-0.112, 0.112)], "paper", False)
    y = 0.79
    for (mk, h, w, yaw) in (("book_g", 0.02, 0.13, 8), ("book_y", 0.014, 0.12, -12), ("book_br", 0.024, 0.115, 20), ("book_b", 0.015, 0.1, -3)):
        ob("StackBook", (0.3, y + h, -0.2), (w, h, w * 0.72), mk, yaw=yaw)
        ob("StackPages", (0.3, y + h, -0.2), (w + 0.012, h - 0.0065, w * 0.64), "paper", yaw=yaw)
        y += 2 * h + 0.006
    for k in range(4):
        ob("Note", (-0.3 + 0.09 * k, 0.7915 + 0.0012 * k, 0.2 + 0.04 * (k % 2)), (0.07, 0.0005, 0.1), "paper", yaw=r.uniform(-35, 35))
    tube("Inkwell", (-0.02, 0.815, 0.1), (0.04, 0.815, 0.12), 0.025, "city_glass", 10)
    ob("InkSpill", (0.07, 0.7925, 0.1), (0.04, 0.001, 0.03), "black", yaw=20)
    colbox(0, -1.0, 1.0, 0.0, 0.79, -0.45, 0.45)
    colbox(1, -0.92, 0.92, 0.0, 0.457, -0.89, -0.59)
    colbox(2, -0.92, 0.92, 0.0, 0.457, 0.59, 0.89)


def card_catalog():
    """A library card catalog: an oak cabinet of 30 little drawers on a walnut stand, each with a
    brass pull and a label; a few hang open full of cards, one is gone. Front towards -Z."""
    for x in (-0.66, 0.66):
        for z in (-0.2, 0.2):
            ob("Leg", (x, 0.2, z), (0.032, 0.2, 0.032), "city_walnut")
            ob("LegFoot", (x, 0.02, z), (0.042, 0.02, 0.042), "brass")
    ob("StandRail", (0, 0.36, 0), (0.69, 0.04, 0.23), "city_walnut")
    ob("Back", (0, 0.86, 0.2), (0.69, 0.445, 0.015), "city_oak")
    for x in (-0.7, 0.7):
        ob("Side", (x, 0.85, 0), (0.02, 0.46, 0.235), "city_oak")
    ob("Bottom", (0, 0.404, 0), (0.685, 0.016, 0.222), "city_oak")
    ob("CatTop", (0, 1.34, 0), (0.75, 0.02, 0.265), "city_walnut")
    ob("CatMould", (0, 1.314, 0), (0.73, 0.016, 0.25), "city_walnut")
    cols, rows = 6, 5
    cw, rh = 1.34 / cols, 0.84 / rows
    for i in range(cols + 1):
        ob("Stile", (-0.67 + cw * i, 0.86, -0.02), (0.01, 0.43, 0.205), "city_walnut")
    for j in range(rows + 1):
        ob("DrawerRail", (0, 0.44 + rh * j, -0.02), (0.67, 0.009, 0.2), "city_walnut")
    r = rng(613)
    out = {(1, 3): 0.14, (4, 1): 0.11, (2, 0): 0.05, (5, 4): 0.12}  # (the origin stays near the piece's middle)
    for i in range(cols):
        for j in range(rows):
            if (i, j) == (3, 2):  # this one walked off: the dark hole shows the back panel
                continue
            x, y = -0.67 + cw * (i + 0.5), 0.44 + rh * (j + 0.5)
            d = out.get((i, j), 0.0)
            z = -0.222 - d
            hw, hh = cw / 2 - 0.014, rh / 2 - 0.013
            ob("DrawerFront", (x, y, z), (hw, hh, 0.012), "city_oak")
            ob("DrawerLabel", (x, y + 0.026, z - 0.0145), (0.045, 0.018, 0.0025), "paper")
            ob("LabelFrame", (x, y + 0.026, z - 0.013), (0.053, 0.025, 0.002), "brass")
            tube("DrawerPull", (x, y - 0.025, z - 0.01), (x, y - 0.025, z - 0.034), 0.013, "brass", 8)
            if d > 0.1:
                ob("DrawerBox", (x, y - hh + 0.008, z + d / 2 + 0.02), (hw - 0.01, 0.006, d / 2 + 0.01), "city_oak")
                for s in (-1, 1):
                    ob("DrawerSide", (x + s * (hw - 0.012), y - 0.02, z + d / 2 + 0.02), (0.005, hh - 0.025, d / 2 + 0.01), "city_oak")
                zz = z + 0.025
                while zz < z + d:
                    ob("IndexCard", (x, y - 0.008 + r.uniform(0.0, 0.012), zz), (hw - 0.022, hh - 0.03, 0.0035), r.choice(("paper", "paper", "cream", "beige")), pitch=r.uniform(-8, 8))
                    zz += r.uniform(0.012, 0.022)
    ob("CatBook", (-0.45, 1.381, 0.02), (0.15, 0.02, 0.11), "book_r", yaw=14)
    ob("CatBook", (-0.44, 1.421, 0.02), (0.12, 0.013, 0.09), "book_g", yaw=-9)
    cyl("PencilCup", 0.1, 1.36, 1.45, -0.1, 0.035, "brass", 10)
    for (dx, dz) in ((-0.012, 0.01), (0.015, 0.0)):
        tube("Pencil", (0.1 + dx, 1.39, -0.1 + dz), (0.1 + dx * 4, 1.52, -0.1 + dz * 3), 0.005, "yellow", 6)
    ball("Globe", (0.48, 1.545, 0.02), 0.12, "book_b", 8, 14)  # a desk globe, its stand and its land
    cyl("GlobeFoot", 0.48, 1.36, 1.378, 0.02, 0.07, "brass", 12)
    cyl("GlobeStem", 0.48, 1.375, 1.43, 0.02, 0.012, "brass", 8)
    for (dx, dy, dz, rr) in ((-0.03, 0.04, -0.072, 0.055), (0.05, -0.03, -0.068, 0.05), (-0.08, -0.03, -0.02, 0.05)):
        ball("GlobeLand", (0.48 + dx, 1.545 + dy, 0.02 + dz), rr, "book_g", 4, 8)
    colbox(0, -0.74, 0.74, 0.0, 1.36, -0.25, 0.25)


def door_key(wmm, hmm, damage=0):
    """The node name of a leaf in door.glb: its size in millimetres, and its damage seed."""
    return "Door_w%04d_h%04d" % (wmm, hmm) + ("_d%d" % damage if damage else "")


def _door_variants():
    """Every leaf the buildings use, from their records (detail.py: working DoorSlots and DecoDoor
    dressing, assets/source/buildings/proud/<building>.json "door_leaves": [w, h, damage]), plus
    the 1.0 x 2.2 m default. Build the buildings first, then door_set()."""
    import glob, json
    keys = {(1000, 2200, 0)}
    for f in sorted(glob.glob(ROOT + "assets/source/buildings/proud/*.json")):
        with open(f, encoding="utf-8") as fh:
            for (w, h, d) in json.load(fh).get("door_leaves", []):
                keys.add((int(round(w * 1000)), int(round(h * 1000)), int(d)))
    return sorted(keys)


def door_set():
    """door.glb: one mesh per leaf size and damage (door_key), each with its origin on its hinge
    (built 3 m apart, then each mesh moved back to its own origin)."""
    start((0.0, 0.0, 0.0))
    groups = []
    for k, (wmm, hmm, d) in enumerate(_door_variants()):
        before = set(bpy.data.objects)
        door(wmm / 1000.0, hmm / 1000.0, d, x0=3.0 * k)
        groups.append((door_key(wmm, hmm, d), 3.0 * k, [o for o in bpy.data.objects if o not in before]))
    pushed = zf_clean()
    float_report("door")
    smooth_pieces([o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")])
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    for (name, xo, objs) in groups:
        objs = [o for o in objs if o.name in bpy.data.objects]
        with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=objs[0],
                                       selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
        o = objs[0]
        pushed += zf_resolve([o], passes=20, split_materials=True)
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(Matrix.Translation((-xo, 0.0, 0.0)))
        o.location = (xo, 0.0, 0.0)
        o.name = name
        o.data.name = name
        flatten_colors(o)
        _box_uvs(o)
    blend = ROOT + "assets/source/interior/door.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/interior/door.glb", export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")
    check_glb(ROOT + "assets/models/interior/door.glb")
    print("door: %d leaves %s, %d z-fight pushes" % (len(groups), [g[0] for g in groups], pushed))


# ------------------------------------------------------------------------------------------------
def _box_uvs(o):
    """Per-face box projection UVs (1 UV = 1 m): the glb has UVs for tangents; Godot's city
    materials are object-space triplanar and do not read them."""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [i for i in range(3) if i != ax]
        for l in f.loops:
            l[uv].uv = (l.vert.co[a], l.vert.co[b])
    bm.to_mesh(me)
    bm.free()


def float_report(label="", ground=0.03, gap=0.03):
    """Q1 grounding, at build time: every visible piece must touch (within `gap`) a piece that is
    held up -- by the ground (its bottom within `ground` of y 0, the check's 3 cm contact) or a collision body
    (-convcolonly / -convcol) -- the same support graph as tests/headless/prop_audit_check.gd.
    Prints the floating pieces by name (with where they are) and returns their names; the
    generators are fixed until it is empty."""
    from mathutils.bvhtree import BVHTree
    objs = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
    verts, polys, owner = [], [], []
    per = {}
    for k, o in enumerate(objs):
        mw = o.matrix_world
        base = len(verts)
        vs = [mw @ v.co for v in o.data.vertices]
        verts.extend(vs)
        per[k] = vs
        for p in o.data.polygons:
            polys.append([base + i for i in p.vertices])
            owner.append(k)
    tree = BVHTree.FromPolygons(verts, polys, epsilon=0.0)
    adj = {k: set() for k in range(len(objs))}
    for (a, b) in tree.overlap(tree):
        ka, kb = owner[a], owner[b]
        if ka != kb:
            adj[ka].add(kb)
            adj[kb].add(ka)
    for k, vs in per.items():
        for co in vs:
            for (_loc, _n, fi, _d) in tree.find_nearest_range(co, gap):
                j = owner[fi]
                if j != k:
                    adj[k].add(j)
                    adj[j].add(k)
    held = set()
    queue = []
    oy = S["O"][1] if "O" in S else 0.0
    for k, o in enumerate(objs):
        low = min(v.z for v in per[k]) + oy
        if o.name.endswith("colonly") or o.name.endswith("-convcol") or low <= ground:
            held.add(k)
            queue.append(k)

    def spread():
        while queue:
            k = queue.pop()
            for j in adj[k]:
                if j not in held:
                    held.add(j)
                    queue.append(j)

    spread()
    # Vertices alone miss two flat pieces lying face on face whose corners all clear the other
    # (a plank nailed across the middle of another), or a long piece lying along others (a pipe
    # on sleepers): the pieces still floating are sampled along their edges (every 5 cm) and over
    # their faces (a grid of up to 8 x 8), and the graph spread again.
    for k, o in enumerate(objs):
        if k in held:
            continue
        mw = o.matrix_world
        for e in o.data.edges:
            a, b = mw @ o.data.vertices[e.vertices[0]].co, mw @ o.data.vertices[e.vertices[1]].co
            n = min(400, int((b - a).length / 0.05) + 1)
            for i in range(1, n):
                for (_loc, _n, fi, _d) in tree.find_nearest_range(a + (b - a) * (i / n), gap):
                    m = owner[fi]
                    if m != k:
                        adj[k].add(m)
                        adj[m].add(k)
        for p in o.data.polygons:
            vs = [mw @ o.data.vertices[i].co for i in p.vertices]
            for t in range(1, len(vs) - 1):
                a, b, c = vs[0], vs[t], vs[t + 1]
                n = min(8, max(1, int(max((b - a).length, (c - a).length) / 0.08) + 1))
                for i in range(n + 1):
                    for j in range(n + 1 - i):
                        co = a + (b - a) * (i / n) + (c - a) * (j / n)
                        for (_loc, _n, fi, _d) in tree.find_nearest_range(co, gap):
                            m = owner[fi]
                            if m != k:
                                adj[k].add(m)
                                adj[m].add(k)
    for k in list(held):
        queue.append(k)
    spread()
    out = []
    for k, o in enumerate(objs):
        if k in held:
            continue
        c = sum(per[k], Vector()) / len(per[k])
        ox, oy2, oz = S["O"] if "O" in S else (0.0, 0.0, 0.0)
        out.append(o.name)
        best, near = 9.9, "-"
        for co in per[k]:
            for (_loc, _n, fi, dd) in tree.find_nearest_range(co, 0.5):
                j = owner[fi]
                if j in held and dd < best:
                    best, near = dd, objs[j].name
        print("FLOAT %s %s at (%.2f, %.2f, %.2f) size %.2f x %.2f x %.2f, %.3f m from %s" % (label, o.name, c.x + ox, c.z + oy2, -c.y + oz, o.dimensions.x, o.dimensions.z, o.dimensions.y, best, near))
    print("FLOATS %s: %d of %d pieces" % (label, len(out), len(objs)))
    return out


def finish_interior(name):
    pushed = zf_clean()
    float_report(name)
    vis = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("colonly")]
    smooth_pieces(vis)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=vis[0],
                                   selected_editable_objects=vis, selected_objects=vis):
        bpy.ops.object.join()
    o = vis[0]
    # Joined, the pieces are per-material parts of one mesh (Godot surfaces): settle any flush
    # faces left between different materials (zfight_check compares surfaces).
    pushed += zf_resolve([o], passes=20, split_materials=True)
    o.name = "SM_" + name
    o.data.name = "SM_" + name
    flatten_colors(o)
    _box_uvs(o)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    os.makedirs(ROOT + "assets/source/interior", exist_ok=True)
    blend = ROOT + "assets/source/interior/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=ROOT + "assets/models/interior/%s.glb" % name, export_format="GLB",
                                  use_selection=False, export_yup=True, export_apply=True, export_extras=True,
                                  export_image_format="NONE", export_vertex_color="ACTIVE")
    check_glb(ROOT + "assets/models/interior/%s.glb" % name)
    cols = [x for x in bpy.data.objects if x.name.endswith("colonly")]
    mats = len(o.data.materials)
    print("%s: %d tris, %d materials, %d collision boxes, %d z-fight pushes" % (name, tris, mats, len(cols), pushed))
    return tris


def build(name):
    start((0.0, 0.0, 0.0))
    globals()[name]()
    return finish_interior(name)


def build_all():
    return {n: build(n) for n in KIT}
