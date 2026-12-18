# Z-fighting cleanup for the street prop kit (ruling R17). The street .glbs were modeled without a
# generator script, so this round-trips each one: import assets/models/street/<name>.glb, clean
# it with lib.py's zf_* helpers (hidden ground faces deleted, flush coplanar faces pushed apart,
# a multi-material mesh treated as one piece per material), save the result as
# assets/source/street/<name>.blend and export the .glb back over the original (its .import, and
# so the import script and uid, stay as they are).
# The fence panel is also narrowed to PANEL_MESH_WIDTH: ArenaBorder spaces posts PANEL_WIDTH (4 m)
# apart and scales each panel to its post-to-post chord, so a 4 m panel's ends met its
# neighbor's at the post center, flush rail tops overlapping inside the post.
# Run: exec(open(".../street_zfix.py").read()); fix_all()   (or one: fix("bench")). The props
# with a generator (props.py, cars_py/build.py) are rebuilt there; only hydrant, trash_can and street_sign
# still come from here.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
exec(open(ROOT + "assets/source/style/use_kit.py").read())  # palette names and painted shading
import os

STREET = ROOT + "assets/models/street/"
PANEL_MESH_WIDTH = 3.8  # of a 4.0 m pitch: ends 0.1 m short of the post center, inside the 0.4 m post


def _load(name):
    bpy.ops.wm.read_homefile(use_empty=True)
    S["mats"] = {}
    bpy.ops.import_scene.gltf(filepath=STREET + name + ".glb")


def _narrow_panel():
    xs = [(o.matrix_world @ v.co).x for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    half = max(abs(min(xs)), abs(max(xs)))
    k = (PANEL_MESH_WIDTH * 0.5) / half
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        inv = mw.inverted()
        for v in o.data.vertices:
            p = mw @ v.co
            p.x *= k
            v.co = inv @ p
        o.data.update()
    return half * 2.0


def smooth_imported(objs):
    """Art audit (2026-12-06): the round-tripped props (hydrant, trash can, street sign) came back
    flat shaded. The glTF import keeps every flat face's corners apart and carries custom normals:
    weld each visible mesh's corners, drop the custom normals, then lib.py smooth_round (curved
    pieces smooth, hard edges sharp). Collision meshes are left alone."""
    n = 0
    for o in objs:
        if o.type != "MESH" or "-col" in o.name or "convcol" in o.name:
            continue
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bm.to_mesh(me)
        bm.free()
        if me.has_custom_normals:
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        n += smooth_round(me)
    return n


# The hand-modeled props' materials -> style kit swatches.
SWATCHES = {"MAT_HydrantRed": "red", "MAT_Brass": "brass", "MAT_Trim": "trim_charcoal", "MAT_TrashGreen": "green_dk",
            "MAT_SignWhite": "trim_white", "MAT_SignRed": "red", "MAT_Steel": "steel"}


def paint_imported(objs):
    """Style kit: the MAT_* materials become their swatches, painted (flatten_colors). A prop that
    comes back in already painted (vcol_flat) keeps its colors: shading twice would darken it."""
    n = 0
    for o in objs:
        if o.type != "MESH" or "-col" in o.name or "convcol" in o.name:
            continue
        if any(m is not None and m.name.startswith("vcol_flat") for m in o.data.materials):
            o.data.color_attributes.active_color_index = 0
            continue
        for i, m in enumerate(o.data.materials):
            o.data.materials[i] = mat(SWATCHES[m.name])
        flatten_colors(o)
        n += 1
    return n


def fix(name):
    _load(name)
    note = ""
    if name == "fence_panel":
        note = " (narrowed from %.2f m to %.2f m)" % (_narrow_panel(), PANEL_MESH_WIDTH)
    objs = list(bpy.data.objects)
    zf_delete_ground_faces(objs)
    pushed = zf_resolve(objs, split_materials=True)
    left = zf_resolve(objs, passes=1, split_materials=True)
    smoothed = smooth_imported(objs)
    painted = paint_imported(objs)
    os.makedirs(ROOT + "assets/source/street", exist_ok=True)
    blend = ROOT + "assets/source/street/%s.blend" % name
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    import logging
    logging.disable(logging.WARNING)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=STREET + name + ".glb", export_format="GLB", use_selection=False,
                                  export_yup=True, export_apply=True, export_extras=True, export_vertex_color="ACTIVE")
    check_glb(STREET + name + ".glb")
    print("%s: %d z-fight pushes, %d left, %d pieces smoothed, %d painted%s" % (name, pushed, left, smoothed, painted, note))


def fix_all():
    for f in sorted(os.listdir(STREET)):
        if f.endswith(".glb"):
            fix(f[:-4])
