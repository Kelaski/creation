# Player model (docs/decisions/2026-12-07-player-model-hitboxes.md): a chunky TF2-style cartoon
# mannequin, saved as assets/source/characters/player.blend and exported to
# assets/models/characters/player.glb.
# Frame: Godot coordinates (x = the player's right, y up, facing -Z), feet at the origin, standing.
# One mesh object per hitbox part, named as in player/player_hitboxes.gd ("head", "torso",
# "thigh_r", "shin_r", "foot_r", and the same _l), every origin at the feet (0, 0, 0): PlayerVisuals moves
# each part with PlayerHitboxes.part_transform to pose the crouch, so the numbers below must keep
# each part inside its hitbox (tests/headless/player_model_check checks it, within a few cm for the
# nose, goggles and boot toes).
# Flat painted colors, no textures. "shirt" and "pants" are recolored in Godot to the player's lobby
# color (pants a darker shade); the rest keep their paint. No arms: the floating ball hands on the
# gun are drawn by WorldModel (ViewHands).
# Run: exec(open(".../player_model.py").read()); build()
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os

OUT = ROOT + "assets/models/characters/"
BEVEL = 0.004
ROUND_DEG_PLAYER = 40.0

# Hitbox numbers (player/player_hitboxes.gd, standing pose).
LEG_X = 0.12
LEG_R = 0.105
HEAD_C = (0.0, 1.40, 0.0)
HEAD_R = 0.18
TORSO_A = (-0.08, 1.02, 0.0)
TORSO_B = (0.08, 1.02, 0.0)
TORSO_R = 0.24
HIP_Y, KNEE_Y, ANKLE_Y = 0.74, 0.44, 0.11

COLORS.update({
    "shirt": (0.85, 0.85, 0.85), "pants": (0.55, 0.55, 0.55),  # recolored in Godot
    "skin": (0.96, 0.76, 0.60), "skin_dk": (0.86, 0.60, 0.46), "hair": (0.36, 0.22, 0.13),
    "strap": (0.14, 0.13, 0.13), "rim": (0.30, 0.31, 0.33), "lens": (0.38, 0.66, 0.82),
    "belt": (0.16, 0.11, 0.08), "buckle": (0.85, 0.66, 0.26), "button": (0.93, 0.91, 0.86),
    "boot": (0.26, 0.17, 0.11), "sole": (0.09, 0.08, 0.08), "lace": (0.88, 0.84, 0.74),
    "patch": (0.30, 0.30, 0.32), "mouth": (0.36, 0.12, 0.10),
})

S["parts"] = {}


def part(name, ob):
    S["parts"].setdefault(name, []).append(ob)
    return ob


def pts_hull(name, pts, m):
    return part(name, hull("P", pts, m, collide=False))


def bl(p, c, r, m, rings=8, sides=16, sx=1.0, sy=1.0, sz=1.0, ymin=None, ymax=None):
    """A ball (optionally squashed, optionally cut flat below ymin / above ymax)."""
    pts = []
    for k in range(rings + 1):
        ph = math.pi * k / rings - math.pi / 2
        for i in range(sides):
            t = 2 * math.pi * i / sides
            y = c[1] + r * sy * math.sin(ph)
            if ymin is not None:
                y = max(y, ymin)
            if ymax is not None:
                y = min(y, ymax)
            pts.append((c[0] + r * sx * math.cos(ph) * math.cos(t), y, c[2] + r * sz * math.cos(ph) * math.sin(t)))
    return pts_hull(p, pts, m)


def tb(p, a, b, r, m, sides=16):
    return part(p, tube("P", a, b, r, m, sides=sides))


def bx(p, c, h, m, yaw=0.0, pitch=0.0, roll=0.0):
    return part(p, obox("P", c, h, m, yaw=yaw, pitch=pitch, roll=roll))


def pill_pts(a, b, r, sz=1.0, rings=10, sides=20):
    """Points on a capsule along x (core a..b at one height, radius r), depth scaled by sz."""
    pts = []
    for end in (a, b):
        for k in range(rings + 1):
            ph = math.pi * k / rings - math.pi / 2
            for i in range(sides):
                t = 2 * math.pi * i / sides
                pts.append((end[0] + r * math.cos(ph) * math.cos(t), end[1] + r * math.sin(ph),
                            end[2] + r * sz * math.cos(ph) * math.sin(t)))
    return pts


def pill_band(a, b, r, y0, y1, sz=1.0, grow=1.0, sides=12):
    """Points of the pill's band between heights y0 and y1 (its cross-section at each height is a
    stadium round the core), pushed out by `grow`: a belt."""
    pts = []
    for y in (y0, y1):
        q = math.sqrt(max(r * r - (y - a[1]) ** 2, 0.0)) * grow
        for end, sgn in ((a, -1.0), (b, 1.0)):
            for i in range(sides + 1):
                t = math.pi * i / sides - math.pi / 2  # the half circle on this end's side
                pts.append((end[0] + sgn * q * math.cos(t), y, end[2] + q * sz * math.sin(t)))
    return pts


