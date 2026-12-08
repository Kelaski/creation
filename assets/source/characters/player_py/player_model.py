# Player model (docs/decisions/2026-12-07-player-model-hitboxes.md): a plain, evenly proportioned
# human figure (no clothes yet), saved as assets/source/characters/player.blend and exported to
# assets/models/characters/player.glb.
# Frame: Godot coordinates (x = the player's right, y up, facing -Z), feet at the origin, standing.
# One mesh object per hitbox part, named as in player/player_hitboxes.gd ("head", "chest", "pelvis",
# "thigh_r", "shin_r", "foot_r", and the same _l), every origin at the feet (0, 0, 0): PlayerVisuals
# moves each part with PlayerHitboxes.part_transform to pose the crouch, so the numbers below must
# keep each part inside its hitbox (tests/headless/player_model_check checks it).
# One painted material, "body", recolored in Godot to the player's lobby color. No arms: the floating
# ball hands on the gun are drawn by WorldModel (ViewHands).
# Run: exec(open(".../player_model.py").read()); build()
exec(open(".../player_model.py").read()); build()
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os

OUT = ROOT + "assets/models/characters/"
BEVEL = 0.004
ROUND_DEG_PLAYER = 40.0

# Hitbox numbers (player/player_hitboxes.gd, standing pose).
LEG_X = 0.09
HEAD_C = (0.0, 1.474, 0.0)
HIP_Y, KNEE_Y, ANKLE_Y = 0.80, 0.43, 0.08

COLORS.update({"body": (0.80, 0.78, 0.74)})  # recolored in Godot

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


def tapered(p, a, b, ra, rb, m, sides=18, sz=1.0):
    """A tube from radius ra at a to rb at b (any direction), its z depth scaled by sz."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    pts = []
    for e, r in ((a, ra), (b, rb)):
        for i in range(sides):
            t = 2 * math.pi * i / sides
            q = e + u * (r * math.cos(t)) + v * (r * math.sin(t))
            pts.append((q.x, q.y, e.z + (q.z - e.z) * sz))
    return pts_hull(p, pts, m)


def head():
    p = "head"
    c = HEAD_C
    bl(p, (c[0], c[1] + 0.004, c[2]), 0.104, "body", rings=14, sides=28, sx=0.9, sz=0.98)  # a slightly narrow skull
    bl(p, (0.0, 1.425, -0.035), 0.072, "body", rings=10, sides=20, sx=0.95, sz=0.9)  # jaw and chin
    tapered(p, (0.0, 1.335, 0.0), (0.0, 1.40, 0.0), 0.044, 0.042, "body", sides=16)  # neck, top half
    bl(p, (0.0, 1.462, -0.098), 0.017, "body", rings=6, sides=12, sy=1.4)  # nose: which way it faces
    for sx in (-1, 1):
        bl(p, (sx * 0.094, 1.468, 0.004), 0.022, "body", rings=6, sides=12, sx=0.5, sy=1.3)  # ears
    return p


def chest():
    p = "chest"
    # Shoulders to ribs: a pill across the shoulders, flatter front to back, narrowing to the waist.
    pts_hull(p, pill_pts((-0.075, 1.215, 0.0), (0.075, 1.215, 0.0), 0.095, sz=0.82), "body")
    tapered(p, (0.0, 1.20, 0.0), (0.0, 1.12, 0.0), 0.14, 0.13, "body", sides=24, sz=0.6)  # ribs
    tapered(p, (0.0, 1.29, 0.0), (0.0, 1.34, 0.0), 0.046, 0.044, "body", sides=16)  # neck (the head has its top)
    return p


def pelvis():
    p = "pelvis"
    tapered(p, (0.0, 1.12, 0.0), (0.0, 0.98, 0.0), 0.112, 0.108, "body", sides=24, sz=0.75)  # waist
    bl(p, (0.0, 0.89, 0.0), 0.118, "body", rings=10, sides=24, sx=1.0, sz=0.78)  # hips
    return p


def leg(side):
    sx = 1.0 if side == "r" else -1.0
    x = sx * LEG_X
    th = "thigh_" + side
    tapered(th, (x, HIP_Y + 0.02, 0.0), (x, KNEE_Y, 0.0), 0.072, 0.052, "body")
    bl(th, (x, HIP_Y, 0.0), 0.072, "body", rings=8, sides=18)
    sh = "shin_" + side
    bl(sh, (x, KNEE_Y, -0.004), 0.056, "body", rings=8, sides=18)  # knee
    tapered(sh, (x, KNEE_Y, 0.0), (x, 0.26, 0.004), 0.054, 0.05, "body")  # calf
    tapered(sh, (x, 0.26, 0.004), (x, ANKLE_Y, 0.0), 0.05, 0.036, "body")
    ft = "foot_" + side
    foot = []
    for (yy, zf, zb, hw) in ((0.0, -0.115, 0.075, 0.042), (0.04, -0.118, 0.078, 0.044), (0.075, -0.05, 0.05, 0.036)):
        for i in range(14):
            t = 2 * math.pi * i / 14
            foot.append((x + hw * math.cos(t), yy, (zf + zb) * 0.5 + (zb - zf) * 0.5 * math.sin(t)))
    pts_hull(ft, foot, "body")
    bl(ft, (x, ANKLE_Y, 0.0), 0.038, "body", rings=6, sides=14)  # ankle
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
    chest()
    pelvis()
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
