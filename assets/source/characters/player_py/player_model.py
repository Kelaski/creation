# Player model (docs/decisions/2026-12-07-player-model-hitboxes.md): a plain human body (no clothes
# yet) from MPFB2 (MakeHuman for Blender, extensions.blender.org/add-ons/mpfb; its base mesh and
# rig are CC0), arms posed once in a two-handed hold on the gun. Saved as
# assets/source/characters/player.blend, exported to assets/models/characters/player.glb, and the
# hitboxes measured from it are written to player/player_hitboxes_data.gd (generated: never edit).
# Needs the MPFB extension enabled in Blender (2.0.18 used).
# Frame: Godot coordinates (x = the player's right, y up, facing -Z), feet at the origin, standing,
# HEIGHT tall. One mesh object per hitbox part ("head", "chest", "pelvis", "thigh_r", "shin_r",
# "foot_r", and the same _l) plus "arms" (drawn, not hittable), every origin at the feet:
# PlayerVisuals moves each part with PlayerHitboxes.part_transform to pose the crouch. The arms
# carry a "crouch" shape key instead, re-aimed at the lowered gun from the leaned shoulders. Every
# other part has a "crouch" key too, for its joints' bends, so the parts stay joined when crouched.
# One painted material, "body", recolored in Godot to the player's lobby color.
# Run: exec(open(".../player_model.py").read()); build()
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os, importlib
from mathutils import Matrix

