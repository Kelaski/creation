# Z-fighting cleanup for the street prop kit (ruling R17). The street .glbs were modelled without a
# generator script, so this round-trips each one: import assets/models/street/<name>.glb, clean
# it with lib.py's zf_* helpers (hidden ground faces deleted, flush coplanar faces pushed apart,
# a multi-material mesh treated as one piece per material), save the result as
# assets/source/street/<name>.blend and export the .glb back over the original (its .import, and
# so the import script and uid, stay as they are).
# The fence panel is also narrowed to PANEL_MESH_WIDTH: ArenaBorder spaces posts PANEL_WIDTH (4 m)
# apart and scales each panel to its post-to-post chord, so a 4 m panel's ends met its
# neighbour's at the post centre, flush rail tops overlapping inside the post.
# Run: exec(open(".../street_zfix.py").read()); fix_all()   (or one: fix("bench"))
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/lib.py")).read())
import os

STREET = ROOT + "assets/models/street/"
PANEL_MESH_WIDTH = 3.8  # of a 4.0 m pitch: ends 0.1 m short of the post centre, inside the 0.4 m post


def _load(name):
    bpy.ops.wm.read_homefile(use_empty=True)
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


def fix(name):
    _load(name)
    note = ""
    if name == "fence_panel":
        note = " (narrowed from %.2f m to %.2f m)" % (_narrow_panel(), PANEL_MESH_WIDTH)
    objs = list(bpy.data.objects)
    zf_delete_ground_faces(objs)
    pushed = zf_resolve(objs, split_materials=True)
    left = zf_resolve(objs, passes=1, split_materials=True)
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
                                  export_yup=True, export_apply=True, export_extras=True)
    print("%s: %d z-fight pushes, %d left%s" % (name, pushed, left, note))


def fix_all():
    for f in sorted(os.listdir(STREET)):
        if f.endswith(".glb"):
            fix(f[:-4])
