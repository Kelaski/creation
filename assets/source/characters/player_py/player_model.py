# Player model (docs/decisions/2026-12-07-player-model-hitboxes.md): a plain human body (no clothes
# yet) from MPFB2 (MakeHuman for Blender, extensions.blender.org/add-ons/mpfb; its base mesh and
# rig are CC0), arms posed once in a two-handed hold on the gun. Saved as
# assets/source/characters/player.blend, exported to assets/models/characters/player.glb, and the
# hitboxes measured from it are written to player/player_hitboxes_data.gd (generated: never edit).
# Needs the MPFB extension enabled in Blender (2.0.18 used).
# Frame: Godot coordinates (x = the player's right, y up, facing -Z), feet at the origin, standing,
# HEIGHT tall. One mesh object per hitbox part ("head", "chest", "pelvis", "thigh_r", "shin_r",
# "foot_r", and the same _l) plus "arms" (drawn, not hittable), every origin at the feet:
# PlayerVisuals moves each part with PlayerHitboxes.part_transform to pose the crouch.
# One painted material, "body", recolored in Godot to the player's lobby color.
# Run: exec(open(".../player_model.py").read()); build()
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os, importlib
from mathutils import Matrix

OUT = ROOT + "assets/models/characters/"
DATA_OUT = ROOT + "player/player_hitboxes_data.gd"
HEIGHT = 1.584  # the movement capsule's standing height (MoveTuning.stand_h)
# MPFB macro sliders (0..1). gender 1 = male; everything else average.
MACRO = {"gender": 1.0, "age": 0.5, "muscle": 0.5, "weight": 0.5, "proportions": 0.5, "height": 0.5,
         "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.33, "caucasian": 0.33, "african": 0.33}}
# Where the wrists go (Godot player space): the right hand on the gun's grip at WorldModel's hold,
# the left under the handguard (the rifle's WeaponModel.HAND_REST), and where each elbow points.
WRIST_R = (0.235, 0.985, 0.0)
WRIST_L = (0.21, 0.95, -0.32)
ELBOW_R = (0.60, 0.70, 0.30)
ELBOW_L = (-0.40, 0.75, -0.10)
FINGER_CURL_DEG = 55.0  # a loose fist round the grip
DECIMATE = 0.3  # keep this share of the MPFB mesh's faces
# Crouch pose (must fit the 1.012 m crouched capsule): hips this high and this far back of the
# ankles, the upper body leaning forward this much about the hips; the head stays level.
CROUCH_HIP_Y = 0.38
CROUCH_HIP_BACK = 0.16
CROUCH_LEAN_DEG = 48.0
RADIUS_PAD = 0.005

COLORS.update({"body": (0.80, 0.78, 0.74)})  # recolored in Godot

ZONE = {"head": 0, "chest": 1, "pelvis": 1, "thigh": 2, "shin": 2, "foot": 2}


def part_of_bone(n):
    """The model part a deform bone's vertices go to."""
    side = "_r" if n.endswith(".R") else ("_l" if n.endswith(".L") else "")
    if n.startswith(("upperleg",)) or n.startswith("pelvis."):
        return "thigh" + side if n.startswith("upperleg") else "pelvis"
    if n.startswith("lowerleg"):
        return "shin" + side
    if n.startswith(("foot", "toe")):
        return "foot" + side
    if n.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")):
        return "arms"
    if n.startswith(("clavicle", "shoulder", "breast", "spine01", "spine02", "neck01")):
        return "chest"
    if n.startswith(("spine03", "spine04", "spine05", "root")):
        return "pelvis"
    return "head"  # neck02/03, head, jaw, eyes, face muscles


def g(v):
    """Blender (final, turned and scaled) -> Godot coordinates."""
    return Vector((v.x, v.z, -v.y))


def _ctx():
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    return bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene,
                                     view_layer=bpy.context.view_layer)


