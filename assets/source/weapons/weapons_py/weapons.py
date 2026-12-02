# Weapon models (docs/decisions/2026-12-02-weapon-models.md): five chunky TF2-style guns and the
# grenade round, each saved as assets/source/weapons/<id>.blend and exported to
# assets/models/weapons/<id>.glb.
# Frame: Godot coordinates (x right, y up), the gun pointing along -Z, origin in the receiver at the
# grip (where the placeholder boxes sat, so ViewModel / WorldModel hold positions still fit).
# Flat painted colours, no textures. Each gun's identity colour is a painted part (rifle blue,
# shotgun orange, sniper green, launcher red, bat tan). Parts are convex hulls with a small bevel
# (applied on export) for the soft cartoon edge.
# Objects in each .glb: "Body" (everything that does not move), the moving parts the view model
# drives in code ("Pump", "Mag", "Bolt", "Drum": origin at the part's own pivot), and the "Muzzle"
# empty at the barrel tip.
# Run: exec(open(".../weapons.py").read()); build_all()   (or build("ar"))
exec(open("~/Documents/creation/assets/source/buildings/blockout_py/lib.py").read())
import os

OUT = ROOT + "assets/models/weapons/"
WEAPONS = ["ar", "shotgun", "sniper", "gl", "bat", "grenade"]
BEVEL = 0.006

COLORS.update({
    "gun": (0.20, 0.21, 0.23), "gun_lt": (0.34, 0.35, 0.38), "gun_dk": (0.10, 0.10, 0.11),
    "grip": (0.13, 0.12, 0.12), "tape": (0.62, 0.62, 0.58), "brass": (0.80, 0.62, 0.26),
    "wood_gun": (0.52, 0.32, 0.17), "wood_gun_dk": (0.36, 0.21, 0.11), "bat_wood": (0.80, 0.64, 0.40),
    "acc_ar": (0.22, 0.42, 0.85), "acc_shotgun": (0.95, 0.52, 0.12), "acc_sniper": (0.28, 0.66, 0.32),
    "acc_gl": (0.82, 0.17, 0.14), "hazard": (0.95, 0.78, 0.10), "sticker": (0.96, 0.92, 0.55),
    "sticker_pink": (0.95, 0.45, 0.65), "lens": (0.30, 0.55, 0.75), "shell_red": (0.75, 0.14, 0.10),
    "nail": (0.62, 0.63, 0.64),
})

S["parts"] = {}


def part(name, ob):
    """Files a piece under a part (Body unless it moves)."""
    S["parts"].setdefault(name, []).append(ob)
    return ob


def bx(c, h, m, pitch=0.0, yaw=0.0, roll=0.0, p="Body"):
    return part(p, obox("P", c, h, m, yaw=yaw, pitch=pitch, roll=roll))


def tb(a, b, r, m, sides=12, p="Body"):
    return part(p, tube("P", a, b, r, m, sides=sides))


def cone(a, b, ra, rb, m, sides=12, p="Body"):
    """A tapered tube from radius ra at a to rb at b (along z only: guns point along -Z)."""
    pts = []
    for (e, r) in ((a, ra), (b, rb)):
        for i in range(sides):
            t = 2 * math.pi * i / sides
            pts.append((e[0] + r * math.cos(t), e[1] + r * math.sin(t), e[2]))
    return part(p, hull("P", pts, m, collide=False))


def bl(c, r, m, rings=6, sides=12, p="Body"):
    return part(p, ball("P", c, r, m, rings=rings, sides=sides))


def muzzle(z, y=0.0):
    empty("Muzzle", (0.0, y, z))


def tape_band(z0, z1, half_w, half_h, y=0.0):
    """Duct tape wrapped round a part: a slightly larger grey box."""
    bx((0.0, y, (z0 + z1) * 0.5), (half_w + 0.003, half_h + 0.003, abs(z1 - z0) * 0.5), "tape")


