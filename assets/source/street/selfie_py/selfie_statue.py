# The painted bronze of a young man taking a mirror selfie: ball cap, oversized printed tee, skinny
# jeans, slides, phone in his right hand. wrecks.py selfie_statue() stands him on the plinth.
# build_figure(ROOT, palette) -> one finished mesh object ("Figure", vertex colors on vcol_flat), life
# size, 1 unit = 1 m, facing Blender -Y with his soles' underside at z = FIGURE_FOOT.
# Stages, each exec'd in one namespace: cam, params, parts, tee, jeans, cap, hair, slides, phone,
# prints, paint. The body comes from body.npz (body.py).
import json, os


def build_figure(root, palette, coll):
    ns = {"ROOT": root, "PAL": palette, "col": coll, "THIN": {"tee": .24, "jeans": .34, "cap": .7, "cap_": .7, "hair": .6, "sl_": .6}}
    d = root + "assets/source/street/selfie_py/"
    exec(_SETUP, ns)
    for f in ("cam", "params", "parts", "tee_params", "_bind", "tee", "jeans", "_bind2", "cap", "hair", "slides", "phone", "prints", "_limbs", "paint"):
        code = _GLUE[f] if f in _GLUE else open(d + f + ".py", encoding="utf-8").read()
        exec(compile(code, f, "exec"), ns)
    return ns["FIGURE"], ns["SOLE_BOT"]


_SETUP = """
import bpy, bmesh, math, json, random
import numpy as np
from mathutils import Vector, Matrix, noise, geometry
from mathutils.bvhtree import BVHTree
V = Vector
"""
_GLUE = {
    "_bind": """
BODY = dict(np.load(ROOT + "assets/source/street/selfie_py/body.npz"))
J = {k: (V(a), V(b)) for k, (a, b) in json.loads(str(BODY["joints"])).items()}
me = bpy.data.meshes.new("skin"); me.from_pydata(BODY["co"].tolist(), [], BODY["quads"].tolist()); me.update()
me.attributes.new("scalp", "FLOAT", "POINT").data.foreach_set("value", BODY["scalp"].astype(np.float32))
skin = bpy.data.objects.new("skin", me); col.objects.link(skin)
for p in me.polygons: p.use_smooth = True
T = TEE
""",
    "_bind2": """
PARTS = {"skin": skin, "tee": tee, "jeans": jeans, "collar": collar}
ob = PARTS
for n, c in (("skin", "copper"), ("tee", "trim_white"), ("jeans", "trim_navy"), ("collar", "trim_white")): PARTS[n]["c"] = c
""",
    "_limbs": """
ank = {s: J["foot." + s][0] for s in "RL"}; kn = {s: J["lowerleg01." + s][0] for s in "RL"}; hp = {s: J["upperleg01." + s][0] for s in "RL"}
""",
}
