# Builds the hand-shaped street props (hand_py/<name>.py, each with a function <name>()), one file
# per asset, with the shared tools: meshkit.py, carkit.py's cutting and wear tools, handkit.py.
# A name that wrecks.py or props.py also has is the old model; the file here replaces it.
#   blender -b -P tools/blender/gen_here.py -- assets/source/street/hand_py/build.py "run(['tanker_wreck'])"
import glob as _glob
import os as _os
exec(open(_os.path.expanduser("~/Documents/creation/assets/source/street/street_py/wrecks.py"), encoding="utf-8").read())
for _f in ("bus_py/meshkit.py", "cars_py/carkit.py", "cars_py/zfcheck.py", "hand_py/handkit.py"):
    exec(open(ROOT + "assets/source/street/" + _f, encoding="utf-8").read())
COLORS.update(roles({"inner": "steel_dk", "gasket": "rubber", "trim": "trim_charcoal", "dust": "stone_dk", "stain": "rust", "rust": "soil",
                     "chrome": "steel_lt", "seat": "wood_dk", "foam": "cardboard", "lens_red": "red_dk", "lens_amber": "copper", "liner": "iron"}))
HAND = sorted(_os.path.basename(p)[:-3] for p in _glob.glob(ROOT + "assets/source/street/hand_py/*.py")
              if _os.path.basename(p) not in ("build.py", "handkit.py"))
PARK = PARK + tuple(HAND)   # build(): they make their own collision


def _maker(n):
    def go():   # each file runs only when its prop is built, so one prop's colors never change another's
        exec(open(ROOT + "assets/source/street/hand_py/%s.py" % n, encoding="utf-8").read(), globals())
        globals()[n]()
        if _os.environ.get("TRIS"):   # where the triangles go
            by = {}
            for o in bpy.data.objects:
                if o.type == "MESH":
                    k = o.name.split("_")[0].split(".")[0]
                    by[k] = by.get(k, 0) + sum(len(f.vertices) - 2 for f in o.data.polygons)
            print("FLOAT-TRIS", sorted(by.items(), key=lambda q: -q[1])[:int(_os.environ["TRIS"])])
    return go


for _n in HAND:
    globals()[_n] = _maker(_n)