# ------------------------------------------------------------------------------------------------
def ar():
    acc = "acc_ar"
    bx((0.0, 0.0, -0.02), (0.028, 0.042, 0.16), "gun")                       # receiver
    bx((0.0, 0.05, -0.04), (0.018, 0.01, 0.15), "gun_dk")                    # top rail
    for k in range(6):
        bx((0.0, 0.062, -0.16 + k * 0.045), (0.016, 0.003, 0.012), "gun_lt")  # rail teeth
    bx((0.0, 0.004, -0.27), (0.034, 0.04, 0.11), acc)                        # handguard
    for k in range(3):
        bx((0.035, 0.004, -0.31 + k * 0.05), (0.002, 0.022, 0.012), "gun_dk")  # vents
        bx((-0.035, 0.004, -0.31 + k * 0.05), (0.002, 0.022, 0.012), "gun_dk")
    tape_band(-0.20, -0.17, 0.034, 0.04, 0.004)
    tb((0.0, 0.01, -0.38), (0.0, 0.01, -0.50), 0.016, "gun_dk")              # barrel
    tb((0.0, 0.01, -0.495), (0.0, 0.01, -0.56), 0.025, "gun")                # muzzle brake
    for k in range(2):
        bx((0.0, 0.01, -0.515 - k * 0.022), (0.026, 0.007, 0.004), "gun_dk")
    bx((0.0, 0.075, -0.33), (0.006, 0.02, 0.006), "gun_dk")                  # front sight
    bx((0.0, 0.072, 0.07), (0.014, 0.016, 0.012), "gun_dk")                  # rear sight
    bx((0.0, -0.075, 0.07), (0.02, 0.05, 0.026), "grip", pitch=-15)          # pistol grip
    bx((0.0, -0.048, 0.025), (0.004, 0.022, 0.035), "gun_dk")                # trigger guard
    bx((0.0, -0.006, 0.17), (0.022, 0.028, 0.05), "gun")                     # stock tube
    bx((0.0, -0.025, 0.25), (0.026, 0.055, 0.04), acc, pitch=-8)             # stock
    bx((0.0, -0.03, 0.292), (0.028, 0.06, 0.006), "grip", pitch=-8)          # butt pad
    bx((0.03, 0.01, -0.05), (0.002, 0.018, 0.03), "sticker")                 # smiley sticker
    bx((0.031, 0.01, -0.05), (0.001, 0.004, 0.004), "gun_dk")
    # Magazine (drops out on reload): a curved stack, origin at its top.
    bx((0.0, -0.075, -0.075), (0.019, 0.04, 0.03), "gun_dk", pitch=10, p="Mag")
    bx((0.0, -0.13, -0.085), (0.019, 0.025, 0.028), "gun_dk", pitch=20, p="Mag")
    bx((0.0, -0.158, -0.095), (0.021, 0.006, 0.03), acc, pitch=20, p="Mag")
    muzzle(-0.56, 0.01)
    return {"Mag": (0.0, -0.04, -0.075)}