def build():
    start((0.0, 0.0, 0.0))
    hs = importlib.import_module("bl_ext.user_default.mpfb.services.humanservice").HumanService
    with _ctx():
        human = hs.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                feet_on_ground=True, scale=0.1, macro_detail_dict=MACRO)
        rig = hs.add_builtin_rig(human, "default")
    s = HEIGHT / human.dimensions.z
    # MPFB space (faces -Y) -> final Blender space (faces +Y = Godot -Z), HEIGHT tall.
    M = Matrix.Scale(s, 4) @ Matrix.Rotation(math.pi, 4, "Z")
    Mi = M.inverted()

    def mp(gp):
        return Mi @ g2b(gp)

    # Arms: IK from the wrists to the grips, fingers curled.
    for side, wrist, elbow in (("R", WRIST_R, ELBOW_R), ("L", WRIST_L, ELBOW_L)):
        t = bpy.data.objects.new("ik_t_" + side, None)
        p = bpy.data.objects.new("ik_p_" + side, None)
        for e, at in ((t, wrist), (p, elbow)):
            bpy.context.scene.collection.objects.link(e)
            e.location = mp(at)
        c = rig.pose.bones["lowerarm02." + side].constraints.new("IK")
        c.target, c.pole_target = t, p
        c.pole_angle = math.radians(-90.0)
        c.chain_count = 4
        c.use_tail = True
        for f in range(1, 6):
            for j in range(1, 4):
                fb = rig.pose.bones.get("finger%d-%d.%s" % (f, j, side))
                if fb is not None:
                    fb.rotation_mode = "XYZ"
                    fb.rotation_euler = (math.radians(FINGER_CURL_DEG if f > 1 else 25.0), 0.0, 0.0)
    bpy.context.view_layer.update()

    # Each face's part (from the bone weights of its vertices), as a face attribute that survives
    # the mask, the pose and the decimation.
    me0 = human.data
    names = {vg.index: vg.name for vg in human.vertex_groups}
    bones = set(b.name for b in rig.data.bones)
    parts = ["head", "chest", "pelvis", "arms", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l"]
    vpart = []
    for v in me0.vertices:
        acc = {}
        for ge in v.groups:
            n = names.get(ge.group)
            if n in bones and ge.weight > 0.0:
                k = part_of_bone(n)
                acc[k] = acc.get(k, 0.0) + ge.weight
        vpart.append(max(acc, key=acc.get) if acc else None)
    attr = me0.attributes.get("part") or me0.attributes.new("part", "INT", "FACE")
    for poly in me0.polygons:
        votes = {}
        for vi in poly.vertices:
            k = vpart[vi]
            if k is not None:
                votes[k] = votes.get(k, 0) + 1
        attr.data[poly.index].value = parts.index(max(votes, key=votes.get)) if votes else -1
    dec = human.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = DECIMATE
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(human.evaluated_get(dg), depsgraph=dg)
    me.transform(M)
    # Keep the whole body's smooth normals on every part, so the cuts between parts don't show.
    nrm = me.attributes.new("nrm", "FLOAT_VECTOR", "POINT")
    for i, n in enumerate(me.vertex_normals):
        nrm.data[i].vector = n.vector
    # Landmarks from the posed rig, in Godot space.
    def bone_head(n):
        return g(M @ (rig.matrix_world @ rig.pose.bones[n].head))
    L = {n: bone_head(n) for n in ("neck02", "head", "spine02", "spine03", "spine05",
                                    "upperarm01.R", "upperarm01.L")}
    for sd in ("R", "L"):
        for n in ("upperleg01", "lowerleg01", "foot", "toe3-1"):
            L[n + "." + sd] = bone_head(n + "." + sd)
    hb = rig.pose.bones["head"]
    head_mid = g(M @ (rig.matrix_world @ ((hb.head + hb.tail) * 0.5)))
    bpy.data.objects.remove(rig, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(("ik_", "Human")):
            bpy.data.objects.remove(o, do_unlink=True)

    # Split by part; one material.
    m_body = mat("body")
    pts = {}
    objs = {}
    for idx, name in enumerate(parts):
        bmx = bmesh.new()
        bmx.from_mesh(me)
        lay = bmx.faces.layers.int.get("part")
        bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f[lay] != idx], context="FACES")
        bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if not v.link_faces], context="VERTS")
        out = bpy.data.meshes.new(name)
        bmx.to_mesh(out)
        bmx.free()
        ns = [tuple(d.vector) for d in out.attributes["nrm"].data]
        for a in list(out.attributes):
            if a.name in ("part", "nrm"):
                out.attributes.remove(a)
        out.materials.clear()
        out.materials.append(m_body)
        for poly in out.polygons:
            poly.material_index = 0
        out.shade_smooth()
        out.normals_split_custom_set_from_vertices(ns)
        ob = bpy.data.objects.new(name, out)
        S["coll"].objects.link(ob)
        objs[name] = ob
        pts[name] = [g(v.co) for v in out.vertices]
    bpy.data.meshes.remove(me)

    # Hitboxes: a core segment per part between landmarks, radius reaching its vertices.
    def radius(name, a, b):
        ds = sorted(_seg_dist(p, a, b) for p in pts[name])
        return ds[int(0.995 * (len(ds) - 1))] + RADIUS_PAD if ds else 0.05

    hit = {}
    neck = L["neck02"]
    # Head: up the middle from the neck to a radius below the top of the head.
    top = max(p.y for p in pts["head"])
    a = Vector((0, neck.y + 0.02, head_mid.z))
    b = Vector((0, top - 0.11, head_mid.z))
    for _ in range(3):
        r = radius("head", a, b)
        b = Vector((0, max(top - r, a.y), head_mid.z))
    hit["head"] = [a, b]
    # Chest: across the shoulders, centered on its vertices, as wide as they go less the radius.
    cp = pts["chest"]
    lo = Vector((min(p.x for p in cp), min(p.y for p in cp), min(p.z for p in cp)))
    hi = Vector((max(p.x for p in cp), max(p.y for p in cp), max(p.z for p in cp)))
    mid = (lo + hi) * 0.5
    half = (hi - lo) * 0.5
    sh_x = max(half.x - max(half.y, half.z), 0.02)
    sh_y = mid.y
    hit["chest"] = [Vector((-sh_x, mid.y, mid.z)), Vector((sh_x, mid.y, mid.z))]
    hip_y = (L["upperleg01.R"].y + L["upperleg01.L"].y) * 0.5
    hit["pelvis"] = [Vector((0, hip_y, L["spine05"].z)), Vector((0, L["spine03"].y, L["spine03"].z))]
    for sd, k in (("R", "_r"), ("L", "_l")):
        hit["thigh" + k] = [L["upperleg01." + sd], L["lowerleg01." + sd]]
        hit["shin" + k] = [L["lowerleg01." + sd], L["foot." + sd]]
        fp = pts["foot" + k]
        fx = sum(p.x for p in fp) / len(fp)
        heel = max(p.z for p in fp)
        toe = min(p.z for p in fp)
        fr = 0.045
        hit["foot" + k] = [Vector((fx, fr, heel - fr)), Vector((fx, fr, toe + fr))]
    rad = {n: radius(n, *hit[n]) for n in hit}
    rad["foot_r"] = max(rad["foot_r"], 0.045)
    rad["foot_l"] = max(rad["foot_l"], 0.045)

    # Crouch: legs folded with the feet planted, the upper body leaning forward about the hips.
    crouch = {}
    hips_mid = (hit["thigh_r"][0] + hit["thigh_l"][0]) * 0.5
    for k in ("_r", "_l"):
        H, K = hit["thigh" + k]
        A = hit["shin" + k][1]
        lt, ls = (K - H).length, (A - K).length
        H2 = Vector((H.x, CROUCH_HIP_Y, A.z + CROUCH_HIP_BACK))
        K2 = _knee(H2, A, lt, ls)
        crouch["thigh" + k] = _rigid(H, K, H2, K2)
        crouch["shin" + k] = _rigid(K, A, K2, A)
        crouch["foot" + k] = Matrix.Identity(4)
    hips_mid2 = Vector((hips_mid.x, CROUCH_HIP_Y, hit["shin_r"][1].z + CROUCH_HIP_BACK))
    lean = Matrix.Rotation(math.radians(-CROUCH_LEAN_DEG), 4, "X")
    up = Matrix.Translation(hips_mid2) @ lean @ Matrix.Translation(-hips_mid)
    crouch["pelvis"] = up
    crouch["chest"] = up
    crouch["head"] = Matrix.Translation(up @ neck - neck)  # the head stays level
    sh_mid = Vector((0, sh_y, hit["chest"][0].z))
    arms_shift = up @ sh_mid - sh_mid  # the arms and the gun move without turning
    head_top = (hit["head"][1] + crouch["head"].to_translation()).y + rad["head"]
    print("crouched head top %.3f (capsule 1.012)" % head_top)

    _write_data(hit, rad, crouch, arms_shift)
    tris = 0
    for ob in objs.values():
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    blend = ROOT + "assets/source/characters/player.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    with _ctx():
        bpy.ops.export_scene.gltf(filepath=OUT + "player.glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    print("player: %d tris, parts %s" % (tris, sorted(objs)))
    print("hitboxes:", {n: (tuple(round(c, 3) for c in hit[n][0]), tuple(round(c, 3) for c in hit[n][1]), round(rad[n], 3)) for n in hit})
    return tris


def _seg_dist(p, a, b):
    ab = b - a
    t = 0.0 if ab.length_squared < 1e-9 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def _knee(H, A, lt, ls):
    """The knee for a hip at H and an ankle at A with thigh and shin lengths lt / ls, bent forward
    (-Z), in the leg's own upright plane."""
    d = A - H
    dist = min(d.length, lt + ls - 1e-4)
    a = (lt * lt - ls * ls + dist * dist) / (2.0 * dist)
    h = math.sqrt(max(lt * lt - a * a, 0.0))
    u = d.normalized()
    fwd = Vector((0, 0, -1))
    n = (fwd - u * fwd.dot(u)).normalized()
    return H + u * a + n * h


def _rigid(a0, b0, a1, b1):
    """The turn-and-move taking segment a0..b0 to a1..b1 (same length)."""
    q = (b0 - a0).normalized().rotation_difference((b1 - a1).normalized())
    R = q.to_matrix().to_4x4()
    return Matrix.Translation(a1) @ R @ Matrix.Translation(-a0)


def _v3(v):
    return "Vector3(%.4f, %.4f, %.4f)" % (v.x, v.y, v.z)


def _tf(m):
    r = m.to_3x3()
    t = m.to_translation()
    # Godot Transform3D(x_axis, y_axis, z_axis, origin): basis columns.
    cols = [r.col[i] for i in range(3)]
    return "Transform3D(%s, %s, %s, %s)" % (_v3(cols[0]), _v3(cols[1]), _v3(cols[2]), _v3(t))


def _write_data(hit, rad, crouch, arms_shift):
    order = ["head", "chest", "pelvis", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l"]
    joint = {"shin_r": "thigh_r", "foot_r": "shin_r", "shin_l": "thigh_l", "foot_l": "shin_l"}
    lines = [
        "extends RefCounted",
        "## GENERATED by assets/source/characters/player_py/player_model.py from the player model: never",
        "## edit by hand, regenerate. PlayerHitboxes reads it.",
        "",
        "## name, zone (PlayerHitboxes.Zone), r, standing core segment a..b, the crouch pose as a",
        "## turn-and-move of the standing part, and the part it hangs from (\"joint\").",
        "const PARTS: Array[Dictionary] = [",
    ]
    for n in order:
        z = ZONE[n.split("_")[0]]
        j = (', "joint": "%s"' % joint[n]) if n in joint else ""
        lines.append('\t{"name": "%s", "zone": %d, "r": %.4f, "a": %s, "b": %s%s,' % (n, z, rad[n], _v3(hit[n][0]), _v3(hit[n][1]), j))
        lines.append('\t\t"crouch": %s},' % _tf(crouch[n]))
    lines.append("]")
    lines.append("## How far the arms and the held gun move when crouched (they keep their angle).")
    lines.append("const ARMS_CROUCH_SHIFT: Vector3 = %s" % _v3(arms_shift))
    lines.append("")
    os.makedirs(os.path.dirname(DATA_OUT), exist_ok=True)
    open(DATA_OUT, "w", newline="\n").write("\n".join(lines))
