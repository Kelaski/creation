# Style kit sample sheet (docs/art/style-kit.md): every palette swatch on a small stepped, grooved,
# bevelled block with the painted shading baked in, plus the detail helpers (the three column styles,
# the three railing styles, a wall with a window grid and trim bands). Exports
# res://assets/models/style/style_sample.glb, which tests/headless/style_kit_check reads and
# tests/tools/style_shots photographs. Not used in any map.
# Run in Blender:
#   exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/style/style_sample.py")).read()); build_sample()
import os
ROOT = __import__("os").path.expanduser("~/Documents/creation/")
exec(open(ROOT + "assets/source/buildings/blockout_py/lib.py").read())
exec(open(ROOT + "assets/source/style/style_kit.py").read())

FAM_ORDER = ["wall", "masonry", "trim", "roof_ground", "wood", "metal", "neutral", "accent", "glow"]
BLOCK = 0.6
PITCH = 0.95


def _block(name, key, bx, bz):
    """A 0.6 m block standing at Godot (bx, 0, bz): a raised step on top and a groove round its
    sides, so the shading shows a foot, creases and edges. Bevelled (prop class), painted."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=BLOCK)
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0.0, 0.0, BLOCK / 2))
    bm.faces.ensure_lookup_table()
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    r = bmesh.ops.inset_individual(bm, faces=[top], thickness=0.12, depth=0.0)
    bmesh.ops.translate(bm, verts=list(top.verts), vec=(0.0, 0.0, 0.14))
    # The groove: a ring cut round the sides at 0.2 m, pushed in 3 cm.
    sides = [f for f in bm.faces if abs(f.normal.z) < 0.1 and f.calc_center_median().z < BLOCK / 2 + 0.01]
    res = bmesh.ops.inset_region(bm, faces=sides, thickness=0.0, depth=0.0)
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.18), plane_no=(0, 0, 1))
    cut2 = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.24), plane_no=(0, 0, 1))
    band = [f for f in bm.faces if abs(f.normal.z) < 0.1 and 0.18 < f.calc_center_median().z < 0.24]
    ext = bmesh.ops.inset_individual(bm, faces=band, thickness=0.0, depth=-0.03)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(key))
    ob = bpy.data.objects.new(name, me)
    S["coll"].objects.link(ob)
    ob.location = g2b((bx, 0.0, bz))
    add_bevel(ob, "prop")
    apply_modifiers(ob)
    return ob


def _group(prefix, fn):
    """Runs fn (which makes lib pieces), joins every new object into one named prefix."""
    before = set(bpy.data.objects)
    fn()
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    return join(new, prefix)


def build_sample(out=None):
    start((0.0, 0.0, 0.0))
    use_palette()
    painted = []
    # Swatch rows, one per family, along x; rows step back in z.
    for row, fam in enumerate(FAM_ORDER):
        keys = [k for k in PALETTE if PALETTE[k]["family"] == fam]
        for i, k in enumerate(keys):
            x, z = i * PITCH, -row * PITCH
            if fam == "glow":
                ob = _block("Glow_" + k, k, x, z)
            else:
                ob = _block("Swatch_" + k, k, x, z)
                painted.append(ob)
    # Detail helpers, in front of the swatches (+z).
    painted.append(_group("ColRoman", lambda: column("ColRoman", 0.0, 3.0, 0.0, 3.6, "roman", r=0.28, collide=False)))
    painted.append(_group("ColBrutalist", lambda: column("ColBrutalist", 1.6, 3.0, 0.0, 3.6, "brutalist", r=0.32, collide=False)))
    painted.append(_group("ColModern", lambda: column("ColModern", 3.0, 3.0, 0.0, 3.6, "modern", r=0.2, collide=False)))
    painted.append(_group("RailSteel", lambda: railing("RailSteel", (4.2, 0.0, 3.0), (7.2, 0.0, 3.0), style="steel")))
    painted.append(_group("RailStone", lambda: railing("RailStone", (4.2, 0.0, 4.4), (7.2, 0.0, 4.4), style="stone")))
    painted.append(_group("RailConcrete", lambda: railing("RailConcrete", (4.2, 0.0, 5.8), (7.2, 0.0, 5.8), style="concrete")))

    def wall():
        box("WinWallBody", 8.4, 14.4, 0.0, 4.6, 2.8, 3.1, "wall_cream", collide=False)
        window_grid("WinWall", (11.4, 2.3, 3.1), 0.0, 3, 2, 1.0, 1.3, 0.8, 0.9, mkey="trim_white")
        trim_band("WinWallBase", (8.4, 0.0, 3.1), (14.4, 0.0, 3.1), 0.0, height=0.45, depth=0.05, yaw=0.0, mkey=trim_for("wall_cream"))
        trim_band("WinWallTop", (8.4, 0.0, 3.1), (14.4, 0.0, 3.1), 4.3, height=0.3, depth=0.08, yaw=0.0, mkey=trim_for("wall_cream"))
    painted.append(_group("WinWall", wall))
    n = 0
    for ob in painted:
        if ob is not None:
            paint(ob, ground_z=0.0)
            n += 1
    smooth_pieces([o for o in bpy.data.objects if not o.name.startswith(("Swatch_", "Glow_"))])
    dst = out or ROOT + "assets/models/style/style_sample.glb"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    blend = ROOT + "assets/source/style/style_sample.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    if os.path.exists(blend + "1"):
        os.remove(blend + "1")
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    with bpy.context.temp_override(window=win, area=area, scene=bpy.context.scene, active_object=None):
        bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=False, export_yup=True,
                                  export_apply=True, export_extras=True)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("style_sample: %d painted objects, %d objects, %d triangles -> %s" % (n, len(bpy.data.objects), tris, dst))