def shotgun():
    acc = "acc_shotgun"
    bx((0.0, 0.0, 0.0), (0.034, 0.05, 0.13), "gun")                          # receiver
    bx((0.035, 0.008, -0.01), (0.002, 0.02, 0.05), "gun_dk")                 # ejection port
    tb((0.0, 0.018, -0.12), (0.0, 0.018, -0.66), 0.022, "gun_dk", sides=14)  # barrel
    tb((0.0, 0.018, -0.645), (0.0, 0.018, -0.68), 0.026, "gun", sides=14)    # muzzle ring
    tb((0.0, -0.035, -0.12), (0.0, -0.035, -0.58), 0.017, "gun", sides=12)   # tube magazine
    tb((0.0, -0.035, -0.575), (0.0, -0.035, -0.60), 0.02, "gun_dk", sides=12)
    bx((0.0, 0.005, -0.56), (0.012, 0.024, 0.01), "gun_dk")                  # barrel clamp
    bl((0.0, 0.047, -0.64), 0.008, "brass", rings=4, sides=8)                # bead sight
    tape_band(-0.46, -0.43, 0.02, 0.05, -0.008)                              # taped-up clamp
    for k in range(4):                                                        # side-saddle shells
        tb((-0.038, 0.0 - 0.0, 0.03 - k * 0.032), (-0.06, 0.0, 0.03 - k * 0.032), 0.011, "shell_red", sides=8)
        tb((-0.06, 0.0, 0.03 - k * 0.032), (-0.066, 0.0, 0.03 - k * 0.032), 0.0115, "brass", sides=8)
    bx((0.0, -0.08, 0.1), (0.021, 0.05, 0.028), "grip", pitch=-18)           # grip
    bx((0.0, -0.05, 0.06), (0.004, 0.02, 0.03), "gun_dk")                    # trigger guard
    bx((0.0, -0.02, 0.24), (0.03, 0.05, 0.1), acc, pitch=-10)                # stock
    bx((0.0, -0.035, 0.335), (0.032, 0.06, 0.008), "grip", pitch=-10)        # butt pad
    bx((-0.031, -0.02, 0.22), (0.002, 0.02, 0.025), "sticker_pink")          # sticker
    # Pump (racks back on each shot): origin at its centre.
    bx((0.0, -0.038, -0.33), (0.034, 0.034, 0.085), acc, p="Pump")
    for k in range(4):
        bx((0.0, -0.038, -0.39 + k * 0.04), (0.036, 0.036, 0.006), "wood_gun_dk", p="Pump")
    muzzle(-0.68, 0.018)
    return {"Pump": (0.0, -0.038, -0.33)}


def sniper():
    acc = "acc_sniper"
    bx((0.0, 0.0, -0.02), (0.03, 0.04, 0.15), "gun")                         # receiver
    bx((0.0, -0.01, -0.3), (0.034, 0.04, 0.16), acc)                         # forestock
    tb((0.0, 0.012, -0.3), (0.0, 0.012, -0.84), 0.018, "gun_dk", sides=12)   # barrel
    bx((0.0, 0.012, -0.87), (0.026, 0.022, 0.035), "gun")                    # muzzle brake
    for k in range(3):
        bx((0.027, 0.012, -0.85 - k * 0.016), (0.002, 0.014, 0.004), "gun_dk")
        bx((-0.027, 0.012, -0.85 - k * 0.016), (0.002, 0.014, 0.004), "gun_dk")
    # Scope: tube with bells and two mounts.
    tb((0.0, 0.085, -0.16), (0.0, 0.085, 0.04), 0.022, "gun_dk", sides=14)
    cone((0.0, 0.085, -0.16), (0.0, 0.085, -0.22), 0.022, 0.034, "gun_dk", sides=14)
    cone((0.0, 0.085, 0.04), (0.0, 0.085, 0.08), 0.022, 0.03, "gun_dk", sides=14)
    tb((0.0, 0.085, -0.221), (0.0, 0.085, -0.223), 0.03, "lens", sides=14)
    tb((0.0, 0.085, 0.081), (0.0, 0.085, 0.083), 0.026, "lens", sides=14)
    tb((0.0, 0.085, -0.07), (0.0, 0.118, -0.07), 0.012, "gun", sides=10)     # turret
    tb((-0.032, 0.085, -0.05), (0.032, 0.085, -0.05), 0.011, "gun", sides=10)
    bx((0.0, 0.055, -0.12), (0.012, 0.018, 0.01), "gun")                     # mounts
    bx((0.0, 0.055, 0.01), (0.012, 0.018, 0.01), "gun")
    tape_band(-0.04, -0.02, 0.022, 0.022, 0.085)                             # taped scope
    bx((0.0, -0.07, 0.09), (0.02, 0.048, 0.026), "grip", pitch=-12)          # grip
    bx((0.0, -0.045, 0.045), (0.004, 0.02, 0.03), "gun_dk")
    bx((0.0, -0.05, -0.04), (0.018, 0.03, 0.03), "gun_dk")                   # magazine
    bx((0.0, -0.01, 0.22), (0.028, 0.045, 0.11), acc, pitch=-5)              # stock
    bx((0.0, 0.04, 0.2), (0.02, 0.012, 0.06), "grip")                        # cheek rest
    bx((0.0, -0.02, 0.333), (0.03, 0.055, 0.008), "grip", pitch=-5)          # butt pad
    bx((0.035, -0.01, -0.3), (0.002, 0.015, 0.03), "sticker")
    # Bolt (cycles back after each shot): handle out to the right, origin at its root.
    tb((0.0, 0.03, 0.03), (0.0, 0.03, 0.09), 0.011, "gun_lt", sides=10, p="Bolt")
    tb((0.0, 0.03, 0.075), (0.06, 0.012, 0.075), 0.006, "gun_lt", sides=8, p="Bolt")
    bl((0.064, 0.01, 0.075), 0.012, "gun_dk", rings=4, sides=10, p="Bolt")
    muzzle(-0.905, 0.012)
    return {"Bolt": (0.0, 0.03, 0.06)}


