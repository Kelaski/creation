# Builds the street cars (cars_py/car_*.py), each on its own shape with the shared tools in
# carkit.py. Replaces street_py/cars.py.
#   python .claude/skills/blender-core/scripts/run_in_blender.py tools/blender/gen_here.py -- \
#       assets/source/street/cars_py/build.py "run(['car_a'])"
exec(open(__import__("os").path.expanduser("~/Documents/creation/assets/source/street/street_py/wrecks.py"), encoding="utf-8").read())
CARS = [n for n in ("car_a", "car_b", "car_c", "car_wreck", "car_wreck_b", "car_wreck_c")
        if os.path.exists(ROOT + "assets/source/street/cars_py/%s.py" % n)]
PARK = PARK + tuple(CARS)   # build(): they make their own collision
for _f in ("assets/source/street/bus_py/meshkit.py", "assets/source/street/cars_py/carkit.py", "assets/source/street/cars_py/zfcheck.py"):
    exec(open(ROOT + _f, encoding="utf-8").read())
COLORS.update(roles({"inner": "steel_dk", "gasket": "rubber", "trim": "trim_charcoal", "glass": "trim_charcoal", "glass_lt": "glass_paint",
                     "dust": "stone_dk", "stain": "rust", "rust": "soil", "chrome": "steel_lt", "seat": "wood_dk", "foam": "cardboard", "rim": "steel_lt",
                     "lens_clear": "white", "lens_red": "red_dk", "lens_amber": "orange", "tag": "trim_white", "tag_ink": "navy",
                     "reflector": "chrome", "liner": "iron"}))
for _n in CARS:
    exec(open(ROOT + "assets/source/street/cars_py/%s.py" % _n, encoding="utf-8").read())