OUT = ROOT + "assets/models/characters/"
DATA_OUT = ROOT + "player/player_hitboxes_data.gd"
HEIGHT = 1.584  # the movement capsule's standing height (MoveTuning.stand_h)
# MPFB macro sliders (0..1). gender 1 = male; a bit stockier than average (0.5), so players are easier to see.
MACRO = {"gender": 1.0, "age": 0.5, "muscle": 0.75, "weight": 0.7, "proportions": 0.5, "height": 0.5,
         "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.33, "caucasian": 0.33, "african": 0.33}}
# The gun others see sits at HOLD (WorldModel.hold_position in player/player.tscn: keep them the
# same), at chest height in front of the right shoulder. The right wrist goes on its grip; the left
# cups the front of the receiver (the guns are long for this body's reach, so not the handguard).
# Offsets from HOLD; each elbow points toward its ELBOW. Godot player space.
HOLD = (0.161, 1.107, -0.258)
GRIP_R = (-0.011, -0.027, 0.088)
GRIP_L = (-0.061, -0.067, -0.012)
ELBOW_R = (0.45, 0.95, -0.05)
ELBOW_L = (-0.15, 0.85, -0.25)
FINGER_CURL_DEG = 55.0  # a loose fist round the grip
THICKEN = 0.018  # m the torso, arms and legs are pushed out along their normals; head, hands and feet keep their size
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


def _thicken(me, names):
    """Pushes the body out by THICKEN, fading to nothing at the head, hands and feet by bone weight,
    so it stays smooth and the standing and crouched meshes get the same amount per vertex."""
    ns = [n.vector.copy() for n in me.vertex_normals]
    for v, n in zip(me.vertices, ns):
        full = total = 0.0
        for ge in v.groups:
            b = names.get(ge.group)
            if b is None:
                continue
            total += ge.weight
            if part_of_bone(b) not in ("head", "foot_r", "foot_l") and not b.startswith(("wrist", "finger", "metacarpal")):
                full += ge.weight
        if total > 0.0:
            v.co += n * (THICKEN * full / total)
    me.update()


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
    hold = Vector(HOLD)
    wrists = {"R": hold + Vector(GRIP_R), "L": hold + Vector(GRIP_L)}
    targets = {}
    for side, elbow in (("R", ELBOW_R), ("L", ELBOW_L)):
        wrist = wrists[side]
        t = bpy.data.objects.new("ik_t_" + side, None)
        targets[side] = t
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

    for sd in ("R", "L"):
        tail = g(M @ (rig.matrix_world @ rig.pose.bones["lowerarm02." + sd].tail))
        print("standing wrist %s misses its target by %.3f m" % (sd, (tail - wrists[sd]).length))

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
    # Before the armature, so both poses decimate the same rest mesh and keep the same vertices.
    arm_i = next(i for i, m in enumerate(human.modifiers) if m.type == "ARMATURE")
    _move_modifier(human, "Decimate", arm_i)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(human.evaluated_get(dg), depsgraph=dg)
    me.transform(M)
    deform = {i: n for i, n in names.items() if n in bones}
    _thicken(me, deform)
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
    for sd in ("R", "L"):
        reach = (wrists[sd] - L["upperarm01." + sd]).length
        arm_len = sum(rig.pose.bones[n + "." + sd].length for n in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")) * s
        print("arm %s: shoulder %s to wrist %.3f of %.3f m" % (sd, tuple(round(c, 3) for c in L["upperarm01." + sd]), reach, arm_len))

    # Crouch pose of the upper body (see the crouch block below): needed now to pose the arms.
    up = _crouch_up(L)
    sh_mid = (L["upperarm01.R"] + L["upperarm01.L"]) * 0.5
    arms_shift = up @ sh_mid - sh_mid  # the gun moves with the shoulders, without turning
    # Crouched model: pose the rig the way each part's crouch transform moves it (the legs folded,
    # the upper body leaned, the head level), re-aim the wrists at the lowered gun, and keep every
    # vertex's crouched place for the parts' shape keys. Vertices weighted across two parts blend
    # between them, so the parts stay joined when crouched.
    neck = L["neck02"]
    crouch = _crouch_parts(L, up)
    Gb = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Godot -> Blender
    W = rig.matrix_world
    fb = {n: Gb @ t @ Gb.inverted() for n, t in crouch.items()}  # the same in final Blender space
    m0 = {pb.name: pb.matrix.copy() for pb in rig.pose.bones}
    # A bone that starts a part (no parent, or a parent in another part) takes its part's move;
    # the bones below it follow. The arms are left to the IK.
    anchors = []
    for pb in rig.pose.bones:
        part = part_of_bone(pb.name)
        if part == "arms" or part not in fb:
            continue
        if pb.parent is None or part_of_bone(pb.parent.name) != part:
            depth = 0
            q = pb.parent
            while q is not None:
                depth += 1
                q = q.parent
            anchors.append((depth, pb.name, part))
    for depth, n, part in sorted(anchors):
        t_rig = W.inverted() @ Mi @ fb[part] @ M @ W
        rig.pose.bones[n].matrix = t_rig @ m0[n]
        bpy.context.view_layer.update()
    for sd in ("R", "L"):
        targets[sd].location = mp(wrists[sd] + arms_shift)
    bpy.context.view_layer.update()
    for sd in ("R", "L"):
        tail = g(M @ (rig.matrix_world @ rig.pose.bones["lowerarm02." + sd].tail))
        print("crouched wrist %s misses its target by %.3f m" % (sd, (tail - (wrists[sd] + arms_shift)).length))
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me_c = bpy.data.meshes.new_from_object(human.evaluated_get(dg), depsgraph=dg)
    me_c.transform(M)
    _thicken(me_c, deform)
    assert len(me_c.vertices) == len(me.vertices), "the crouch pose changed the vertex count"
    cpos = me.attributes.new("cpos", "FLOAT_VECTOR", "POINT")
    for i, v in enumerate(me_c.vertices):
        cpos.data[i].vector = v.co
    bpy.data.meshes.remove(me_c)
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
        cp = [d.vector.copy() for d in out.attributes["cpos"].data]
        for a in list(out.attributes):
            if a.name in ("part", "nrm", "cpos"):
                out.attributes.remove(a)
        out.materials.clear()
        out.materials.append(m_body)
        for poly in out.polygons:
            poly.material_index = 0
        out.shade_smooth()
        out.normals_split_custom_set_from_vertices(ns)
        ob = bpy.data.objects.new(name, out)
        S["coll"].objects.link(ob)
        # Every part's crouch shape, in its own frame: PlayerVisuals also moves each hitbox part by
        # its crouch transform, so the key holds what that move alone gets wrong (the bends at the
        # joints). The arms have no transform: their key holds their whole crouch.
        undo = fb[name].inverted() if name in fb else Matrix.Identity(4)
        ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="crouch")
        key.value = 0.0  # standing by default; PlayerVisuals drives it
        for i, co in enumerate(cp):
            key.data[i].co = undo @ co
        objs[name] = ob
        pts[name] = [g(v.co) for v in out.vertices]
    bpy.data.meshes.remove(me)

    # Hitboxes: a core segment per part between landmarks, radius reaching its vertices.
    def radius(name, a, b):
        ds = sorted(_seg_dist(p, a, b) for p in pts[name])
        return ds[int(0.995 * (len(ds) - 1))] + RADIUS_PAD if ds else 0.05

    hit = {}
    ends = {}  # a shin's real ankle: the foot hangs from it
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
        knee, ankle = L["lowerleg01." + sd], L["foot." + sd]
        ends["shin" + k] = ankle
        low = radius("shin" + k, knee, ankle) - 0.015  # the capsule's round end stays off the floor
        if ankle.y < low:
            ankle = knee.lerp(ankle, (knee.y - low) / (knee.y - ankle.y))
        hit["shin" + k] = [knee, ankle]
        fp = pts["foot" + k]
        fx = sum(p.x for p in fp) / len(fp)
        heel = max(p.z for p in fp)
        toe = min(p.z for p in fp)
        fr = 0.045
        hit["foot" + k] = [Vector((fx, fr, heel - fr)), Vector((fx, fr, toe + fr))]
    rad = {n: radius(n, *hit[n]) for n in hit}
    rad["foot_r"] = max(rad["foot_r"], 0.045)
    rad["foot_l"] = max(rad["foot_l"], 0.045)

    # Crouch: computed above (_crouch_parts), from the same landmarks as these hitboxes.
    head_top = (hit["head"][1] + crouch["head"].to_translation()).y + rad["head"]
    print("crouched head top %.3f (capsule 1.012)" % head_top)

    _write_data(hit, rad, crouch, arms_shift, ends)
    tris = 0
    for ob in objs.values():
        ob.data.calc_loop_triangles()
        tris += len(ob.data.loop_triangles)
    os.makedirs(OUT, exist_ok=True)
    blend = ROOT + "assets/source/characters/player.blend"
    os.makedirs(os.path.dirname(blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    with _ctx():
        bpy.ops.export_scene.gltf(filepath=OUT + "player.glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_image_format="NONE")
    print("player: %d tris, parts %s" % (tris, sorted(objs)))
    print("hitboxes:", {n: (tuple(round(c, 3) for c in hit[n][0]), tuple(round(c, 3) for c in hit[n][1]), round(rad[n], 3)) for n in hit})
    return tris


def _crouch_up(L):
    """The crouched upper body's turn-and-move (Godot space): the hips lowered to CROUCH_HIP_Y and
    CROUCH_HIP_BACK behind the ankles, leaning forward CROUCH_LEAN_DEG about them."""
    hips_mid = (L["upperleg01.R"] + L["upperleg01.L"]) * 0.5
    hips_mid2 = Vector((hips_mid.x, CROUCH_HIP_Y, L["foot.R"].z + CROUCH_HIP_BACK))
    lean = Matrix.Rotation(math.radians(-CROUCH_LEAN_DEG), 4, "X")
    return Matrix.Translation(hips_mid2) @ lean @ Matrix.Translation(-hips_mid)


def _crouch_parts(L, up):
    """Each hitbox part's crouch turn-and-move (Godot space): legs folded with the feet planted,
    the pelvis and chest leaning with `up`, the head kept level."""
    crouch = {}
    for sd, k in (("R", "_r"), ("L", "_l")):
        H, K, A = L["upperleg01." + sd], L["lowerleg01." + sd], L["foot." + sd]
        lt, ls = (K - H).length, (A - K).length
        H2 = Vector((H.x, CROUCH_HIP_Y, A.z + CROUCH_HIP_BACK))
        K2 = _knee(H2, A, lt, ls)
        crouch["thigh" + k] = _rigid(H, K, H2, K2)
        crouch["shin" + k] = _rigid(K, A, K2, A)
        crouch["foot" + k] = Matrix.Identity(4)
    crouch["pelvis"] = up
    crouch["chest"] = up
    neck = L["neck02"]
    crouch["head"] = Matrix.Translation(up @ neck - neck)  # the head stays level
    return crouch


def _move_modifier(ob, name, index):
    while list(ob.modifiers).index(ob.modifiers[name]) > index:
        with bpy.context.temp_override(object=ob):
            bpy.ops.object.modifier_move_up(modifier=name)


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


def _write_data(hit, rad, crouch, arms_shift, ends):
    order = ["head", "chest", "pelvis", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l"]
    joint = {"shin_r": "thigh_r", "foot_r": "shin_r", "shin_l": "thigh_l", "foot_l": "shin_l"}
    lines = [
        "extends RefCounted",
        "## GENERATED by assets/source/characters/player_py/player_model.py from the player model: never",
        "## edit by hand, regenerate. PlayerHitboxes reads it.",
        "",
        "## name, zone (PlayerHitboxes.Zone), r, standing core segment a..b, the crouch pose as a",
        "## turn-and-move of the standing part, the part it hangs from (\"joint\"), and a shin's ankle (\"end\").",
        "const PARTS: Array[Dictionary] = [",
    ]
    for n in order:
        z = ZONE[n.split("_")[0]]
        j = (', "joint": "%s"' % joint[n]) if n in joint else ""
        if n in ends:
            j += ', "end": %s' % _v3(ends[n])
        lines.append('\t{"name": "%s", "zone": %d, "r": %.4f, "a": %s, "b": %s%s,' % (n, z, rad[n], _v3(hit[n][0]), _v3(hit[n][1]), j))
        lines.append('\t\t"crouch": %s},' % _tf(crouch[n]))
    lines.append("]")
    lines.append("## How far the held gun moves when crouched (it keeps its angle; the arms follow it in their shape key).")
    lines.append("const ARMS_CROUCH_SHIFT: Vector3 = %s" % _v3(arms_shift))
    lines.append("")
    os.makedirs(os.path.dirname(DATA_OUT), exist_ok=True)
    open(DATA_OUT, "w", newline="\n").write("\n".join(lines))