def gl():
    acc = "acc_gl"
    bx((0.0, 0.0, 0.03), (0.04, 0.05, 0.1), "gun")                           # frame
    tb((0.0, 0.02, -0.15), (0.0, 0.02, -0.48), 0.045, "gun_dk", sides=16)    # barrel
    tb((0.0, 0.02, -0.47), (0.0, 0.02, -0.52), 0.052, acc, sides=16)         # muzzle ring
    for k in range(3):                                                        # hazard stripes
        tb((0.0, 0.02, -0.24 - k * 0.05), (0.0, 0.02, -0.26 - k * 0.05), 0.047, "hazard", sides=16)
    bx((0.0, 0.07, -0.08), (0.008, 0.02, 0.1), "gun_dk")                     # top strap
    bx((0.0, 0.1, -0.12), (0.022, 0.018, 0.012), "gun_dk")                   # ladder sight
    bx((0.0, -0.04, -0.3), (0.016, 0.05, 0.02), "grip", pitch=8)             # front grip
    bx((0.0, -0.075, 0.1), (0.021, 0.05, 0.028), "grip", pitch=-15)          # grip
    bx((0.0, -0.045, 0.06), (0.004, 0.02, 0.03), "gun_dk")
    bx((0.0, 0.0, 0.18), (0.024, 0.024, 0.06), "gun")                        # stock arm
    bx((0.0, -0.02, 0.25), (0.03, 0.06, 0.02), acc)                          # butt plate
    bx((0.041, 0.02, 0.06), (0.002, 0.02, 0.025), "sticker_pink")
    # Drum (turns one chamber per shot): six chambers round the z axis, origin at its centre.
    c = (0.0, -0.01, -0.07)
    tb((c[0], c[1], c[2] + 0.07), (c[0], c[1], c[2] - 0.07), 0.068, acc, sides=18, p="Drum")
    for k in range(6):
        t = 2 * math.pi * k / 6
        x, y = c[0] + 0.042 * math.cos(t), c[1] + 0.042 * math.sin(t)
        tb((x, y, c[2] + 0.072), (x, y, c[2] + 0.06), 0.016, "gun_dk", sides=10, p="Drum")
        tb((x + 0.064 * math.cos(t) * 0.1, y + 0.064 * math.sin(t) * 0.1, c[2] - 0.05), (x + 0.064 * math.cos(t) * 0.1, y + 0.064 * math.sin(t) * 0.1, c[2] + 0.05), 0.006, "gun_dk", sides=6, p="Drum")
    tb((c[0], c[1], c[2] + 0.08), (c[0], c[1], c[2] - 0.08), 0.014, "gun_lt", sides=10, p="Drum")  # axle
    muzzle(-0.52, 0.02)
    return {"Drum": c}


