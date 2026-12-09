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


# The block's profile, bottom up: (half-width, height). A groove 18-24 cm up, 3 cm deep; a raised
# step on top, 12 cm in from the edge and 14 cm tall, with straight sides.
BLOCK_PROFILE = [(0.30, 0.0), (0.30, 0.18), (0.27, 0.18), (0.27, 0.24), (0.30, 0.24), (0.30, 0.60),
                 (0.18, 0.60), (0.18, 0.74)]


def _block(name, key, bx, bz):
    """A 0.6 m block standing at Godot (bx, 0, bz): a groove round its sides and a raised step on
    top, so the shading shows a foot, creases and edges. One closed mesh lofted from square rings
    (BLOCK_PROFILE); bevelled (prop class)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for hw, y in BLOCK_PROFILE:
        rings.append([bm.verts.new((sx * hw, sy * hw, y)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for lo, hi in zip(rings, rings[1:]):
        for i in range(4):
            bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    # Flat rings (a ledge between two rings at one height) give zero-area faces only where the
    # half-width doesn't change; none here, but drop any degenerate face to be safe.
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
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
    # Only the round pieces shade smooth: the brutalist pier's 45-degree chamfers, the stone and
    # concrete railings and the wall stay crisp (smooth_round would round the chamfered pier off).
    smooth_pieces([o for o in bpy.data.objects if o.name.startswith(("ColRoman", "ColModern", "RailSteel"))])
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
    check_glb(dst)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("style_sample: %d painted objects, %d objects, %d triangles -> %s" % (n, len(bpy.data.objects), tris, dst))