def head():
    p = "head"
    c = HEAD_C
    bl(p, c, 0.172, "skin", rings=12, sides=24)
    # Hair: a short cap over the top and back.
    bl(p, (0, 1.405, 0.006), 0.178, "hair", rings=12, sides=24, ymin=1.47)
    # Ears.
    for sx in (-1, 1):
        bl(p, (sx * 0.168, 1.395, 0.01), 0.038, "skin_dk", rings=6, sides=12, sx=0.6)
    # Nose and a little mouth.
    bl(p, (0.0, 1.385, -0.162), 0.03, "skin_dk", rings=6, sides=12, sz=0.8)
    bx(p, (0.0, 1.318, -0.150), (0.042, 0.010, 0.012), "mouth", pitch=-22.0)
    # Goggles: a strap band round the head and two round lenses on the front.
    tb(p, (0, 1.428, 0), (0, 1.468, 0), 0.177, "strap", sides=28)
    for sx in (-1, 1):
        tb(p, (sx * 0.06, 1.446, -0.128), (sx * 0.06, 1.446, -0.158), 0.040, "rim", sides=18)
        tb(p, (sx * 0.06, 1.446, -0.154), (sx * 0.06, 1.446, -0.163), 0.032, "lens", sides=18)
    return p


def torso():
    p = "torso"
    a = (TORSO_A[0] + 0.01, TORSO_A[1], 0.0)
    b = (TORSO_B[0] - 0.01, TORSO_B[1], 0.0)
    r = 0.228
    pts_hull(p, pill_pts(a, b, r, sz=0.9), "shirt")
    tb(p, (0, 1.17, 0.0), (0, 1.27, 0.0), 0.065, "skin_dk", sides=16)  # neck, up into the head
    # Collar round the neck.
    tb(p, (0, 1.215, 0.0), (0, 1.245, 0.0), 0.09, "shirt", sides=20)
    # Belt: the pill's band round the waist, a little proud, with a buckle.
    pts_hull(p, pill_band(a, b, r, 0.815, 0.865, sz=0.9, grow=1.06), "belt")
    bx(p, (0.0, 0.84, -0.142), (0.038, 0.028, 0.012), "buckle")
    # Buttons down the front, and a chest pocket patch.
    for y in (1.13, 1.05, 0.97, 0.90):
        dz = 0.9 * math.sqrt(max(r * r - (y - 1.02) ** 2, 0.0))
        bl(p, (0.0, y, -dz - 0.004), 0.013, "button", rings=4, sides=10, sz=0.6)
    bx(p, (0.11, 1.08, -0.188), (0.045, 0.04, 0.012), "patch", yaw=-20.0)
    return p


def leg(side):
    sx = 1.0 if side == "r" else -1.0
    x = sx * LEG_X
    th = "thigh_" + side
    tb(th, (x, HIP_Y + 0.04, 0.0), (x, KNEE_Y, 0.0), 0.098, "pants")
    bl(th, (x, HIP_Y + 0.02, 0.0), 0.10, "pants", rings=8, sides=16)  # the hip, rounded into the belly
    bl(th, (x, KNEE_Y, -0.01), 0.098, "pants", rings=8, sides=16)  # the knee
    bx(th, (x, KNEE_Y + 0.05, -0.088), (0.04, 0.045, 0.012), "patch", pitch=8.0)  # knee patch
    sh = "shin_" + side
    tb(sh, (x, KNEE_Y, 0.0), (x, 0.21, 0.0), 0.09, "pants")
    tb(sh, (x, 0.20, 0.0), (x, 0.235, 0.0), 0.098, "pants")  # cuff
    # Boot shaft round the ankle (shin part); the boot's foot, sole and laces are the foot part.
    tb(sh, (x, 0.10, 0.0), (x, 0.205, 0.0), 0.082, "boot")
    tb(sh, (x, 0.195, 0.0), (x, 0.215, 0.0), 0.088, "sole")  # the boot's top rim
    ft = "foot_" + side
    boot = []
    for (yy, zf, zb, hw) in ((0.022, -0.112, 0.085, 0.066), (0.07, -0.108, 0.088, 0.066), (0.118, -0.05, 0.075, 0.062)):
        for i in range(12):
            t = 2 * math.pi * i / 12
            boot.append((x + hw * math.cos(t), yy, (zf + zb) * 0.5 + (zb - zf) * 0.5 * math.sin(t)))
    for i in range(12):  # rounded toe cap
        t = math.pi * i / 11
        boot.append((x + 0.055 * math.cos(t), 0.05 + 0.04 * math.sin(t), -0.112))
    pts_hull(ft, boot, "boot")
    sole = []
    for yy in (0.0, 0.026):
        for i in range(12):
            t = 2 * math.pi * i / 12
            sole.append((x + 0.07 * math.cos(t), yy, -0.012 + 0.104 * math.sin(t)))
    pts_hull(ft, sole, "sole")
    for k in range(3):
        bx(ft, (x, 0.085 + k * 0.016, -0.072 + k * 0.016), (0.036, 0.005, 0.01), "lace", pitch=-35.0)
    return th, sh, ft


def _join(name, objs):
    """Bevels every piece, joins them into one mesh object `name` (origin at the feet), one
    material slot per material, curved pieces smooth shaded."""
    for o in objs:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = min(BEVEL, 0.25 * min(o.dimensions))
        m.segments = 1
        m.limit_method = "ANGLE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    mats = []
    bm = bmesh.new()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        smooth_round(me, ROUND_DEG_PLAYER)
        src = o.data.materials
        for poly in me.polygons:
            mt = src[poly.material_index] if len(src) else None
            if mt not in mats:
                mats.append(mt)
            poly.material_index = mats.index(mt)
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for mt in mats:
        out.materials.append(mt)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(name, out)
    S["coll"].objects.link(ob)
    return ob


def build():
    start((0.0, 0.0, 0.0))
    S["parts"] = {}
    head()
    torso()
    leg("r")
    leg("l")
    tris = 0
    for name, objs in S["parts"].items():
        me = _join(name, objs).data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    blend = ROOT + "assets/source/characters/player.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=OUT + "player.glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    print("player: %d tris, parts %s" % (tris, sorted(S["parts"].keys())))
    return tris


if __name__ == "__main__":
    build()