def bat():
    # A taped-up wooden bat with a few nails through the end (silly, decayed Poopville).
    cone((0.0, 0.0, 0.03), (0.0, 0.0, -0.4), 0.021, 0.03, "bat_wood", sides=14)
    cone((0.0, 0.0, -0.4), (0.0, 0.0, -0.74), 0.03, 0.05, "bat_wood", sides=14)
    cone((0.0, 0.0, -0.74), (0.0, 0.0, -0.78), 0.05, 0.04, "bat_wood", sides=14)
    tb((0.0, 0.0, 0.03), (0.0, 0.0, 0.055), 0.03, "wood_gun_dk", sides=14)   # knob
    for k in range(5):                                                        # grip tape
        tb((0.0, 0.0, 0.02 - k * 0.04), (0.0, 0.0, -0.012 - k * 0.04), 0.024 + k * 0.0006, "grip", sides=14)
    tb((0.0, 0.0, -0.55), (0.0, 0.0, -0.59), 0.046, "tape", sides=14)        # duct tape band
    for k, (yaw, z) in enumerate(((0, -0.66), (75, -0.7), (150, -0.64), (230, -0.69), (300, -0.72))):
        t = math.radians(yaw)
        a = (0.03 * math.cos(t), 0.03 * math.sin(t), z)
        b = (0.085 * math.cos(t), 0.085 * math.sin(t), z + 0.01)
        tb(a, b, 0.004, "nail", sides=6)
        bl(b, 0.007, "nail", rings=3, sides=6)
    bx((0.033, 0.0, -0.32), (0.002, 0.012, 0.04), "sticker")                 # brand label
    muzzle(-0.8, 0.0)
    return {}


def grenade():
    # The launcher's round: a squat pill with a red band and a fuse cap, pointing along -Z.
    tb((0.0, 0.0, 0.05), (0.0, 0.0, -0.05), 0.1, "gun_dk", sides=16)
    bl((0.0, 0.0, -0.05), 0.1, "gun_dk", rings=6, sides=16)
    bl((0.0, 0.0, 0.05), 0.1, "gun_dk", rings=6, sides=16)
    tb((0.0, 0.0, 0.025), (0.0, 0.0, -0.025), 0.104, "acc_gl", sides=16)
    tb((0.0, 0.0, -0.14), (0.0, 0.0, -0.17), 0.03, "hazard", sides=12)
    tb((0.0, 0.0, 0.13), (0.0, 0.0, 0.16), 0.045, "brass", sides=12)
    return {}


# ------------------------------------------------------------------------------------------------
def _join(name, objs, pivot):
    """Bevels every piece (modifier evaluated, no operators), joins them into one mesh object
    `name` with one material slot per material, its origin at `pivot` (Godot coords) or 0."""
    for o in objs:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = BEVEL
        m.segments = 1
        m.limit_method = "ANGLE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    mats = []
    bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        src = o.data.materials
        for poly in me.polygons:
            mt = src[poly.material_index] if len(src) else None
            if mt not in mats:
                mats.append(mt)
            poly.material_index = mats.index(mt)
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    org = g2b(pivot) if pivot is not None else Vector((0.0, 0.0, 0.0))
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=-org)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mt in mats:
        out.materials.append(mt)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(name, out)
    ob.location = org
    S["coll"].objects.link(ob)
    return ob


def build(wid):
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    pivots = globals()[wid]()
    tris = 0
    for name, objs in S["parts"].items():
        ob = _join(name, objs, pivots.get(name))
        me = ob.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    blend = ROOT + "assets/source/weapons/%s.blend" % wid
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")  # no .blend1 backup beside the source
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=OUT + wid + ".glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    print("%s: %d tris, parts %s" % (wid, tris, sorted(S["parts"].keys())))
    return tris


def build_all():
    return {w: build(w) for w in WEAPONS}


if __name__ == "__main__":
    build_all()
