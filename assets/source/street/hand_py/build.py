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
STYLE["SHADE_MIN"] = 0.47   # 8-bit rounding of the darkest shade must stay on the palette (0.45 and up)
HAND = sorted(_os.path.basename(p)[:-3] for p in _glob.glob(ROOT + "assets/source/street/hand_py/*.py")
              if _os.path.basename(p) not in ("build.py", "handkit.py"))
PARK = PARK + tuple(HAND)   # build(): they make their own collision


def _maker(n):
    def go():   # each file runs only when its prop is built, so one prop's colors never change another's
        exec(open(ROOT + "assets/source/street/hand_py/%s.py" % n, encoding="utf-8").read(), globals())
        globals()[n]()
        deep = min((v.co.z for o in bpy.data.objects if o.type == "MESH" and not o.name.endswith("col") for v in o.data.vertices), default=0.0) <= -0.2     # the pool goes deep on purpose
        for o in bpy.data.objects:      # feet sunk in the ground: never more than about 2 cm (street_props_check)
            if o.type == "MESH" and not o.name.endswith("col"):
                low = min((v.co.z for v in o.data.vertices), default=0.0)
                if low < -0.016 and not deep:
                    for v in o.data.vertices:
                        if v.co.z < 0.0:
                            v.co.z *= 0.016 / -low
        flat = {}       # faces that would flicker against the ground the prop stands on
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.name.endswith("col") and not o.name.endswith("only"):
                for f in o.data.polygons:
                    if f.normal.z > 0.999 and all(abs(o.data.vertices[i].co.z) < 0.0055 for i in f.vertices):
                        k = o.name.split("_")[0].split(".")[0]
                        flat[k] = flat.get(k, 0.0) + f.area * 1e4
        for k, q in flat.items():
            if q > 0.5:
                print("FLOAT-ZF GROUND %s %.1f cm2 level with the ground" % (k, q))
        for q in (_os.environ.get("AT") or "").split():   # which parts are here? AT="x,y,z x,y,z" (a check names only the place)
            c = [float(t) for t in q.split(",")]
            for o in bpy.data.objects:
                if o.type == "MESH" and o.data.vertices:
                    B = [b2g(v.co) for v in o.data.vertices]
                    if all(min(p[i] for p in B) - 0.03 <= c[i] <= max(p[i] for p in B) + 0.03 for i in range(3)):
                        print("FLOAT-AT %s %s %s" % (q, o.name, [(round(min(p[i] for p in B), 2), round(max(p[i] for p in B), 2)) for i in range(3)]))
        if _os.environ.get("TRIS"):   # where the triangles go
            by = {}
            for o in bpy.data.objects:
                if o.type == "MESH":
                    k = o.name.split("_")[0].split(".")[0]
                    by[k] = by.get(k, 0) + sum(len(f.vertices) - 2 for f in o.data.polygons)
            print("FLOAT-TRIS", sorted(by.items(), key=lambda q: -q[1])[:int(_os.environ["TRIS"])])
    return go


car_bench = bench      # carkit's seat; the park bench below takes its name
for _n in HAND:
    globals()[_n] = _maker(_n)
