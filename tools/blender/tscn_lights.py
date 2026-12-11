"""Appends a Lights node with street-group lamps to a building scene (run once per building;
replaces an earlier Lights block). Usage: python tools/blender/tscn_lights.py <name> <ox,oy,oz>
"Name:x,y,z[:energy[:range[:r,g,b]]]" ... with x, y, z in the generator's world coordinates."""
import sys

name, origin, specs = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], sys.argv[3:]
path = "props/buildings/%s.tscn" % name
txt = open(path, encoding="utf-8").read()
cut = txt.find('[node name="Lights"')
if cut >= 0:
    txt = txt[:cut]
out = [txt.rstrip("\n"), "", '[node name="Lights" type="Node3D" parent="."]', ""]
for spec in specs:
    parts = spec.split(":")
    x, y, z = [float(v) for v in parts[1].split(",")]
    energy = parts[2] if len(parts) > 2 else "1.0"
    rng = parts[3] if len(parts) > 3 else "3.5"
    col = parts[4] if len(parts) > 4 else "1, 0.85, 0.6"
    out += ['[node name="%s" type="OmniLight3D" parent="Lights" groups=["tod_street"]]' % parts[0],
            "transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %g, %g, %g)" % (round(x - origin[0], 3), round(y - origin[1], 3), round(z - origin[2], 3)),
            "light_color = Color(%s, 1)" % col, "light_energy = %s" % energy, "omni_range = %s" % rng, ""]
open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
