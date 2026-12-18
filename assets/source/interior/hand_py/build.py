# Builds the hand-shaped furniture (hand_py/<name>.py, each with a function <name>()), one file per
# piece, with the street props' tools (street/hand_py/build.py): same paint, same wear, same checks.
# A name that interior_py/kit.py also has is the old model; the file here replaces it.
#   blender -b -P tools/blender/gen_here.py -- assets/source/interior/hand_py/build.py "run(['sofa'])"
# Size, origin (base center, front -Z) and collision stay those of interior_props_check's list.
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/street/hand_py/build.py"), encoding="utf-8").read())
FURN = sorted(_os.path.basename(p)[:-3] for p in _glob.glob(ROOT + "assets/source/interior/hand_py/*.py")
              if _os.path.basename(p) != "build.py")
PARK = PARK + tuple(FURN)
# finish_prop and the makers write to the street folders: the same code, pointed at the interior ones
_src = open(ROOT + "assets/source/street/street_py/props.py", encoding="utf-8").read()
_src = _src[_src.index("def finish_prop("):]
_src = _src[:_src.index("\n\n\ndef ")]
exec(_src.replace("assets/source/street/", "assets/source/interior/").replace("assets/models/street/", "assets/models/interior/"))
_src = open(ROOT + "assets/source/street/hand_py/build.py", encoding="utf-8").read()
_src = _src[_src.index("def _maker("):]
_src = _src[:_src.index("\n\n\nfor ")]
exec(_src.replace("assets/source/street/hand_py/", "assets/source/interior/hand_py/"))
for _n in FURN:
    globals()[_n] = _maker(_n)


def colhull(i, pts):
    """Invisible convex collision body: Collision<i>-convcolonly (as in interior_py/kit.py)."""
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


def colbox(i, x0, x1, y0, y1, z0, z1):
    return colhull(i, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
